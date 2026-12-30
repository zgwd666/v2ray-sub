"""国内可用性启发式打分（只用于排序，不改变实测结论）。

2026-12 两轮实测结论：
1. 对同一批公开源节点池（约 1.1 万个）做国内网络 TCP 可达性对照：Cloudflare 入口
   46% 可达、ws 约 29%、443/80 约 21%；但在国内网络用 sing-box 建真实出站做
   代理请求时，Cloudflare 入口 423 条里只有 4 条成功（0.9%），非 Cloudflare
   77 条里有 7 条成功（9.1%）——CF 入口多为“优选 IP + 白名单域名”玩法，
   TCP 能握手但真实代理过不去。因此 **不给 CF 入口加分**，只把它当低优先级。
2. 非 Cloudflare 节点内部（按国内 TCP 可达率）：域名入口 22.4% vs 裸 IP 3.6%，
   ws 16.0% / xhttp 15.2% / grpc 11.8% / tcp 3.3%，TLS 8.3% vs 无 TLS 2.2%，
   443/80 端口 15~17% vs 高位端口 1.1%，ss 仅 0.5%。
3. 对 1500 条输出逐条做本机真实代理复核（sing-box 出站 + gstatic 204 + baidu 200）：
   共 33 条成功（2.2%）。分维度成功率：8443 端口 29.2%、443 端口 10.7%、
   1270/52014/11371 端口 0~0.3%；grpc 45.5% / ws 8.8% / raw 6.2% / tcp 1.6%；
   vless 8.4% vs vmess 0.3%；域名入口 18.2% vs 裸 IP 1.5%；ss/trojan 为 0。
   离线回放显示按本打分排序后前 50 可命中约 11 条、前 100 约 22 条（原按延迟序为 0）。
4. 对 95ecbed 的 1500 条做特征分析（含奇偶分半与同来源混杂控制）：域名入口 44/167=26.3%
   vs 纯 IP 55/1333=4.1%（@Raydikalx 内部 19.7% vs 2.2%）；score 分桶单调：80+ 20.5%、
   70-80 13.0%、60-70 9.4%、<60 3.2%；Actions 实测的低延迟/高速度是负向信号（>=500ms 命中
   92/951，0-5MB/s 14.0% vs >=10MB/s 1.4%）；52014 端口 0/803。
   因此域名入口加分从 +15 提到 +30；main.py 的最终排序改为“端口档 > score > 协议/传输 >
   实测延迟/速度”，且末档（1270/52014/>=10000）不再用于补齐输出。

最强信号是“云端 sing-box 实测通过 + 结构性特征”，这里的分只负责排序先后。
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

# 非 CF 入口的基础分：保证“非 CF 且 TCP 可达”整体排在 CF 入口之前
NON_CF_BONUS = 30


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


def is_cf_entry(node, ip=None):
    """节点入口是否走 Cloudflare 任播（host 是 IP 直接判断；是域名则看解析出的 ip）。"""
    host = node.get("host") or ""
    return is_cf_ip(host if is_ip(host) else ip)


def score(node, ip=None):
    """返回整数分：越高越优先。CF 入口不加分（真实代理成功率仅 0.9%），非 CF 入口 +30。"""
    host = node.get("host") or ""
    effective_ip = host if is_ip(host) else (ip or None)
    s = 0
    if not is_cf_ip(effective_ip):
        s += NON_CF_BONUS
        if not is_ip(host):
            s += 30  # 非 CF 的域名入口：真实代理 26.3% vs 纯 IP 4.1%（同来源内部 19.7% vs 2.2%）
    transport = (node.get("transport") or "").lower()
    if transport == "grpc":
        s += 25
    elif transport == "ws":
        s += 15
    elif transport in ("xhttp", "raw"):
        s += 10
    if node.get("tls"):
        s += 5
    port = node.get("port") or 0
    if port == 8443:
        s += 25  # 真实代理成功率 29.2%
    elif port == 443:
        s += 15  # 10.7%
    elif port == 80 or port in CF_ALT_PORTS:
        s += 8
    if node.get("protocol") in ("vless", "trojan"):
        s += 5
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
