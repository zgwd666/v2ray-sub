"""国内多线 tcping 可达性探测（itdog.cn，免费、无需账号）。

口径：对节点“入口 host:port”从国内电信/联通/移动多线节点做 TCP 握手，只能说明
“国内三网能不能碰到这个入口”，不等于完整代理可用（TLS/ws/Reality 握手、账号、出口
都要客户端实测才知道），更不等于“国内能直接打开 ChatGPT”。云端 sing-box 口径
（延迟 204 + OpenAI 200）仍由 speedtest.py 单独给出。

itdog.cn 协议（参考 6Kmfi6HP/itdog-skill）：
- 旧版页面协议：POST 表单 → guard / guardret cookie → 从返回 HTML 提取
  var wss_url / var task_id → task_token = md5(task_id + TASK_TOKEN_SECRET)[8:-8]
  → WebSocket 发送 task_id/task_token，接收 {node_id, name, address, result}，
  收到 {"type": "finished"} 结束。
- 2027-01 起官网改为 Next.js 前端 + POST /api/public/tools/tcping/tasks（JSON），
  且创建任务要求人机验证（HTTP 428 / captcha_required），旧版表单 POST 返回 405。
  GitHub Actions 里无法完成验证码，preflight 遇到即快速判定不可用并 fail-open。

fail-open：任何异常（405/428、反爬变更、WebSocket 失败、超时、缺依赖）只打
[domestic] FAIL ... 日志并返回已得结果（通常为空 dict），绝不让主流程失败；
此时所有节点 cn_tier=None，最终排序退回 (_final_tier_key) 原规则。

缓存 domestic_cache.json：
    {"host:port": {"ts": epoch, "ok": bool, "carriers": {"电信": ms, ...}, "latency_ms": ms}}
TTL 默认 24 小时；只缓存真正探测到的结果（服务异常导致的“无结果”不写缓存，下一轮重测）。

分档 tier：三家运营商全通 3、两家 2、一家 1、探测了但 0 家通 0、未探测到（服务挂了/不在缓存）= None。
排序权重 dom_rank：3→0、2→1、1→2、None→3、0→4。
"""
import base64
import hashlib
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_PATH = os.path.join(ROOT, "domestic_cache.json")

ITDOG_BASE = "https://www.itdog.cn"
TCPING_URL = ITDOG_BASE + "/tcping/"
TASKS_URL = ITDOG_BASE + "/api/public/tools/tcping/tasks"
TASK_TOKEN_SECRET = "token_20230313000136kwyktxb0tgspm00yo5"
GUARD_XOR_SUFFIX = "PTNo2n3Ev5"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
CARRIERS = ("电信", "联通", "移动")
LEGACY_FORM = {"host": "1.1.1.1:443", "line": "1,2,3,5", "dns_server_type": "isp", "dns_server": ""}


class CaptchaRequired(Exception):
    """itdog 要求人机验证（新版 API 428 / captcha_required）。"""


class ProtocolChanged(Exception):
    """itdog 页面/接口结构变化，无法按已知协议创建任务。"""


def _log(msg):
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def _log_fn(log):
    return log if callable(log) else _log


# ---------------------------------------------------------------- 结果解析 / 分档

_NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")
_BAD_RE = re.compile(r"(超时|超時|timeout|fail|失败|拒绝|blocked|reset|unreach|无法|错误|error|断开)", re.I)


def split_target(target):
    """'host:port' → (host, port)。"""
    text = (target or "").strip()
    if text.startswith("["):  # [ipv6]:port
        host, _, rest = text[1:].partition("]")
        port = rest.lstrip(":")
        return host, int(port) if port.isdigit() else 443
    host, sep, port = text.rpartition(":")
    if not sep or not port.isdigit():
        return text, 443
    return host, int(port)


def target_key(node):
    """节点的入口 host:port（按 host / port 归一，不带协议与参数）。"""
    host = (node.get("host") or "").strip()
    try:
        port = int(node.get("port") or 0)
    except (TypeError, ValueError):
        port = 0
    return "{}:{}".format(host, port)


