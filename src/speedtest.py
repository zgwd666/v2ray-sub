"""基于 sing-box 的真实延迟、出口地区与 AI 纯净度检测。

把候选节点转换成 sing-box 出站配置，按批次在本机启动 sing-box（每个节点一个本地
SOCKS 端口），再用 curl 经对应端口：
  1. 访问 gstatic generate_204 得到真实延迟（毫秒），不通直接淘汰；
  2. 访问 Cloudflare trace 得到出口地区（loc=XX）；
  3. 访问 AI 服务检测地址：必检项（OpenAI/ChatGPT）全部通过才算“AI 纯净”，
     Claude / Gemini / Grok / Copilot / Anthropic 等作为加分项，通过越多越纯。
不再测下载速度。
"""
import base64
import concurrent.futures
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from urllib.parse import parse_qs, urlsplit

SS_METHODS = {
    "none", "aes-128-gcm", "aes-192-gcm", "aes-256-gcm",
    "chacha20-ietf-poly1305", "xchacha20-ietf-poly1305",
    "2022-blake3-aes-128-gcm", "2022-blake3-aes-256-gcm", "2022-blake3-chacha20-poly1305",
    "aes-128-ctr", "aes-192-ctr", "aes-256-ctr", "rc4-md5", "chacha20-ietf", "xchacha20",
}
UTLS_FP = {"chrome", "firefox", "safari", "ios", "android", "edge", "360", "qq", "random", "randomized"}
DEFAULT_LATENCY_URL = "https://www.gstatic.com/generate_204"
DEFAULT_REGION_URL = "https://www.cloudflare.com/cdn-cgi/trace"


def _log(msg):
    sys.stdout.write(msg + "\n")
    sys.stdout.flush()


def _b64(text):
    s = re.sub(r"\s+", "", text or "").replace("-", "+").replace("_", "/")
    s += "=" * ((-len(s)) % 4)
    return base64.b64decode(s)


def _q(query, *names, default=""):
    for n in names:
        v = query.get(n)
        if v and v[0]:
            return v[0].strip()
    return default


def _transport(net, header_type, host, path, service=""):
    """返回 (transport, ok)；ok=False 表示传输方式暂不支持真实测速。"""
    net = (net or "tcp").lower()
    if net in ("tcp", "raw", ""):
        if (header_type or "").lower() == "http":
            t = {"type": "http", "path": path or "/"}
            if host:
                t["host"] = [host]
            return t, True
        return None, True
    if net == "ws":
        t = {"type": "ws", "path": path or "/"}
        if host:
            t["headers"] = {"Host": host}
        return t, True
    if net == "grpc":
        return {"type": "grpc", "service_name": service or path}, True
    if net in ("http", "h2"):
        t = {"type": "http", "path": path or "/"}
        if host:
            t["host"] = [host]
        return t, True
    return None, False


def _vmess_out(node, tag):
    body = node["raw"].split("://", 1)[1].split("#", 1)[0].strip()
    try:
        p = json.loads(_b64(body).decode("utf-8", "replace"))
    except Exception:
        return None
    if not isinstance(p, dict):
        return None
    try:
        port = int(str(p.get("port")).strip())
    except Exception:
        return None
    server = str(p.get("add") or "").strip()
    uuid = str(p.get("id") or "").strip()
    if not server or not uuid:
        return None
    transport, ok = _transport(
        str(p.get("net") or "tcp"), str(p.get("type") or ""),
        str(p.get("host") or ""), str(p.get("path") or ""),
    )
    if not ok:
        return None
    scy = str(p.get("scy") or "auto").strip().lower()
    if scy not in ("auto", "none", "zero", "aes-128-gcm", "chacha20-poly1305", "aes-128-ctr"):
        scy = "auto"
    try:
        aid = int(str(p.get("aid") or 0).strip() or 0)
    except Exception:
        aid = 0
    out = {"type": "vmess", "tag": tag, "server": server, "server_port": port,
           "uuid": uuid, "security": scy, "alter_id": aid}
    if transport:
        out["transport"] = transport
    tls_flag = str(p.get("tls") or "").strip().lower()
    if tls_flag in ("tls", "reality", "true", "1"):
        fp = str(p.get("fp") or "").strip().lower()
        tls = {"enabled": True, "insecure": True,
               "server_name": str(p.get("sni") or p.get("host") or server).strip()}
        if fp in UTLS_FP:
            tls["utls"] = {"enabled": True, "fingerprint": fp}
        out["tls"] = tls
    return out


