"""国内多线 tcping 可达性探测（api.hk0.cc，免费、无需 key、无需登录）。

口径：对节点“入口 host:port”从国内电信/联通/移动多线节点做 TCP 握手，只能说明
“国内三网能不能碰到这个入口”，不等于完整代理可用（TLS/ws/Reality 握手、账号、出口
都要客户端实测才知道），更不等于“国内能直接打开 ChatGPT”。云端 sing-box 口径
（延迟 204 + OpenAI 200）仍由 speedtest.py 单独给出。

接口：GET https://api.hk0.cc/api/tcping?host=<host>&port=<port>
- 不传 nodes 参数：返回全部大陆节点（约 56 个，电信/联通/移动都有）；传 nodes=N 只取前 N 个
  且几乎全是电信，所以这里永远不带 nodes。
- 返回 {"code":0,"msg":"success","data":{"nodes":[{"node","location","ip","status",
  "avg_ms",...}]}}；status=="ok" 表示端口通、延迟取 avg_ms（可能为 null）；端口不通为
  "timeout" 等。按 location 里的 电信/联通/移动 归运营商。
- 无鉴权，文档标注 QPS 10：所有请求经全局节拍器串行间隔 MIN_INTERVAL_S（0.18s，约 5.5 QPS），
  并发 workers 默认 4、上限 6；单请求超时默认 8s，失败重试 1 次。

fail-open：缺 requests、HTTP 非 200、code != 0、JSON 缺字段、超时等，单条只记一行
[domestic] FAIL ... 并跳过；连续 2 批没有任何结果就提前中止；任何情况下绝不让主流程失败。
此时未探测节点 cn_tier=None，最终排序退回 (_final_tier_key) 原规则，与接入前一致。

缓存 domestic_cache.json：
    {"host:port": {"ts": epoch, "ok": bool, "carriers": {"电信": ms, ...}, "latency_ms": ms}}
TTL 默认 24 小时；只缓存真正探测到的结果（服务异常导致的“无结果”不写缓存，下一轮重测）。

分档 tier：三家运营商全通 3、两家 2、一家 1、探测了但 0 家通 0、未探测到（服务挂了/不在缓存）= None。
排序权重 dom_rank：3→0、2→1、1→2、None→3、0→4。
"""
import json
import os
import re
import sys
import threading
import time

try:
    import requests
except Exception:  # 缺依赖时 fail-open（probe 会返回缓存结果并打日志）
    requests = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_PATH = os.path.join(ROOT, "domestic_cache.json")

HK0_URL = "https://api.hk0.cc/api/tcping"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
HEADERS = {"User-Agent": UA, "Accept": "application/json", "Referer": "https://api.hk0.cc/"}
CARRIERS = ("电信", "联通", "移动")

DEFAULT_WORKERS = 4
MAX_WORKERS = 6
DEFAULT_TIMEOUT = 8.0
RETRIES = 1
RETRY_DELAY_S = 0.3
MIN_INTERVAL_S = 0.18  # 每个请求前至少间隔 0.15~0.2s，守住文档标注的 10 QPS

_RATE_LOCK = threading.Lock()
_RATE_NEXT = [0.0]


def _log(msg):
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def _log_fn(log):
    return log if callable(log) else _log


def _rate_limit(min_interval=MIN_INTERVAL_S):
    """全局节拍器：保证任意两次 HTTP 请求的开始时间间隔 >= min_interval。"""
    with _RATE_LOCK:
        now = time.monotonic()
        start = now if now >= _RATE_NEXT[0] else _RATE_NEXT[0]
        _RATE_NEXT[0] = start + float(min_interval)
    delay = start - now
    if delay > 0:
        time.sleep(delay)
    return delay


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
    """节点名/位置/地址 → 运营商标识（只保留文本里带 电信/联通/移动 的国内节点）。"""
    text = "{} {}".format(name or "", address or "")
    for carrier in CARRIERS:
        if carrier in text:
            return carrier
    return None


def parse_result(value):
    """延迟值 → 正毫秒数（float）；None/非正数/失败文案/非数字返回 None。"""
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


# ---------------------------------------------------------------- api.hk0.cc 探测

def parse_hk0(body):
    """hk0 响应 JSON → {"ok","carriers","latency_ms"}；接口异常（code!=0 / 缺字段 / 无节点）抛异常。"""
    if not isinstance(body, dict):
        raise ValueError("response is not a JSON object")
    code = body.get("code")
    if code != 0:
        raise ValueError("code={} msg={}".format(code, str(body.get("msg") or "")[:80]))
    data = body.get("data")
    if not isinstance(data, dict):
        raise ValueError("missing data")
    nodes = data.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("missing/empty data.nodes")
    samples = []
    for node in nodes:
        if not isinstance(node, dict) or node.get("status") != "ok":
            continue
        carrier = carrier_of(node.get("location") or node.get("node"))
        if not carrier:
            continue
        ms = parse_result(node.get("avg_ms"))
        if ms is None:
            continue
        samples.append((carrier, ms))
    return summarize(samples)


def _probe_one_hk0(target, timeout=None):
    """探测单个 host:port：GET api.hk0.cc/api/tcping（不带 nodes），失败重试 1 次。

    HTTP 非 200、code != 0、JSON 缺字段、网络异常/超时都抛出；端口全不通（status=timeout）
    是正常结果，返回 ok=False 的 dict（之后照常缓存为 tier 0）。
    """
    if requests is None:
        raise RuntimeError("missing dependency: requests")
    timeout = float(DEFAULT_TIMEOUT if timeout is None else timeout)
    host, port = split_target(target)
    params = {"host": host, "port": port}  # 不传 nodes：否则只回前 N 个且几乎全是电信
    last_exc = None
    for attempt in range(RETRIES + 1):
        _rate_limit()
        try:
            resp = requests.get(HK0_URL, params=params, headers=dict(HEADERS), timeout=timeout)
            if resp.status_code != 200:
                raise RuntimeError("HTTP {}".format(resp.status_code))
            try:
                body = resp.json()
            except Exception:
                raise ValueError("response is not JSON")
            return parse_hk0(body)
        except Exception as exc:
            last_exc = exc
            if attempt < RETRIES:
                time.sleep(RETRY_DELAY_S)
    raise last_exc


# ---------------------------------------------------------------- 批量探测入口

def _probe_chunk(chunk, timeout, workers, deadline, log):
    """并发探测一小批 host:port；单条失败只记日志不抛异常。"""
    import concurrent.futures
    got = {}
    logged = [0]
    lock = threading.Lock()

    def one(target):
        try:
            return _probe_one_hk0(target, timeout)
        except Exception as exc:
            with lock:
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
        timeout = float(cfg.get("timeout", DEFAULT_TIMEOUT))
        deadline_s = float(cfg.get("deadline_s", 480))
        batch_size = max(1, int(cfg.get("batch", 20)))
        workers = max(1, min(int(cfg.get("workers", DEFAULT_WORKERS)), MAX_WORKERS, batch_size))
    except Exception:
        ttl_s, timeout, deadline_s, batch_size, workers = 86400.0, DEFAULT_TIMEOUT, 480.0, 20, DEFAULT_WORKERS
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
    if requests is None:
        log("[domestic] FAIL missing dependency (requests); skip probing, fall back to existing order")
        return results
    log("[domestic] source=api.hk0.cc workers={} timeout={}s interval={}s".format(
        workers, timeout, MIN_INTERVAL_S))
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