def carrier_of(name, address=None):
    """itdog 节点名 → 运营商标识（只保留名字/地址里带 电信/联通/移动 的国内节点）。"""
    text = "{} {}".format(name or "", address or "")
    for carrier in CARRIERS:
        if carrier in text:
            return carrier
    return None


def parse_result(value):
    """itdog 节点返回的 result → 成功毫秒数（float），失败/超时/非数字返回 None。"""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value) if value > 0 else None
    text = str(value).strip()
    if not text or _BAD_RE.search(text):
        return None
    match = _NUM_RE.search(text)
    if not match:
        return None
    try:
        number = float(match.group(0))
    except ValueError:
        return None
    return number if number > 0 else None


def _median(values):
    ordered = sorted(values)
    n = len(ordered)
    if not n:
        return None
    mid = n // 2
    value = ordered[mid] if n % 2 else (ordered[mid - 1] + ordered[mid]) / 2.0
    return round(float(value), 1)


def summarize(samples):
    """samples: [(carrier, ms), ...] → {"ok", "carriers": {"电信","联通","移动"}, "latency_ms"}。

    同一运营商有多个节点成功时取该运营商成功值的中位数；latency_ms 取各运营商成功值的中位数；
    任一运营商有响应即 ok=True。
    """
    by_carrier = {c: [] for c in CARRIERS}
    for carrier, ms in samples or []:
        if carrier in by_carrier and ms is not None and ms > 0:
            by_carrier[carrier].append(float(ms))
    carriers = {c: (_median(by_carrier[c]) if by_carrier[c] else None) for c in CARRIERS}
    hit = [v for v in carriers.values() if v is not None]
    return {"ok": bool(hit), "carriers": carriers, "latency_ms": _median(hit) if hit else None}


def tier(entry):
    """分档：全通 3、两家 2、一家 1、探测了但 0 家通 0、未探测到（None）= None。"""
    if entry is None:
        return None
    if isinstance(entry, int) and not isinstance(entry, bool):
        return entry
    if not isinstance(entry, dict):
        return None
    carriers = entry.get("carriers") or {}
    hit = sum(1 for c in CARRIERS if carriers.get(c) is not None)
    return 3 if hit >= 3 else max(0, min(hit, 3))


def dom_rank(tier_value):
    """排序权重：tier 3→0、2→1、1→2、None（未知/服务挂了）→3、0（已探测但都不通）→4。"""
    if tier_value is None:
        return 3
    return {3: 0, 2: 1, 1: 2, 0: 4}.get(int(tier_value), 3)


# ---------------------------------------------------------------- 缓存

def load_cache(path=None):
    path = path or CACHE_PATH
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def get_cached(cache, target, now, ttl_s):
    """命中未过期缓存则返回结果 dict（带 cached=True），否则 None。"""
    entry = (cache or {}).get(target)
    if not isinstance(entry, dict):
        return None
    try:
        ts = float(entry.get("ts"))
    except (TypeError, ValueError):
        return None
    if now - ts > float(ttl_s) or ts > now + 300:
        return None
    raw = entry.get("carriers") if isinstance(entry.get("carriers"), dict) else {}
    carriers = {c: raw.get(c) for c in CARRIERS}
    hit = any(v is not None for v in carriers.values())
    latency = entry.get("latency_ms")
    if latency is None and hit:
        latency = _median([v for v in carriers.values() if v is not None])
    return {"ok": bool(entry.get("ok")) or hit, "carriers": carriers, "latency_ms": latency, "cached": True}


def save_cache(cache, path=None, ttl_hours=24, now=None):
    """写回缓存：只保留 TTL 内的条目；没有任何条目且文件不存在时不创建。"""
    path = path or CACHE_PATH
    now = time.time() if now is None else now
    ttl_s = float(ttl_hours) * 3600.0
    keep = {}
    for key, value in (cache or {}).items():
        if not isinstance(value, dict):
            continue
        try:
            ts = float(value.get("ts") or 0)
        except (TypeError, ValueError):
            continue
        if now - ts > ttl_s:
            continue
        raw = value.get("carriers") if isinstance(value.get("carriers"), dict) else {}
        item = {"ts": int(ts), "ok": bool(value.get("ok")),
                "carriers": {c: raw.get(c) for c in CARRIERS}}
        if value.get("latency_ms") is not None:
            item["latency_ms"] = value.get("latency_ms")
        keep[key] = item
    if not keep and not os.path.exists(path):
        return keep
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(keep, fh, ensure_ascii=True, sort_keys=True)
    os.replace(tmp, path)
    return keep


