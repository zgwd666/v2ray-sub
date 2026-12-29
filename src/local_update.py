# -*- coding: utf-8 -*-
"""本机网络实测版更新：用当前电脑的网络筛选节点并发布到 dist/local/。

背景：云端 Actions 跑在国外的机器上，按它的网络测出来的 500 个节点，在本地网络里可能
全部连不上（客户端里表现为延迟 -1）。本脚本对同一批订阅源，改成“本机 TCP 初筛 +
本机 sing-box 实测延迟/下载速度/出口地区 + 综合排序”，结果写到 dist/local/ 并提交推送，
不影响云端每 6 小时维护的 dist/all.txt。

用法：python src/local_update.py
"""
import base64
import concurrent.futures
import ipaddress
import json
import os
import random
import shutil
import socket
import struct
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check  # noqa: E402
import fetch  # noqa: E402
import parse  # noqa: E402
import render  # noqa: E402
import speedtest  # noqa: E402
from main import pick_pool, rank_real  # noqa: E402


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _find_gh():
    cand = os.environ.get("GH_BIN") or ""
    if cand and os.path.exists(cand):
        return cand
    found = shutil.which("gh")
    if found:
        return found
    home = os.path.expanduser("~")
    for p in (os.path.join(home, ".local", "bin", "gh", "gh.exe"),
              os.path.join(home, "AppData", "Local", "bin", "gh.exe")):
        if os.path.exists(p):
            return p
    return ""


_GH_TOKEN = [None]


def _gh_token():
    """匿名访问 api.github.com 只有 60 次/小时（每轮要 15 次，被限速就抓不到源）。
    本机装了已登录的 gh 时借它的 token（5000 次/小时）；拿不到就继续匿名。"""
    if _GH_TOKEN[0] is not None:
        return _GH_TOKEN[0]
    token = ""
    gh = _find_gh()
    if gh:
        try:
            p = subprocess.run([gh, "auth", "token"], stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, timeout=20)
            if p.returncode == 0:
                token = p.stdout.decode("utf-8", "replace").strip()
        except Exception:
            token = ""
    _GH_TOKEN[0] = token
    return token


def _http(url, timeout, headers=None):
    h = {"User-Agent": "Mozilla/5.0"}
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _api_get(url, timeout=25):
    headers = {"Accept": "application/vnd.github+json"}
    token = _gh_token()
    if token:
        headers["Authorization"] = "Bearer " + token
    return _http(url, timeout, headers).decode("utf-8")


def _api_contents(repo, path, ref):
    """raw.githubusercontent 不通时的备选：走 api.github.com 的 contents 接口。"""
    meta = json.loads(_api_get("https://api.github.com/repos/%s/contents/%s?ref=%s" % (
        repo, urllib.parse.quote(path), ref)))
    if meta.get("encoding") == "base64" and meta.get("content"):
        return base64.b64decode(meta["content"])
    blob = json.loads(_api_get("https://api.github.com/repos/%s/git/blobs/%s" % (repo, meta["sha"])))
    return base64.b64decode(blob["content"])


def _fetch_one(src, timeout):
    """先直连 raw，失败再走 GitHub API；返回 (lines, mode)。"""
    try:
        text = fetch.fetch_source(src["url"], timeout=timeout, retries=0)
        return fetch.decode_payload(text), "raw"
    except Exception:
        pass
    rest = src["url"].split("raw.githubusercontent.com/", 1)[1].split("/")
    repo = "/".join(rest[:2])
    branch = rest[2]
    path = "/".join(rest[3:])
    raw = _api_contents(repo, path, branch)
    return fetch.decode_payload(raw.decode("utf-8", "replace")), "api"


def collect(settings):
    cfg = load_json(os.path.join(ROOT, "config", "sources.json"))
    sources = [s for s in cfg.get("sources", []) if s.get("enabled", True)]
    timeout = min(float(settings.get("fetch", {}).get("timeout", 20)), 8.0)

    def one(src):
        try:
            lines, mode = _fetch_one(src, timeout)
            return src, lines, mode, None
        except Exception as exc:
            return src, [], "", str(exc)[:120]

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(one, sources))


def _is_ip(host):
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


DNS_SERVERS = ("223.5.5.5", "119.29.29.29", "114.114.114.114", "8.8.8.8")


def _dns_packet(name, qid):
    header = struct.pack("!HHHHHH", qid, 0x0100, 1, 0, 0, 0)
    qname = b"".join(bytes([len(p)]) + p.encode("ascii") for p in name.rstrip(".").split(".")) + b"\x00"
    return header + qname + struct.pack("!HH", 1, 1)


def _dns_skip_name(data, off):
    while True:
        length = data[off]
        if length == 0:
            return off + 1
        if length & 0xC0 == 0xC0:
            return off + 2
        off += 1 + length


