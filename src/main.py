"""聚合主流程：抓取 → 解码 → 解析 → 静态校验 → 去重 → TCP 测活 → 排序截断 → 输出。"""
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
import fetch  # noqa: E402
import parse  # noqa: E402
import render  # noqa: E402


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

    # 4. TCP 测活
    tcp_cfg = settings.get("tcp_check", {})
    checked = 0
    if tcp_cfg.get("enabled", True):
        candidates = unique[: int(tcp_cfg.get("max_check", 1500))]
        checked = len(candidates)
        alive = check.check_nodes(
            candidates,
            timeout=float(tcp_cfg.get("timeout", 3.0)),
            concurrency=int(tcp_cfg.get("concurrency", 100)),
        )
        alive.sort(key=lambda item: (item[1], item[0]["port"], item[0]["host"]))
    else:
        alive = [(node, None) for node in unique]

    # 5. 截断
    max_output = int(settings.get("max_output", 500))
    final = alive[:max_output]

    # 6. 质量闸门：存活太少时不覆盖上一次结果
    min_alive = int(settings.get("min_alive", 30))
    if len(final) < min_alive and os.path.exists(all_path):
        print("[gate] alive={} < min_alive={}, keep previous dist untouched".format(len(final), min_alive))
        return 0

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    proto_counts = Counter(node["protocol"] for node, _ in final)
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
        "output": len(final),
        "by_protocol": {p: proto_counts.get(p, 0) for p in parse.SUPPORTED},
        "top": [
            {
                "protocol": node["protocol"],
                "name": node.get("name", ""),
                "host": node["host"],
                "port": node["port"],
                "latency_ms": latency,
            }
            for node, latency in final[:20]
        ],
    }

    # 7. 输出
    render.write_dist(dist_dir, final)
    render.write_stats(dist_dir, stats)
    readme = render.render_readme(stats, settings)
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(readme)

    print(
        "[done] raw={} parsed={} unique={} invalid={} unsupported={} alive={} output={} in {}s".format(
            raw_lines, len(parsed), len(unique), invalid, unsupported, len(alive), len(final),
            stats["elapsed_s"],
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(run())