# ---------------------------------------------------------------- itdog 旧版协议

def _guardret(guard):
    """guard cookie → guardret cookie（itdog 反爬校验）。"""
    key = (guard or "")[:8]
    try:
        num = int(guard[12:]) if len(guard) > 12 else 0
    except ValueError:
        num = 0
    plain = str(num * 2 + 18 - 2)
    secret = key + GUARD_XOR_SUFFIX
    encrypted = "".join(chr(ord(ch) ^ ord(secret[i % len(secret)])) for i, ch in enumerate(plain))
    return base64.b64encode(encrypted.encode("utf-8", "latin-1")).decode("ascii")


def _task_token(task_id):
    """task_id → WebSocket 认证 task_token（md5 取中间 16 位）。"""
    return hashlib.md5((str(task_id) + TASK_TOKEN_SECRET).encode("utf-8")).hexdigest()[8:-8]


def _parse_legacy_html(content):
    """旧版 POST /tcping/ 返回的 HTML → (wss_url, task_id)；找不到返回 (None, None)。"""
    text = content or ""
    wss = re.search(r"var wss_url='([^']+)'", text)
    task = re.search(r"var task_id='([^']+)'", text)
    return (wss.group(1) if wss else None, task.group(1) if task else None)


class _Collector(object):
    """WebSocket 消息 → [(carrier, ms)]，只保留国内三网节点。"""

    def __init__(self):
        self.samples = []
        self.finished = False

    def __call__(self, msg):
        if not isinstance(msg, dict):
            return
        if msg.get("type") == "finished":
            self.finished = True
            return
        items = msg.get("list") if isinstance(msg.get("list"), list) else [msg]
        for item in items:
            if not isinstance(item, dict):
                continue
            carrier = carrier_of(item.get("name"), item.get("address"))
            if not carrier:
                continue
            ms = parse_result(item.get("result"))
            if ms is not None:
                self.samples.append((carrier, ms))


def _ws_collect(wss_url, task_id, timeout, collector):
    """连接 itdog WebSocket，认证并收集节点结果，直到 finished 或超时。"""
    import websocket  # websocket-client，延迟导入以便缺依赖时 fail-open
    token = _task_token(task_id)
    ws = websocket.create_connection(
        wss_url, timeout=timeout,
        header=["User-Agent: " + UA, "Origin: " + ITDOG_BASE])
    try:
        ws.send(json.dumps({"task_id": task_id, "task_token": token}))
        end = time.time() + float(timeout)
        while not collector.finished:
            remain = end - time.time()
            if remain <= 0:
                break
            try:
                ws.settimeout(remain)
                raw = ws.recv()
            except Exception:
                break
            if not raw:
                continue
            try:
                msg = json.loads(raw)
            except Exception:
                continue
            collector(msg)
    finally:
        try:
            ws.close()
        except Exception:
            pass


def _legacy_task(session, host, port, timeout):
    """旧版协议创建一次 tcping 任务 → (wss_url, task_id)。"""
    headers = {"User-Agent": UA, "Referer": TCPING_URL, "Origin": ITDOG_BASE,
               "Accept-Language": "zh-CN,zh;q=0.9"}
    data = dict(LEGACY_FORM)
    data["host"] = "{}:{}".format(host, int(port))
    if "guardret" not in session.cookies:
        session.post(TCPING_URL, data=data, headers=headers, timeout=timeout)
    guard = session.cookies.get("guard")
    if guard:
        session.cookies.set("guardret", _guardret(guard), domain="www.itdog.cn", path="/")
    resp = session.post(TCPING_URL, data=data, headers=headers, timeout=timeout)
    if resp.status_code == 405:
        raise ProtocolChanged("legacy POST /tcping/ -> HTTP 405 (legacy form API removed)")
    if resp.status_code >= 400:
        raise ProtocolChanged("legacy POST /tcping/ -> HTTP {}".format(resp.status_code))
    wss_url, task_id = _parse_legacy_html(resp.text)
    if not wss_url or not task_id:
        err = re.search(r'err_tip_more\("<li>(.*?)</li>"\)', resp.text)
        raise ProtocolChanged("legacy /tcping/ response has no wss_url/task_id{}".format(
            ": " + err.group(1)[:80] if err else ""))
    return wss_url, task_id


