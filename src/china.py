"""国内可达性启发式打分。

分数来自 2026-12 对同一批公开源节点池（约 1.1 万个）在本机国内网络与境外网络
TCP 可达性的对照统计：Cloudflare 入口、ws 传输、TLS、443/80 端口、域名入口的
节点在国内可达率显著更高（Cloudflare 入口约 46%、ws 约 29%、443 约 21%），
高位随机端口、裸 ss 节点则几乎全部不可达（ss 仅 0.5%）。

这里只做"更可能在国内连上"的排序偏好，不做保证：真正的可用性仍由云端
TCP 初筛 + sing-box 实测决定。
"""
import ipaddress

# Cloudflare 任播 IPv4 段（https://www.cloudflare.com/ips-v4/）
CF_NETS = tuple(ipaddress.ip_network(n) for n in (
    "173.245.48.0/20", "103.21.244.0/22", "103.22.200.0/22", "103.31.4.0/22",
    "141.101.64.0/18", "108.162.192.0/18", "190.93.240.0/20", "188.114.96.0/20",
    "197.234.240.0/22", "198.41.128.0/17", "162.158.0.0/15", "104.16.0.0/13",
    "104.24.0.0/14", "172.64.0.0/13", "131.0.72.0/22",
))

# Cloudflare 代理常用的非标准 HTTPS 端口
CF_ALT_PORTS = frozenset((2053, 2083, 2087, 2095, 2096, 8080, 8443, 8880))


def is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def is_cf_ip(ip):
    """ip 是否属于 Cloudflare 任播段。"""
    if not ip:
        return False
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return addr.version == 4 and any(addr in net for net in CF_NETS)


def score(node, ip=None):
    """返回 0~85 的整数分：越高越可能在国内网络直连可用。

    node 为 parse.parse_line 的返回值；ip 是 host 解析后的 IP（host 本身是 IP 时可省略）。
    """
    host = node.get("host") or ""
    effective_ip = host if is_ip(host) else (ip or None)
    s = 0
    if is_cf_ip(effective_ip):
        s += 35
    elif not is_ip(host):
        s += 15  # 域名入口（非 Cloudflare）：约 22% 可达，高于裸 IP 的 7%
    transport = (node.get("transport") or "").lower()
    if transport == "ws":
        s += 25
    elif transport == "xhttp":
        s += 10
    elif transport == "grpc":
        s += 5
    if node.get("tls"):
        s += 10
    port = node.get("port") or 0
    if port in (443, 80):
        s += 15
    elif port in CF_ALT_PORTS:
        s += 10
    elif port >= 10000:
        s -= 10
    if node.get("protocol") == "ss":
        s -= 25
    return s


def resolve_hosts(nodes, timeout=20.0, workers=64, max_hosts=4000):
    """并发解析节点里的域名入口，返回 {host: ip}。只用于打分，失败不影响主流程。"""
    import concurrent.futures
    import socket
    import time

    hosts = sorted({(n.get("host") or "").lower() for n in nodes if n.get("host") and not is_ip(n["host"])})[:max_hosts]
    if not hosts:
        return {}
    resolved = {}
    deadline = time.monotonic() + timeout

    def one(host):
        if time.monotonic() > deadline:
            return
        try:
            infos = socket.getaddrinfo(host, None, socket.AF_INET)
        except Exception:
            return
        if infos:
            resolved[host] = infos[0][4][0]

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(one, hosts))
    return resolved
