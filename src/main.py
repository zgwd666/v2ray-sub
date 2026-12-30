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


def pick_pool(alive, size, cf_quota, scores=None, cf_flags=None):
    """从 TCP 存活节点里挑真实测速候选。

    先按国内可达性打分（见 china.py）从高到低排，同分按境外 TCP 延迟；
    Cloudflare 入口节点最可能在国内直连可用，但只给 cf_quota 个名额，
    其余名额留给非 Cloudflare 节点；名额有剩余时再补给被配额挡下的 CF 节点。
    """
    scores = scores or {}
    cf_flags = cf_flags or {}
    ranked = sorted(alive, key=lambda pair: _alive_order_key(pair, scores))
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
        # 实测通过的节点里，国内可达性高的类型排前面；同一档内保留“延迟 + 速度”的综合排序
        real.sort(key=lambda item: -scores.get(id(item["node"]), 0))
        print("[speed] prefilter={} ok={} unsupported={}".format(
            speed_tested, len(real), speed_skipped))

    # 6. 选出最终输出：实测通过的在前；不足 max_output 时按国内可达性打分从高到低补齐
    final = []
    used = set()
    for item in real:
        if len(final) >= max_output:
            break
        final.append({"node": item["node"], "latency_ms": item["latency_ms"],
                      "speed_bps": item["speed_bps"], "region": item.get("region"), "real": True,
                      "china_score": scores.get(id(item["node"]), 0)})
        used.add(id(item["node"]))
    for node, tcp_ms in sorted(alive, key=lambda pair: _alive_order_key(pair, scores)):
        if len(final) >= max_output:
            break
        if id(node) in used:
            continue
        final.append({"node": node, "latency_ms": tcp_ms, "speed_bps": None, "region": None, "real": False,
                      "china_score": scores.get(id(node), 0)})

    # 7. 质量闸门：存活太少时不覆盖上一次结果
    min_alive = int(settings.get("min_alive", 30))
    if len(final) < min_alive and os.path.exists(all_path):
        print("[gate] alive={} < min_alive={}, keep previous dist untouched".format(len(final), min_alive))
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