def _probe_one_legacy(target, timeout):
    """探测单个 host:port（旧版协议，一个任务一个连接）。"""
    import requests
    host, port = split_target(target)
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Referer": TCPING_URL, "Accept-Language": "zh-CN,zh;q=0.9"})
    wss_url, task_id = _legacy_task(session, host, port, timeout)
    collector = _Collector()
    _ws_collect(wss_url, task_id, timeout, collector)
    if not collector.finished and not collector.samples:
        raise TimeoutError("websocket gave no result before timeout")
    return summarize(collector.samples)


def _preflight(timeout, log=_log):
    """快速探测 itdog 当前协议是否可用；不可用抛 CaptchaRequired / ProtocolChanged。"""
    import requests
    log = _log_fn(log)
    session = requests.Session()
    session.headers.update({"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9",
                            "Origin": ITDOG_BASE, "Referer": TCPING_URL})
    try:
        session.get(TCPING_URL, timeout=timeout)
    except Exception as exc:
        raise ProtocolChanged("GET /tcping/ failed: {}".format(exc))
    # 1) 旧版表单
    legacy_note = ""
    try:
        resp = session.post(TCPING_URL, data=dict(LEGACY_FORM), timeout=timeout)
        wss_url, _task_id = _parse_legacy_html(resp.text)
        if resp.status_code < 400 and wss_url:
            return "legacy"
        legacy_note = "legacy POST /tcping/ -> HTTP {}".format(resp.status_code)
    except Exception as exc:
        legacy_note = "legacy POST /tcping/ failed: {}".format(exc)
    # 2) 新版 JSON API：只用来判断是否被要求人机验证
    try:
        headers = {"X-Tool-Browser-Identity": os.urandom(32).hex(), "Accept": "application/json"}
        payload = {"host": "1.1.1.1", "port": 443, "mode": "once", "line": [1, 2, 3, 5],
                   "dns_server_type": "isp", "dns_server": ""}
        resp = session.post(TASKS_URL, json=payload, headers=headers, timeout=timeout)
        body = {}
        try:
            body = resp.json()
        except Exception:
            body = {}
        data = body.get("data") if isinstance(body, dict) else {}
        if resp.status_code == 428 or (isinstance(data, dict) and data.get("captcha_required")):
            raise CaptchaRequired(
                "itdog.cn requires human captcha (clicaptcha) for tcping tasks: {}; "
                "new API POST /api/public/tools/tcping/tasks -> HTTP 428 captcha_required".format(legacy_note))
        raise ProtocolChanged(
            "{}; new API -> HTTP {} code={} (token engine not supported)".format(
                legacy_note, resp.status_code, body.get("code") if isinstance(body, dict) else None))
    except (CaptchaRequired, ProtocolChanged):
        raise
    except Exception as exc:
        raise ProtocolChanged("{}; new API probe failed: {}".format(legacy_note, exc))


# ---------------------------------------------------------------- 批量探测入口