def _url_out(node, tag):
    proto = node["protocol"]
    parts = urlsplit(node["raw"])
    q = parse_qs(parts.query)
    net = _q(q, "type", default="tcp").lower() or "tcp"
    header_type = _q(q, "headerType").lower()
    host = _q(q, "host")
    path = _q(q, "path")
    service = _q(q, "serviceName")
    sni = _q(q, "sni", "peer")
    fp = _q(q, "fp").lower()
    alpn = _q(q, "alpn")
    security = _q(q, "security", default="tls" if proto == "trojan" else "").lower()
    flow = _q(q, "flow").lower()

    transport, ok = _transport(net, header_type, host, path, service)
    if not ok:
        return None

    server_name = sni or host or node["host"]
    tls = {"enabled": True, "server_name": server_name, "insecure": True}
    if fp in UTLS_FP:
        tls["utls"] = {"enabled": True, "fingerprint": fp}
    if alpn:
        tls["alpn"] = [a for a in alpn.split(",") if a]

    if security == "reality":
        pbk = _q(q, "pbk", "publicKey")
        sid = _q(q, "sid", "shortId")
        if not pbk:
            return None
        tls.pop("insecure", None)
        if "utls" not in tls:
            tls["utls"] = {"enabled": True, "fingerprint": "chrome"}
        tls["reality"] = {"enabled": True, "public_key": pbk, "short_id": sid}
    elif proto == "trojan":
        security = "tls"  # sing-box 的 trojan 出站默认启用 TLS
    elif security not in ("tls", "xtls", "true", "1"):
        tls = None

    out = {"type": proto, "tag": tag, "server": node["host"], "server_port": node["port"]}
    if proto == "vless":
        out["uuid"] = node["credential"]
        if flow == "xtls-rprx-vision":
            if net not in ("tcp", "raw") or security not in ("tls", "reality"):
                return None
            out["flow"] = "xtls-rprx-vision"
    else:
        out["password"] = node["credential"]
    if transport:
        out["transport"] = transport
    if tls:
        out["tls"] = tls
    return out


def _ss_out(node, tag):
    method, _, password = node["credential"].partition(":")
    method = method.strip().lower()
    if method not in SS_METHODS:
        return None
    return {"type": "shadowsocks", "tag": tag, "server": node["host"], "server_port": node["port"],
            "method": method, "password": password}


def to_outbound(node, tag):
    """把节点对象转成 sing-box 出站配置；无法转换（不支持的传输/加密）返回 None。"""
    try:
        proto = node.get("protocol")
        if proto == "vmess":
            return _vmess_out(node, tag)
        if proto in ("vless", "trojan"):
            return _url_out(node, tag)
        if proto == "ss":
            return _ss_out(node, tag)
    except Exception:
        return None
    return None


def _find_exe(cfg):
    exe = os.environ.get("SINGBOX_BIN") or cfg.get("singbox") or "sing-box"
    return exe


def _build_config(batch, base_port):
    inbounds = []
    outbounds = []
    rules = []
    for j, item in enumerate(batch):
        inbounds.append({"type": "mixed", "tag": "in%d" % j, "listen": "127.0.0.1",
                         "listen_port": base_port + j})
        outbounds.append(item["out"])
        rules.append({"inbound": ["in%d" % j], "outbound": item["out"]["tag"]})
    return {"log": {"level": "error"}, "inbounds": inbounds, "outbounds": outbounds,
            "route": {"rules": rules}}