def _dns_query_a(server, name, timeout):
    """直接发 UDP DNS 查询拿 A 记录。

    不用系统 getaddrinfo：Windows 上大量并发域名解析会把 getaddrinfo 卡住几十秒甚至更久
    （实测 1384 个并发解析时，连 IP 字面量的 getaddrinfo 都要排队 60 秒以上），
    而 socket.connect 只传数字 IP 时是确定性的、可设超时的。
    """
    qid = random.randint(1, 65535)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(_dns_packet(name, qid), (server, 53))
        data, _ = sock.recvfrom(2048)
    finally:
        sock.close()
    if len(data) < 12:
        return []
    rid, _flags, qd, an, _ns, _ar = struct.unpack("!HHHHHH", data[:12])
    if rid != qid:
        return []
    off = 12
    for _ in range(qd):
        off = _dns_skip_name(data, off) + 4
    ips = []
    for _ in range(an):
        off = _dns_skip_name(data, off)
        rtype, _rclass, _ttl, rdlen = struct.unpack("!HHIH", data[off:off + 10])
        off += 10
        if rtype == 1 and rdlen == 4:
            ips.append(socket.inet_ntoa(data[off:off + 4]))
        off += rdlen
    return ips


def resolve_hosts(hosts, timeout, concurrency=64):
    """并发解析域名（自建 UDP DNS 查询，不走系统解析器），返回 {host: ip}。"""
    if not hosts:
        return {}
    resolved = {}
    servers = DNS_SERVERS

    def work(host):
        try:
            name = host.encode("idna").decode("ascii")
        except Exception:
            return
        deadline = time.monotonic() + timeout
        for server in servers:
            left = deadline - time.monotonic()
            if left <= 0.2:
                return
            try:
                ips = _dns_query_a(server, name, min(1.2, left))
            except Exception:
                continue
            if ips:
                resolved[host] = ips[0]
                return

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        list(pool.map(work, hosts))
    return resolved