def _probe_chunk(chunk, timeout, workers, deadline, log):
    """并发探测一小批 host:port；单条失败只记日志不抛异常。"""
    import concurrent.futures
    got = {}
    logged = [0]

    def one(target):
        try:
            return _probe_one_legacy(target, timeout)
        except CaptchaRequired:
            raise
        except Exception as exc:
            if logged[0] < 3:
                logged[0] += 1
                log("[domestic] FAIL {}: {}: {}".format(target, type(exc).__name__, str(exc)[:120]))
            return None

    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        futures = {}
        for target in chunk:
            if time.monotonic() >= deadline:
                break
            futures[pool.submit(one, target)] = target
        for fut in concurrent.futures.as_completed(futures):
            target = futures[fut]
            try:
                entry = fut.result()
            except CaptchaRequired as exc:
                log("[domestic] FAIL {}".format(exc))
                for other in futures:
                    other.cancel()
                return None
            except Exception as exc:
                log("[domestic] FAIL {}: {}: {}".format(target, type(exc).__name__, str(exc)[:120]))
                entry = None
            if entry is not None:
                got[target] = entry
    return got


def probe(targets, cfg=None, cache_path=None, log=_log):
    """探测 targets（["host:port", ...]，会自动去重）。

    返回 {target: {"ok": bool, "carriers": {"电信","联通","移动"}, "latency_ms": ms}}，
    只包含已探测到（本轮或未过期缓存）的 target；fail-open：任何异常只打日志并返回已得结果。
    """
    cfg = cfg or {}
    log = _log_fn(log)
    path = cache_path or CACHE_PATH
    ordered = []
    seen = set()
    for target in targets or []:
        target = (target or "").strip()
        if target and target not in seen:
            seen.add(target)
            ordered.append(target)
    if not cfg.get("enabled", True) or not ordered:
        return {}
    try:
        ttl_s = float(cfg.get("cache_ttl_hours", 24)) * 3600.0
        timeout = float(cfg.get("timeout", 25))
        deadline_s = float(cfg.get("deadline_s", 480))
        batch_size = max(1, int(cfg.get("batch", 20)))
        workers = max(1, min(int(cfg.get("workers", 4)), batch_size))
    except Exception:
        ttl_s, timeout, deadline_s, batch_size, workers = 86400.0, 25.0, 480.0, 20, 4
    now = time.time()
    cache = load_cache(path)
    results = {}
    todo = []
    for target in ordered:
        hit = get_cached(cache, target, now, ttl_s)
        if hit is not None:
            results[target] = hit
        else:
            todo.append(target)
    log("[domestic] targets={} cached={} todo={}".format(len(ordered), len(ordered) - len(todo), len(todo)))
    if not todo:
        return results
    try:
        import requests  # noqa: F401
        import websocket  # noqa: F401
    except Exception as exc:
        log("[domestic] FAIL missing dependency ({}); skip probing, fall back to existing order".format(exc))
        return results
    try:
        _preflight(timeout, log)
    except Exception as exc:
        log("[domestic] FAIL {}: {} -> skip probing, fall back to existing order".format(
            type(exc).__name__, str(exc)[:240]))
        return results
    deadline = time.monotonic() + deadline_s
    changed = False
    ok_batches = 0
    fail_streak = 0
    probed_this_round = 0
    for start in range(0, len(todo), batch_size):
        if time.monotonic() >= deadline:
            log("[domestic] deadline reached after {}s: probed_extra={} remaining={}".format(
                int(deadline_s), probed_this_round, len(todo) - start))
            break
        chunk = todo[start:start + batch_size]
        got = _probe_chunk(chunk, timeout, workers, deadline, log) or {}
        if got:
            ok_batches += 1
            fail_streak = 0
            for target, entry in got.items():
                results[target] = entry
                cache[target] = {"ts": now, "ok": bool(entry.get("ok")),
                                 "carriers": entry.get("carriers") or {},
                                 "latency_ms": entry.get("latency_ms")}
                probed_this_round += 1
                changed = True
        else:
            fail_streak += 1
            if ok_batches == 0 and fail_streak >= 2:
                log("[domestic] FAIL 2 consecutive batches with no result -> abort probing (fail-open)")
                break
    if changed:
        try:
            save_cache(cache, path, ttl_s / 3600.0, now)
        except Exception as exc:
            log("[domestic] FAIL save cache: {}: {}".format(type(exc).__name__, exc))
    log("[domestic] done: results={} probed_this_round={}".format(len(results), probed_this_round))
    return results
