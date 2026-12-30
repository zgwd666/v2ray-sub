"""聚合主流程：抓取 → 解码 → 解析 → 静态校验 → 去重 → TCP 初筛 → 国内可达性打分 → sing-box 真实测速 → 综合排序截断 → 输出。"""
import concurrent.futures
import json
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check  # noqa: E402
import china  # noqa: E402
import fetch  # noqa: E402
import parse  # noqa: E402
import render  # noqa: E402
import speedtest  # noqa: E402


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def collect(settings):
    """并发抓取所有启用的源，返回 [(source, lines, error), ...]。"""
    cfg = load_json(os.path.join(ROOT, "config", "sources.json"))
    sources = [s for s in cfg.get("sources", []) if s.get("enabled", True)]
    fetch_cfg = settings.get("fetch", {})
    timeout = float(fetch_cfg.get("timeout", 10))
    retries = int(fetch_cfg.get("retries", 1))
    concurrency = max(1, int(fetch_cfg.get("concurrency", 8)))

    def one(src):
        try:
            text = fetch.fetch_source(src["url"], timeout=timeout, retries=retries)
            return src, fetch.decode_payload(text), None
        except Exception as exc:
            return src, [], str(exc)

    results = []
    if not sources:
        return results
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        for res in pool.map(one, sources):
            results.append(res)
    return results


def is_cf_host(host):
    """节点主机是否是 Cloudflare 任播 IP。"""
    return china.is_cf_ip(host)


def _alive_order_key(pair, scores):
    """国内可达性分高者优先；同分按境外 TCP 延迟、端口、主机排序。"""
    node, tcp_ms = pair
    return (-scores.get(id(node), 0), tcp_ms if tcp_ms is not None else 10 ** 9, node["port"], node["host"])


def source_tier(node):
    """来源分层（按节点名里的来源标记）：数字越小越优先，4 = 直接剔除。

    0 档：名称含 t.me/ 或 @ripaojiedian（高置信来源）
    1 档：其余非 @Raydikalx、非 @HardVpn_robot 的节点
    2 档：@Raydikalx 且域名入口
    3 档：@Raydikalx 且纯 IP 入口
    4 档：@HardVpn_robot（两批真代理复核各 0/22，全部失败，不进候选池也不进输出）
    依据 af50de7（750 条）与 95ecbed（1500 条）两批逐节点真代理复核，奇偶分半稳定：
    t.me/ 34.3% / 21.5%，@ripaojiedian 71.4% / 100%，@Raydikalx 域名入口 14.7% / 19.7%，
    @Raydikalx 纯 IP 5.7% / 2.2%，其余来源 8.3% / 5.0%。
    """
    name = (node.get("name") or "").lower()
    if "@hardvpn_robot" in name:
        return 4
    if "t.me/" in name or "@ripaojiedian" in name:
        return 0
    if "@raydikalx" in name:
        return 2 if not china.is_ip(node.get("host") or "") else 3
    return 1


def pick_pool(alive, size, cf_quota, scores=None, cf_flags=None):
    """从 TCP 存活节点里挑真实测速候选。

    先剔除 @HardVpn_robot 来源，再按国内可用性打分（见 china.py）从高到低排：
    非 Cloudflare 入口整体优先，同分按境外 TCP 延迟。Cloudflare 入口只在 cf_quota 个名额内
    进候选池（CF 入口真实代理成功率仅 0.9%，不能让它刷屏）；名额有剩余时再补给 CF。
    """
    scores = scores or {}
    cf_flags = cf_flags or {}
    ranked = sorted([pair for pair in alive if source_tier(pair[0]) != 4],
                    key=lambda pair: _alive_order_key(pair, scores))
    pool = []
    deferred = []
    cf_used = 0
    for pair in ranked:
        if len(pool) >= size:
            break
        if cf_flags.get(id(pair[0])):
            if cf_used < cf_quota:
                pool.append(pair)
                cf_used += 1
            else:
                deferred.append(pair)
        else:
            pool.append(pair)
    for pair in deferred:
        if len(pool) >= size:
            break
        pool.append(pair)
    return pool


PORT_TIER1 = frozenset((443, 8443, 8080, 2053))
# 末档端口：真实代理复核里 0 命中（52014 为 0/803；1270 与其余高位端口 0~0.3%）
PORT_TIER3 = frozenset((1270, 52014))


def _port_tier(node):
    """端口档：0=443/8443/8080/2053，1=其余标准端口，2=1270、52014 及 >=10000 高位端口。"""
    port = node.get("port") or 0
    if port in PORT_TIER1:
        return 0
    if port in PORT_TIER3 or port >= 10000:
        return 2
    return 1