def _wait_ports(ports, proc, deadline):
    pending = list(ports)
    while pending:
        if proc.poll() is not None:
            return False
        still = []
        for port in pending:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(0.15)
            try:
                # 直连回环 IP，不走 getaddrinfo（大量并发解析后系统解析器可能被卡住）
                sock.connect(("127.0.0.1", port))
            except OSError:
                still.append(port)
            finally:
                try:
                    sock.close()
                except OSError:
                    pass
        pending = still
        if pending:
            if time.monotonic() > deadline:
                return False
            time.sleep(0.05)
    return True


def _start_batch(exe, batch, base_port, workdir):
    """启动一个 sing-box 实例；成功返回 proc，失败返回 (None, 错误摘要)。"""
    path = os.path.join(workdir, "sb-%d.json" % base_port)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(_build_config(batch, base_port), fh)
    try:
        proc = subprocess.Popen([exe, "run", "-c", path], cwd=workdir,
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    except Exception as exc:
        return None, str(exc)[:120]
    ports = [base_port + j for j in range(len(batch))]
    if not _wait_ports(ports, proc, time.monotonic() + 10):
        err = ""
        try:
            proc.kill()
            data = proc.stderr.read() or b""
            lines = [ln for ln in data.decode("utf-8", "replace").strip().splitlines() if ln.strip()]
            err = " | ".join(lines[-2:])[:160]
        except Exception:
            pass
        return None, err
    return proc, ""


def _curl(args, timeout):
    try:
        p = subprocess.run(["curl", "-sS"] + args, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=timeout)
        return p.stdout.decode("utf-8", "replace").strip()
    except Exception:
        return ""


def _test_latency(port, cfg, timeout):
    url = cfg.get("latency_url") or DEFAULT_LATENCY_URL
    out = _curl(["-o", os.devnull, "-k", "-x", "socks5h://127.0.0.1:%d" % port,
                 "--connect-timeout", str(timeout), "--max-time", str(timeout),
                 "-w", "%{http_code} %{time_total}", url], timeout + 5)
    parts = out.split()
    if len(parts) == 2 and parts[0] in ("200", "204"):
        try:
            return int(float(parts[1]) * 1000)
        except ValueError:
            return None
    return None


def _curl_status(port, url, timeout, ua=""):
    """经节点请求 URL，返回 (HTTP 状态码, 重定向目标)。"""
    args = ["-sS", "-k", "-o", os.devnull, "-x", "socks5h://127.0.0.1:%d" % port,
            "--connect-timeout", str(timeout), "--max-time", str(timeout),
            "-w", "%{http_code} %{redirect_url}"]
    if ua:
        args = ["-A", ua] + args
    out = _curl(args + [url], timeout + 5)
    parts = out.split(" ", 1)
    code = parts[0].strip() if parts else ""
    redirect = parts[1].strip() if len(parts) > 1 else ""
    return code, redirect


def _ai_check(port, check, cfg):
    """经节点访问一个 AI 服务检测地址，返回 (是否通过, 状态码)。

    必检项（required，OpenAI）失败时重试一次，避免偶发超时把纯净节点误杀；
    可选加分项只请求一次。
    """
    timeout = float(cfg.get("ai_timeout", 7))
    ua = cfg.get("user_agent") or ""
    accept = {str(c) for c in (check.get("accept") or [200])}
    reject = [str(s).lower() for s in (check.get("reject_redirect") or [])]
    attempts = 2 if check.get("required") else 1
    code = ""
    for _ in range(attempts):
        code, redirect = _curl_status(port, check["url"], timeout, ua)
        if code in accept and not any(bad in redirect.lower() for bad in reject):
            return True, code
    return False, code


def _test_region(port, cfg, timeout):
    """经节点访问 Cloudflare trace，取出口 IP 所在国家/地区代码（trace 里的 loc=XX）。"""
    url = cfg.get("region_url") or DEFAULT_REGION_URL
    out = _curl(["-k", "-x", "socks5h://127.0.0.1:%d" % port,
                 "--connect-timeout", str(timeout), "--max-time", str(timeout), url], timeout + 5)
    for line in out.splitlines():
        if line.startswith("loc="):
            code = line[4:].strip().upper()
            if len(code) == 2 and code.isalpha() and code not in ("XX",):
                return code
            return None
    return None


def _run_one(exe, batch, alloc, cfg, workdir, results, log, counters=None):
    """测一批节点：延迟（204）→ 出口地区 + 必检 AI（OpenAI）→ 其余 AI 服务纯净度。"""
    workers = int(cfg.get("concurrency", 32))
    lat_t = float(cfg.get("latency_timeout", 6))
    reg_t = float(cfg.get("region_timeout", 5))
    checks = list(cfg.get("ai_checks") or [])
    required = [c for c in checks if c.get("required")]
    optional = [c for c in checks if not c.get("required")]
    base_port = alloc[0]
    alloc[0] += len(batch) + 2
    proc, err = _start_batch(exe, batch, base_port, workdir)
    if proc is None:
        if len(batch) == 1:
            log("[speed] skip %.60s (%s)" % (batch[0]["node"].get("name") or batch[0]["node"]["host"], err))
            return
        mid = len(batch) // 2
        _run_one(exe, batch[:mid], alloc, cfg, workdir, results, log, counters)
        _run_one(exe, batch[mid:], alloc, cfg, workdir, results, log, counters)
        return
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
            lat_futs = {pool.submit(_test_latency, base_port + j, cfg, lat_t): j for j in range(len(batch))}
            lat = {}
            for fut in concurrent.futures.as_completed(lat_futs):
                j = lat_futs[fut]
                try:
                    lat[j] = fut.result()
                except Exception:
                    lat[j] = None
            cand = [j for j in sorted(lat) if lat[j] is not None]
            if counters is not None:
                counters["latency_ok"] += len(cand)
                # 每源延迟 204 通过数（节点在解析阶段带 _source 标记；自动管理按源统计用）
                by_source = counters.setdefault("latency_ok_by_source", {})
                for j in cand:
                    src_name = (batch[j].get("node") or {}).get("_source")
                    if src_name:
                        by_source[src_name] = by_source.get(src_name, 0) + 1
            # 出口地区与必检 AI（OpenAI）并行请求
            reg_futs = {pool.submit(_test_region, base_port + j, cfg, reg_t): j for j in cand}
            req_futs = {}
            for j in cand:
                req_futs[j] = [pool.submit(_ai_check, base_port + j, chk, cfg) for chk in required]
            reg = {}
            for fut in concurrent.futures.as_completed(reg_futs):
                j = reg_futs[fut]
                try:
                    reg[j] = fut.result()
                except Exception:
                    reg[j] = None
            req_ok = {}
            for j in cand:
                ok = True
                for fut in req_futs[j]:
                    try:
                        passed_ai, _code = fut.result()
                    except Exception:
                        passed_ai = False
                    if not passed_ai:
                        ok = False
                req_ok[j] = ok

            # 其余 AI 服务只在必检通过后测；每个节点内顺序请求，节点之间并发
            def run_optional(j):
                detail = {}
                for chk in optional:
                    try:
                        passed_ai, _code = _ai_check(base_port + j, chk, cfg)
                    except Exception:
                        passed_ai = False
                    detail[chk.get("name", "ai")] = passed_ai
                return detail

            opt_detail = {}
            elig = [j for j in cand if req_ok.get(j)]
            if counters is not None:
                counters["ai_ok"] += len(elig)
            if elig and optional:
                futs = {pool.submit(run_optional, j): j for j in elig}
                for fut in concurrent.futures.as_completed(futs):
                    j = futs[fut]
                    try:
                        opt_detail[j] = fut.result()
                    except Exception:
                        opt_detail[j] = {}
        for j in cand:
            if not req_ok.get(j):
                continue  # 必检（ChatGPT/OpenAI）不通，不算纯净节点
            detail = dict(opt_detail.get(j) or {})
            for chk in required:
                detail[chk.get("name", "ai")] = True
            item = batch[j]
            results.append({"node": item["node"], "tcp_ms": item["tcp_ms"],
                            "latency_ms": lat[j], "speed_bps": None, "region": reg.get(j),
                            "openai_ok": True, "ai_pass": sum(1 for v in detail.values() if v),
                            "ai_total": len(checks), "ai_detail": detail})
    finally:
        try:
            proc.kill()
            proc.wait(timeout=5)
        except Exception:
            pass
        for stream in (proc.stderr,):
            try:
                if stream:
                    stream.close()
            except Exception:
                pass


def run(nodes, cfg=None, log=_log):
    """nodes: [(node, tcp_ms), ...] 按 TCP 延迟排好序的候选。

    返回 (results, skipped, counters)：results 为
    [{"node","tcp_ms","latency_ms","speed_bps","region","openai_ok","ai_pass","ai_total","ai_detail"}]，
    region 是出口 IP 的国家/地区代码（如 "US"、"JP"，查不到为 None）；
    openai_ok=True 表示必检 AI（OpenAI/ChatGPT）通过；ai_pass / ai_total 是所有 AI 检测的通过数 / 总数；
    speed_bps 固定为 None（不再测下载速度）；skipped 是无法转换成 sing-box 出站而跳过的节点数；
    counters 是 {"latency_ok": 延迟 204 通过的节点数, "ai_ok": 其中必检 AI 也通过的节点数,
    "latency_ok_by_source": {来源名: 延迟 204 通过数}}，用于把“延迟失败”和“AI 检测失败”分开统计，
    并按来源汇总贡献。
    """
    cfg = cfg or {}
    counters = {"latency_ok": 0, "ai_ok": 0}
    exe = _find_exe(cfg)
    batch_size = max(1, int(cfg.get("batch", 60)))
    prepared = []
    skipped = 0
    for i, pair in enumerate(nodes):
        node, tcp_ms = pair[0], pair[1]
        out = to_outbound(node, "out%d" % i)
        if out is None:
            skipped += 1
            continue
        prepared.append({"node": node, "tcp_ms": tcp_ms, "out": out})

    results = []
    workdir = tempfile.mkdtemp(prefix="v2speed-")
    alloc = [int(cfg.get("base_port", 21000))]
    batches = [prepared[i:i + batch_size] for i in range(0, len(prepared), batch_size)]
    try:
        for bi, batch in enumerate(batches):
            _run_one(exe, batch, alloc, cfg, workdir, results, log, counters)
            log("[speed] batch %d/%d done, ok=%d" % (bi + 1, len(batches), len(results)))
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    return results, skipped, counters


if __name__ == "__main__":
    # 本地自测：python speedtest.py nodes.txt [sing-box 路径]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import parse as vparse

    if len(sys.argv) < 2:
        print("usage: python speedtest.py <nodes.txt> [sing-box path]")
        sys.exit(1)
    if len(sys.argv) > 2:
        os.environ["SINGBOX_BIN"] = sys.argv[2]
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        raw_lines = [ln.strip() for ln in fh if ln.strip()]
    nodes = []
    for ln in raw_lines:
        n = vparse.parse_line(ln)
        if n is not None:
            nodes.append((n, 0))
    print("parsed nodes:", len(nodes))
    res, skipped, _counters = run(nodes)
    print("tested ok:", len(res), "skipped:", skipped)
    for r in res:
        sys.stdout.buffer.write(("  %-8s %6d ms  %-2s AI %d/%d  %s" % (
            r["node"]["protocol"], r["latency_ms"], r.get("region") or "--",
            r.get("ai_pass", 0), r.get("ai_total", 0),
            (r["node"].get("name") or r["node"]["host"])[:40])).encode("utf-8", "replace") + b"\n")
