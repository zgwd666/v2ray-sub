"""节点静态校验与 TCP 延迟测活。"""
import concurrent.futures
import re
import socket
import time

_UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


def static_ok(node):
    host = node.get("host") or ""
    if not host or len(host) > 253 or any(ch.isspace() for ch in host):
        return False
    port = node.get("port")
    if not isinstance(port, int) or not 1 <= port <= 65535:
        return False
    cred = node.get("credential") or ""
    if len(cred) < 8:
        return False
    if node.get("protocol") == "vmess" and not _UUID_RE.match(cred):
        return False
    return True


def tcp_latency(host, port, timeout=3.0):
    start = time.monotonic()
    try:
        conn = socket.create_connection((host, port), timeout=timeout)
    except OSError:
        return None
    latency = int((time.monotonic() - start) * 1000)
    try:
        conn.close()
    except OSError:
        pass
    return latency


def check_nodes(nodes, timeout=3.0, concurrency=100):
    """并发做 TCP 握手，返回 [(node, latency_ms), ...]，只包含连得上的节点。"""
    results = []
    if not nodes:
        return results
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
        futures = {pool.submit(tcp_latency, n["host"], n["port"], timeout): n for n in nodes}
        for fut in concurrent.futures.as_completed(futures):
            node = futures[fut]
            try:
                latency = fut.result()
            except Exception:
                latency = None
            if latency is not None:
                results.append((node, latency))
    return results