def _final_tier_key(item, cf_flags, scores):
    """最终输出排序键（第 6 步）：结构性特征为主，云端实测的延迟/速度只作最后的同分 tie-break。

    依据 95ecbed 的 1500 条逐节点真实代理复核（本机 sing-box + gstatic 204 + baidu 200）：
    - Actions 实测的“低延迟 + 高速度”是负向信号：0-100ms 命中 0/26、100-200ms 4/103，
      >=500ms 却是 92/951；>=10MB/s 命中 1.4%，0-5MB/s 为 14.0%（多是 52014 端口的
      美国优选 IP，国内连不上），所以延迟/速度只能放在最后当 tie-break；
    - china.score 分桶命中率单调：80+ 20.5% > 70-80 13.0% > 60-70 9.4% < 60 3.2%；
    - CF 入口真实代理成功率仅 0.9%，仍整体排在非 CF 之后。
    顺序：① 非 CF 在前；② 来源分层（见 source_tier：t.me/ 与 @ripaojiedian > 其余来源 >
    @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 剔除）；③ 端口档；④ china.score 降序；
    ⑤ vless 先于 vmess、非裸 tcp 先于裸 tcp；⑥ 同分才沿用调用方保留的 rank_real 延迟/速度顺序
    （稳定排序）。来源分层依据 af50de7 与 95ecbed 两批逐节点真代理复核（奇偶分半稳定）：
    t.me/ 34.3% / 21.5%，@ripaojiedian 71.4% / 100%，其余来源 8.3% / 5.0%，
    @Raydikalx 域名入口 14.7% / 19.7% vs 纯 IP 5.7% / 2.2%，@HardVpn_robot 两批各 0/22。
    """
    node = item["node"]
    proto = node.get("protocol")
    if proto == "vless":
        proto_rank = 0
    elif proto == "trojan":
        proto_rank = 1
    elif proto == "vmess":
        proto_rank = 2
    else:
        proto_rank = 3
    transport = (node.get("transport") or "").lower()
    transport_rank = 1 if transport in ("", "tcp") else 0
    return (1 if cf_flags.get(id(node)) else 0, source_tier(node), _port_tier(node),
            -scores.get(id(node), 0), proto_rank, transport_rank)


def rank_real(items):
    """综合打分：真实延迟排名（越低越好）+ 下载速度排名（越快越好），各占一半权重。"""
    n = len(items)
    if n == 0:
        return items
    by_lat = sorted(range(n), key=lambda i: (items[i]["latency_ms"], -items[i]["speed_bps"]))
    by_spd = sorted(range(n), key=lambda i: (-items[i]["speed_bps"], items[i]["latency_ms"]))
    denom = max(1, n - 1)
    score = [0.0] * n
    for rank, i in enumerate(by_lat):
        score[i] += 0.5 * rank / denom
    for rank, i in enumerate(by_spd):
        score[i] += 0.5 * rank / denom
    for i, item in enumerate(items):
        item["score"] = round(score[i], 4)
    items.sort(key=lambda it: (it["score"], it["latency_ms"], -it["speed_bps"]))
    return items