def _tcp_connect(ip, port, timeout):
    """直连 IP 的 TCP 握手（不经过 getaddrinfo），成功返回延迟 ms，失败返回 None。"""
    family = socket.AF_INET6 if ":" in ip else socket.AF_INET
    sock = socket.socket(family, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    start = time.monotonic()
    try:
        sock.connect((ip, port))
        return int((time.monotonic() - start) * 1000)
    except OSError:
        return None
    finally:
        try:
            sock.close()
        except OSError:
            pass


def tcp_alive(targets, timeout, concurrency):
    """targets: [(node, ip)]；并发 TCP 握手，返回 [(node, latency_ms)]。"""
    out = []

    def one(pair):
        node, ip = pair
        ms = _tcp_connect(ip, node["port"], timeout)
        if ms is None:
            return None
        return node, ms

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        for res in pool.map(one, targets):
            if res is not None:
                out.append(res)
    return out


def git(*args):
    p = subprocess.run(["git"] + list(args), cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", "replace").strip()


def publish(label):
    """只提交 dist/local/ 下的改动，再 rebase 到远端最新提交后推送。"""
    git("add", "dist/local")
    rc, _ = git("diff", "--cached", "--quiet")
    if rc == 0:
        print("[git] dist/local 无变化，不提交")
        return
    rc, out = git("commit", "-m", "chore: update local subscription %s" % label)
    if rc != 0:
        print("[git] commit 失败: " + out[-200:])
        return
    rc, out = 1, ""
    for attempt in range(3):
        rc, out = git("pull", "--rebase", "--autostash", "origin", "main")
        if rc == 0:
            break
        print("[git] pull --rebase 失败(第 {} 次): {}".format(attempt + 1, out[-160:]))
        git("rebase", "--abort")
        time.sleep(10)
    for attempt in range(3):
        rc, out = git("push")
        if rc == 0:
            break
        print("[git] push 失败(第 {} 次): {}".format(attempt + 1, out[-160:]))
        time.sleep(10)
    if rc != 0:
        print("[git] push 失败（文件已写入 dist/local/，下次运行会再提交）")
    else:
        print("[git] 已推送 " + (out.splitlines()[-1] if out else ""))


def run():
    started = time.monotonic()
    settings = load_json(os.path.join(ROOT, "config", "settings.json"))
    tcp_cfg = settings.get("tcp_check", {})
    speed_cfg = dict(settings.get("speed_check", {}))
    local_cfg = settings.get("local", {})
    if local_cfg.get("singbox"):
        speed_cfg["singbox"] = local_cfg["singbox"]
    if local_cfg.get("gh") and not os.environ.get("GH_BIN"):
        os.environ["GH_BIN"] = local_cfg["gh"]
    max_output = int(settings.get("max_output", 500))
    out_dir = os.path.join(ROOT, "dist", "local")

    # 1. 抓取 + 解码
    fetched = collect(settings)

    # 2. 解析
    parsed = []
    raw_lines = 0
    invalid = 0
    unsupported = 0
    sources_ok = 0
    failed_sources = []
    for src, lines, mode, err in fetched:
        if err:
            failed_sources.append("{}: {}".format(src.get("name", "?"), err))
            print("[fetch] FAIL {} -> {}".format(src.get("name", "?"), err))
            continue
        sources_ok += 1
        got = 0
        for line in lines:
            raw_lines += 1
            scheme = line.split("://", 1)[0].strip().lower() if "://" in line else ""
            if scheme not in parse.SUPPORTED:
                unsupported += 1
                continue
            node = parse.parse_line(line)
            if node is None:
                invalid += 1
                continue
            parsed.append(node)
            got += 1
        print("[fetch] ok   {} ({}) -> {} lines, {} parsed".format(src.get("name", "?"), mode, len(lines), got))
    sys.stdout.flush()

    # 3. 静态校验 + 去重
    unique = []
    seen = set()
    for node in parsed:
        if not check.static_ok(node):
            invalid += 1
            continue
        key = parse.node_key(node)
        if key in seen:
            continue
        seen.add(key)
        unique.append(node)

    # 4. 本机 TCP 初筛：IP 直连，域名用自建 UDP DNS 限时解析
    dom_hosts = sorted(set(n["host"] for n in unique if not _is_ip(n["host"])))
    t_dns = time.monotonic()
    resolved = resolve_hosts(dom_hosts, float(local_cfg.get("dns_timeout", 4)),
                             int(local_cfg.get("dns_concurrency", 64)))
    print("[dns] resolved {}/{} domains in {:.1f}s".format(
        len(resolved), len(dom_hosts), time.monotonic() - t_dns))
    targets = []
    for n in unique:
        if _is_ip(n["host"]):
            targets.append((n, n["host"]))
        elif n["host"] in resolved:
            targets.append((n, resolved[n["host"]]))
    print("[tcp] unique={} targets={}".format(len(unique), len(targets)))
    sys.stdout.flush()
    t_tcp = time.monotonic()
    alive = tcp_alive(
        targets,
        timeout=float(tcp_cfg.get("timeout", 2.5)),
        concurrency=int(local_cfg.get("tcp_concurrency", tcp_cfg.get("concurrency", 250))),
    )
    alive.sort(key=lambda item: (item[1], item[0]["port"], item[0]["host"]))
    print("[tcp] alive={} in {:.1f}s".format(len(alive), time.monotonic() - t_tcp))
    sys.stdout.flush()

    # 5. 本机 sing-box 实测
    real = []
    speed_tested = 0
    if speed_cfg.get("enabled", True) and alive:
        pool = pick_pool(alive, int(local_cfg.get("prefilter", 1000)), int(local_cfg.get("cf_quota", 100)))
        speed_tested = len(pool)
        try:
            real, skipped = speedtest.run(pool, speed_cfg)
        except Exception as exc:
            print("[speed] FAIL {} -> fallback to TCP order".format(exc))
            real, skipped = [], 0
        real = rank_real(real)
        print("[speed] prefilter={} ok={} unsupported={}".format(speed_tested, len(real), skipped))
        sys.stdout.flush()

    # 6. 选出最终输出
    final = []
    used = set()
    for item in real:
        if len(final) >= max_output:
            break
        final.append({"node": item["node"], "latency_ms": item["latency_ms"],
                      "speed_bps": item["speed_bps"], "region": item.get("region"), "real": True})
        used.add(id(item["node"]))
    for node, tcp_ms in alive:
        if len(final) >= max_output:
            break
        if id(node) in used:
            continue
        final.append({"node": node, "latency_ms": tcp_ms, "speed_bps": None, "region": None, "real": False})

    # 7. 质量闸门：结果太少就不发布，保留上一次的 dist/local
    min_alive = int(settings.get("min_alive", 30))
    if len(final) < min_alive:
        print("[gate] output={} < min_alive={}, skip publishing".format(len(final), min_alive))
        return 1

    now_label = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    proto_counts = Counter(item["node"]["protocol"] for item in final)
    stats = {
        "mode": "local",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.monotonic() - started, 1),
        "sources_total": len(fetched),
        "sources_ok": sources_ok,
        "failed_sources": failed_sources,
        "raw_lines": raw_lines,
        "parsed": len(parsed),
        "invalid": invalid,
        "unsupported": unsupported,
        "unique": len(unique),
        "checked": len(targets),
        "alive": len(alive),
        "speed_tested": speed_tested,
        "speed_ok": len(real),
        "output": len(final),
        "by_protocol": {p: proto_counts.get(p, 0) for p in parse.SUPPORTED},
        "top": [
            {
                "protocol": item["node"]["protocol"],
                "name": item["node"].get("name", ""),
                "host": item["node"]["host"],
                "port": item["node"]["port"],
                "latency_ms": item["latency_ms"],
                "speed_kbps": round(item["speed_bps"] / 1024.0, 1) if item["speed_bps"] is not None else None,
                "region": item.get("region"),
            }
            for item in final[:20]
        ],
    }

    # 8. 输出 + 发布
    render.write_dist(out_dir, final)
    render.write_stats(out_dir, stats)
    publish(now_label)

    print(
        "[done] local raw={} parsed={} unique={} alive={} speed_ok={} output={} in {}s".format(
            raw_lines, len(parsed), len(unique), len(alive), len(real), len(final), stats["elapsed_s"],
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(run())