def run():
    started = time.monotonic()
    settings = load_json(os.path.join(ROOT, "config", "settings.json"))
    dist_dir = os.path.join(ROOT, "dist")
    all_path = os.path.join(dist_dir, "all.txt")

    # 1. 抓取 + 解码
    fetched = collect(settings)

    # 2. 解析
    parsed = []
    raw_lines = 0
    invalid = 0
    unsupported = 0
    sources_ok = 0
    failed_sources = []
    for src, lines, err in fetched:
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
        print("[fetch] ok   {} -> {} lines, {} parsed".format(src.get("name", "?"), len(lines), got))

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

    # 4. TCP 初筛
    tcp_cfg = settings.get("tcp_check", {})
    checked = 0
    if tcp_cfg.get("enabled", True):
        candidates = unique[: int(tcp_cfg.get("max_check", 30000))]
        checked = len(candidates)
        alive = check.check_nodes(
            candidates,
            timeout=float(tcp_cfg.get("timeout", 3.0)),
            concurrency=int(tcp_cfg.get("concurrency", 100)),
        )
        alive.sort(key=lambda item: (item[1], item[0]["port"], item[0]["host"]))
    else:
        alive = [(node, None) for node in unique]

    # 4.5 国内可达性打分：云端在境外，只能按节点特征预估“国内是否更可能连上”。
    # 打分只决定优先级，不改变实测结论；域名入口先解析成 IP 以识别 Cloudflare。
    scores = {}
    cf_flags = {}
    if alive:
        ip_map = china.resolve_hosts([pair[0] for pair in alive])
        for node, _ in alive:
            ip = ip_map.get((node.get("host") or "").lower())
            scores[id(node)] = china.score(node, ip)
            cf_flags[id(node)] = china.is_cf_ip(node["host"] if china.is_ip(node["host"]) else ip)
        high = sum(1 for value in scores.values() if value >= 50)
        print("[china] resolved={} scored={} high(>=50)={}".format(len(ip_map), len(scores), high))

    # 5. 真实测速：对国内可达性得分高的一批节点，用 sing-box 实测延迟与下载速度
    max_output = int(settings.get("max_output", 500))
    speed_cfg = settings.get("speed_check", {})
    speed_tested = 0
    speed_skipped = 0
    real = []
    if speed_cfg.get("enabled", True) and alive:
        pool = pick_pool(alive, int(speed_cfg.get("prefilter", 2000)), int(speed_cfg.get("cf_quota", 200)),
                         scores, cf_flags)
        speed_tested = len(pool)
        try:
            real, speed_skipped = speedtest.run(pool, speed_cfg)
        except Exception as exc:
            print("[speed] FAIL {} -> fallback to TCP order".format(exc))
            real = []
        real = rank_real(real)
        # 实测通过的节点里按结构性特征排（见 _final_tier_key）：非 CF 在前 > 来源分层（t.me/ 与
        # @ripaojiedian > 其余来源 > @Raydikalx 域名入口 > @Raydikalx 纯 IP，@HardVpn_robot 剔除）
        # > 端口档（443/8443/8080/2053 > 其余标准端口 > 末档）> china.score 降序 > vless 先于 vmess、
        # 非裸 tcp 先于裸 tcp；全部同分时才沿用 rank_real 的云端延迟/速度顺序（Python 排序是稳定的）
        real.sort(key=lambda item: _final_tier_key(item, cf_flags, scores))
        print("[speed] prefilter={} ok={} unsupported={}".format(
            speed_tested, len(real), speed_skipped))

    # 6. 选出最终输出：名额全部来自“云端 sing-box 实测通过”的节点（不再用 TCP 可达节点补齐）。
    #    排序按 _final_tier_key：非 CF 在前 > 来源分层 > 端口档 > china.score 降序 > 协议/传输 >
    #    实测延迟/速度。@HardVpn_robot 来源直接排除（pick_pool 已剔除，这里再兜底一次）；
    #    末档端口（1270、52014、>=10000）不补齐（真实代理命中率≈0）；
    #    CF 入口整体设上限 max_cf，不允许占满输出。
    max_cf = int(settings.get("max_cf", 150))
    final = []
    used = set()
    cf_used = 0

    for item in real:
        if len(final) >= max_output:
            break
        node = item["node"]
        if source_tier(node) == 4:
            continue  # @HardVpn_robot 直接排除
        if _port_tier(node) == 2:
            continue  # 末档不补齐
        if cf_flags.get(id(node)) and cf_used >= max_cf:
            continue
        final.append({"node": node, "latency_ms": item["latency_ms"], "speed_bps": item["speed_bps"],
                      "region": item.get("region"), "real": True, "china_score": scores.get(id(node), 0)})
        used.add(id(node))
        if cf_flags.get(id(node)):
            cf_used += 1

    # 7. 质量闸门：存活太少、或本轮真实测速通过数过低（测速异常 / 回退纯 TCP）时，不覆盖上一次结果
    min_alive = int(settings.get("min_alive", 30))
    if len(final) < min_alive and os.path.exists(all_path):
        print("[gate] alive={} < min_alive={}, keep previous dist untouched".format(len(final), min_alive))
        return 0
    min_speed_ok = int(settings.get("min_speed_ok", 300))
    if len(real) < min_speed_ok and os.path.exists(all_path):
        print("[gate] speed_ok={} < min_speed_ok={}, keep previous dist untouched".format(len(real), min_speed_ok))
        return 0

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    proto_counts = Counter(item["node"]["protocol"] for item in final)
    stats = {
        "updated_at": now,
        "elapsed_s": round(time.monotonic() - started, 1),
        "sources_total": len(fetched),
        "sources_ok": sources_ok,
        "failed_sources": failed_sources,
        "raw_lines": raw_lines,
        "parsed": len(parsed),
        "invalid": invalid,
        "unsupported": unsupported,
        "unique": len(unique),
        "checked": checked,
        "alive": len(alive),
        "speed_tested": speed_tested,
        "speed_ok": len(real),
        "output": len(final),
        "china_high": sum(1 for item in final if item.get("china_score", 0) >= 50),
        "cf_entry": cf_used,
        "real_non_cf": sum(1 for item in final if item.get("real") and not cf_flags.get(id(item["node"]))),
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
                "china_score": item.get("china_score", 0),
            }
            for item in final[:20]
        ],
    }

    # 8. 输出
    render.write_dist(dist_dir, final)
    render.write_stats(dist_dir, stats)
    readme = render.render_readme(stats, settings)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(readme)

    print(
        "[done] raw={} parsed={} unique={} invalid={} unsupported={} alive={} speed_ok={} output={} in {}s".format(
            raw_lines, len(parsed), len(unique), invalid, unsupported, len(alive), len(real), len(final),
            stats["elapsed_s"],
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(run())
