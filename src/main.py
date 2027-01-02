"""聚合主流程：抓取 → 解码 → 解析 → 静态校验 → 去重 → TCP 初筛 → 国内可达性打分 →
sing-box 真实检测（延迟 + 出口地区 + AI 纯净度，不测下载速度）→ 可用优先、纯净度 → 延迟 → 亚洲排序截断 → 输出。"""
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
import domestic  # noqa: E402
import fetch  # noqa: E402
import parse  # noqa: E402
import purity  # noqa: E402
import render  # noqa: E402
import source_mgmt  # noqa: E402
import speedtest  # noqa: E402


def load_json(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


def collect(settings, sources_doc=None, now_ts=None):
    """并发抓取所有启用的源 + 到期的自动停用复检源，返回 [(source, lines, error, recheck), ...]。

    手动停用的源（enabled=false 且没有 disabled_reason）不会被复检；自动停用的源
    每 source_management.recheck_days 天临时抓取一次，用于判断能否恢复。
    """
    if sources_doc is None:
        sources_doc = load_json(os.path.join(ROOT, "config", "sources.json"))
    if now_ts is None:
        now_ts = time.time()
    mgmt_cfg = settings.get("source_management") or {}
    active = []
    for src in sources_doc.get("sources", []):
        if src.get("enabled", True):
            active.append((src, False))
        elif source_mgmt.is_recheck_due(src, now_ts, mgmt_cfg):
            active.append((src, True))
    fetch_cfg = settings.get("fetch", {})
    timeout = float(fetch_cfg.get("timeout", 10))
    retries = int(fetch_cfg.get("retries", 1))
    concurrency = max(1, int(fetch_cfg.get("concurrency", 8)))

    def one(pair):
        src, recheck = pair
        try:
            text = fetch.fetch_source(src["url"], timeout=timeout, retries=retries)
            return src, fetch.decode_payload(text), None, recheck
        except Exception as exc:
            return src, [], str(exc), recheck

    results = []
    if not active:
        return results
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        for res in pool.map(one, active):
            results.append(res)
    return results


def is_cf_host(host):
    """节点主机是否是 Cloudflare 任播 IP。"""
    return china.is_cf_ip(host)


# 高置信来源加分：t.me/ 与 @ripaojiedian 在国内真代理复核里成功率为 50%（e1869b4 批次 33/66）
# 与 34%/21%（af50de7、95ecbed），明显高于其余来源，计入国内可用性综合分（见 cn_priority）。
CN_SOURCE_BONUS = {0: 40}

# 节点名里的国旗/国家关键词只用于在送测名额里给亚洲节点一点加分（见 purity.asia_hint），
# 最终是否亚洲以 sing-box 实测的出口地区为准。
ASIA_HINT_BOOST = {2: 10, 1: 5, 0: 0}

# 国内可用性综合分只分档参与最终排序（除以该桶宽后取整再降序），避免几十份的分数差
# 让一个延迟 4 秒、纯净度更低的节点压过几秒内、7/7 的节点；同档内改由 AI 纯净度、
# 延迟、亚洲等实测项决定。依据仍是多轮真代理复核，但只作为分档信号使用。
CN_PRIORITY_BUCKET = 20


def cn_priority(node, score):
    """国内可用性综合分 = china.score（域名入口、grpc/ws、TLS、8443/443、vless/trojan、非 CF）
    + 高置信来源加分（t.me/ 与 @ripaojiedian +40）。越高越可能在国内连得上。

    依据多轮本机对输出节点的真代理复核（sing-box 出站 + gstatic 204 + baidu 200）：
    域名入口 26.3% vs 纯 IP 4.1%；score 分桶单调（80+ 20.5%、70-80 13.0%、60-70 9.4%、<60 3.2%）；
    t.me/ 与 @ripaojiedian 33/66 vs 其余来源 3/55（用户独立复测 e1869b4）。
    """
    return int(score or 0) + CN_SOURCE_BONUS.get(source_tier(node), 0)


def _alive_order_key(pair, scores):
    """挑检测候选时的顺序：国内可用性综合分（含来源加分）+ 亚洲提示小加分，降序；
    同分按境外 TCP 延迟、端口、主机。保证 t.me/ 等高置信来源和域名入口先进入送测名额，
    而不是让 @Raydikalx 纯 IP 节点占满候选池。
    """
    node, tcp_ms = pair
    boost = ASIA_HINT_BOOST.get(purity.asia_hint(node), 0)
    return (-(cn_priority(node, scores.get(id(node), 0)) + boost),
            tcp_ms if tcp_ms is not None else 10 ** 9, node["port"], node["host"])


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
    """从 TCP 存活节点里挑真实检测候选。

    先剔除 @HardVpn_robot 来源，再按国内可用性综合分（见 cn_priority：china.score + 来源加分）
    加亚洲提示小加分从高到低排，同分按境外 TCP 延迟。Cloudflare 入口只在 cf_quota 个名额内
    进候选池（CF 入口国内真实代理成功率仅 0.9%，不能让它刷屏）；名额有剩余时再补给 CF。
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
    """最终输出排序键（第 6 步）：可用第一 → 纯净第二 → 延迟第三 → 亚洲第四。

    进入这里的前提是“延迟 204 通过 + 必检 AI（OpenAI/ChatGPT）通过”（见第 6 步）。
    Cloudflare Actions 在境外机房只能证明节点在境外可用，不能证明国内连得上，所以用多轮
    国内真代理复核验证过的结构特征来排：
    1. 非 Cloudflare 入口在前（CF 入口国内真实代理成功率约 0.9%）；
    2. 可用性：国内可用性综合分（见 cn_priority）= china.score（非 CF +30、域名入口 +30、
       grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25）
       + 高置信来源加分（t.me/ 与 @ripaojiedian +40）；纯 IP 入口的 @Raydikalx 节点因此排在后面；
       按 CN_PRIORITY_BUCKET 分档降序（同一桶内不再细分，交给后面的实测项）；
    3. 纯净度：AI 通过数 ai_pass 降序（OpenAI、Claude、Gemini、AI Studio、Grok、Copilot、
       Anthropic 通过数，OpenAI 必检不过不收录）；
    4. 延迟：实测延迟升序（gstatic generate_204 的 204 往返时间）；
    5. 亚洲分档（purity.asia_tier，出口地区来自 Cloudflare trace 的 loc）：
       0 = 日本 / 新加坡 / 韩国 / 台湾；1 = 其余亚洲；2 = 非亚洲；
    6. 同分细化（基本只在以上全部相同时生效）：端口档 → vless/trojan 先于 vmess、
       非裸 tcp 先于裸 tcp。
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
    latency = item.get("latency_ms")
    lat_key = latency if latency is not None else 10 ** 9
    return (1 if cf_flags.get(id(node)) else 0,
            -(cn_priority(node, scores.get(id(node), 0)) // CN_PRIORITY_BUCKET),
            -int(item.get("ai_pass") or 0),
            lat_key,
            purity.asia_tier(item.get("region")),
            _port_tier(node), proto_rank, transport_rank)


def rank_real(items):
    """只按实测延迟升序（越低越好）；下载速度不再检测、也不参与排序。"""
    items.sort(key=lambda it: (it["latency_ms"] if it["latency_ms"] is not None else 10 ** 9))
    return items


def run():
    started = time.monotonic()
    settings = load_json(os.path.join(ROOT, "config", "settings.json"))
    dist_dir = os.path.join(ROOT, "dist")
    all_path = os.path.join(dist_dir, "all.txt")

    # 1. 抓取 + 解码
    run_started_ts = time.time()
    sources_path = os.path.join(ROOT, "config", "sources.json")
    history_path = os.path.join(ROOT, "source_history.json")
    sources_doc = load_json(sources_path)
    mgmt_cfg = settings.get("source_management") or {}
    history_doc = source_mgmt.load_history(history_path)
    fetched = collect(settings, sources_doc, run_started_ts)
    sources_by_name = {s.get("name"): s for s in sources_doc.get("sources", [])}

    # 每源本轮统计：lines / parsed / unique / alive / tested / latency_ok / pure / final /
    # domestic_tier3 / fetch_fail（另带 recheck 标记表示这是停用源的到期复检轮）
    round_stats = {}

    # 2. 解析
    parsed = []
    raw_lines = 0
    invalid = 0
    unsupported = 0
    sources_ok = 0
    failed_sources = []
    for src, lines, err, recheck in fetched:
        name = src.get("name", "?")
        rec = round_stats.setdefault(name, source_mgmt.blank_stats())
        rec["recheck"] = bool(recheck)
        if err:
            rec["fetch_fail"] = 1
            failed_sources.append("{}: {}".format(name, err))
            print("[fetch] FAIL {} -> {}{}".format(name, err, " (recheck)" if recheck else ""))
            continue
        sources_ok += 1
        rec["lines"] = len(lines)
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
            node["_source"] = name  # 记录节点来源，供每源贡献统计与自动管理使用
            parsed.append(node)
            got += 1
        rec["parsed"] = got
        print("[fetch] ok   {} -> {} lines, {} parsed{}".format(
            name, len(lines), got, " (recheck)" if recheck else ""))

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
        rec = round_stats.get(node.get("_source"))
        if rec is not None:
            rec["unique"] += 1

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
    for node, _tcp_ms in alive:
        rec = round_stats.get(node.get("_source"))
        if rec is not None:
            rec["alive"] += 1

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

    # 5. 真实检测：从候选池里用 sing-box 实测延迟（204）、出口地区和 AI 纯净度（不测下载速度）
    max_output = int(settings.get("max_output", 500))
    speed_cfg = settings.get("speed_check", {})
    speed_tested = 0
    speed_skipped = 0
    speed_counts = {"latency_ok": 0, "ai_ok": 0}
    real = []
    dom_cfg = settings.get("domestic", {}) or {}
    dom_targets = []
    dom_map = {}
    dom_results = {}
    if speed_cfg.get("enabled", True) and alive:
        pool = pick_pool(alive, int(speed_cfg.get("prefilter", 2000)), int(speed_cfg.get("cf_quota", 200)),
                         scores, cf_flags)
        speed_tested = len(pool)
        for pair in pool:
            rec = round_stats.get(pair[0].get("_source"))
            if rec is not None:
                rec["tested"] += 1
        pool_tiers = Counter(source_tier(pair[0]) for pair in pool)
        pool_hint = Counter(purity.asia_hint(pair[0]) for pair in pool)
        print("[pool] size={} by_source_tier={} asia_hint={} cf={}".format(
            speed_tested, dict(sorted(pool_tiers.items())), dict(sorted(pool_hint.items())),
            sum(1 for pair in pool if cf_flags.get(id(pair[0])))))
        try:
            real, speed_skipped, speed_counts = speedtest.run(pool, speed_cfg)
        except Exception as exc:
            print("[speed] FAIL {} -> fallback to TCP order".format(exc))
            real = []
        # 每源延迟 204 通过数（speedtest 在 counters 里按 _source 细分，含之后 OpenAI 未通过的节点）
        for name, count in (speed_counts.get("latency_ok_by_source") or {}).items():
            rec = round_stats.get(name)
            if rec is not None:
                rec["latency_ok"] = int(count)
        # 每源纯净节点数（延迟 204 + 必检 AI 通过，real 中按 _source 计数）
        for item in real:
            rec = round_stats.get(item["node"].get("_source"))
            if rec is not None:
                rec["pure"] += 1
        real = rank_real(real)
        # 实测通过的节点按“可用 > 纯净度 > 延迟 > 亚洲”排序（见 _final_tier_key）：
        # 非 CF 在前 > 国内可用性综合分降序（china.score + 高置信来源 +40）> ai_pass 降序 >
        # 实测延迟升序 > 亚洲分档 > 端口档 > 协议/传输（同分稳定排序）
        real.sort(key=lambda item: _final_tier_key(item, cf_flags, scores))
        print("[speed] prefilter={} ok={} unsupported={}".format(
            speed_tested, len(real), speed_skipped))

        # 5.5 国内三网 tcping 可达性（api.hk0.cc，免费无鉴权 tcping 接口）：只探当前排序前 take 条
        #     候选（host:port 去重），不探 5000 条送测池。口径是“国内电信/联通/移动节点能否与节点入口
        #     host:port 完成 TCP 握手”，不等于完整代理可用，更不等于国内能直接打开 ChatGPT。
        #     fail-open：探测失败/接口限流或改协议/缺依赖时所有 cn_tier=None，
        #     排序键退化为 (3, _final_tier_key(...))，与改动前完全一致。
        if dom_cfg.get("enabled", True) and real:
            take = max(0, int(dom_cfg.get("take", 400)))
            for item in real[:take]:
                target = domestic.target_key(item["node"])
                if target and target not in dom_map:
                    dom_map[target] = None
                    dom_targets.append(target)
            if dom_targets:
                try:
                    dom_results = domestic.probe(dom_targets, dom_cfg) or {}
                except Exception as exc:
                    print("[domestic] FAIL {}: {} -> fall back to existing order".format(
                        type(exc).__name__, str(exc)[:200]))
                    dom_results = {}
                dom_map.update(dom_results)
        for item in real:
            target = domestic.target_key(item["node"])
            entry = dom_map.get(target)
            item["cn_tier"] = domestic.tier(entry) if entry is not None else None
        # 最终排序：先按国内三网可达档位 dom_rank（3→0、2→1、1→2、None→3、0→4），
        # 同档再按原 _final_tier_key（非 CF → 国内可用综合分 → AI 纯净度 → 延迟 → 亚洲…）。
        # 不直接剔除 tier 0 节点，只排到未探测节点之后（前 200 挤满可通节点时自然出不去）。
        real.sort(key=lambda item: (domestic.dom_rank(item.get("cn_tier")),
                                    _final_tier_key(item, cf_flags, scores)))
        dom_known = Counter(item.get("cn_tier") for item in real if item.get("cn_tier") is not None)
        print("[domestic] candidates={} with_result={} cache_hits={} real_tiers=3:{} 2:{} 1:{} 0:{}".format(
            len(dom_targets), sum(1 for t in dom_targets if dom_map.get(t) is not None),
            sum(1 for t in dom_targets if (dom_map.get(t) or {}).get("cached")),
            dom_known.get(3, 0), dom_known.get(2, 0), dom_known.get(1, 0), dom_known.get(0, 0)))

    # 5.6 到期复检源：本轮已走完整流程拿到实测结果。未达恢复门槛的复检源从 real 中剔除，
    #     不让它进入本轮输出（源码仍保持停用，由第 7.5 步记录复检失败并重排下次复检时间）。
    failed_recheck = set()
    for name, rec in round_stats.items():
        if not rec.get("recheck"):
            continue
        src = sources_by_name.get(name)
        if src is not None and not source_mgmt.recheck_ok(src, rec, mgmt_cfg):
            failed_recheck.add(name)
    if failed_recheck:
        real = [item for item in real if item["node"].get("_source") not in failed_recheck]
        for name in failed_recheck:
            round_stats[name]["pure"] = 0
        print("[sources] recheck not passed, excluded from output: {}".format(", ".join(sorted(failed_recheck))))

    # 6. 选出最终输出：名额全部来自“云端 sing-box 实测通过”的节点（不再用 TCP 可达节点补齐）。
    #    进入 final 前还要满足必检项：AI 纯净度硬门槛 openai_ok=True（经节点访问 OpenAI/ChatGPT
    #    检测地址返回 200），否则不计入。排序按 _final_tier_key：非 CF 在前 > 国内可用性综合分
    #    降序（域名入口、grpc/ws、443/8443、t.me/ 等高置信来源优先，纯 IP 的 @Raydikalx 靠后）>
    #    AI 通过数降序 > 实测延迟升序 > 亚洲分档 > 端口档 > 协议/传输。这样前 200 条先保证
    #    “国内更可能连得上”，同一可用档位里再优先 AI 更纯、延迟更低的节点，亚洲出口只作第四优先级。
    #    @HardVpn_robot 来源直接排除（pick_pool 已剔除，这里再兜底一次）；
    #    末档端口（1270、52014、>=10000）不补齐（真实代理命中率≈0）；
    #    CF 入口整体设上限 max_cf，不允许占满输出。
    max_cf = int(settings.get("max_cf", 150))
    max_latency = settings.get("max_latency_ms", 2500)
    final = []
    used = set()
    cf_used = 0

    for item in real:
        if len(final) >= max_output:
            break
        node = item["node"]
        if max_latency and item.get("latency_ms") is not None and item["latency_ms"] > max_latency:
            continue  # 延迟硬上限：实测 2.5 秒以上的节点不进前列（AI 达标也不收）
        if not item.get("openai_ok"):
            continue  # AI 纯净度硬门槛：OpenAI/ChatGPT 不通的节点不输出
        if source_tier(node) == 4:
            continue  # @HardVpn_robot 直接排除
        if _port_tier(node) == 2:
            continue  # 末档不补齐
        if cf_flags.get(id(node)) and cf_used >= max_cf:
            continue
        final.append({"node": node, "latency_ms": item["latency_ms"], "speed_bps": None,
                      "region": item.get("region"), "real": True, "china_score": scores.get(id(node), 0),
                      "openai_ok": True, "ai_pass": item.get("ai_pass", 0), "ai_total": item.get("ai_total", 0),
                      "ai_detail": item.get("ai_detail") or {}, "cn_tier": item.get("cn_tier")})
        used.add(id(node))
        if cf_flags.get(id(node)):
            cf_used += 1
        rec = round_stats.get(node.get("_source"))
        if rec is not None:
            rec["final"] += 1
            if item.get("cn_tier") == 3:
                rec["domestic_tier3"] += 1

    # 7. 质量闸门：入选太少、或本轮 AI 纯净节点（延迟 204 + OpenAI 必检通过）过少（检测异常）时，
    #    不覆盖上一次结果
    min_alive = int(settings.get("min_alive", 30))
    if len(final) < min_alive and os.path.exists(all_path):
        print("[gate] output={} < min_alive={}, keep previous dist untouched".format(len(final), min_alive))
        return 0
    min_pure_ok = int(settings.get("min_pure_ok", 10))
    if len(real) < min_pure_ok and os.path.exists(all_path):
        print("[gate] pure_ok={} < min_pure_ok={}, keep previous dist untouched".format(len(real), min_pure_ok))
        return 0

    # 7.5 源自动管理：把本轮各源统计追加到 source_history.json，执行自动停用 / 复检恢复 /
    #     试用期转正与淘汰，并把结果写回 config/sources.json（由工作流随产出一起提交）。
    #     质量判定依赖完整一轮的 final / domestic_tier3，所以放在质量闸门之后；闸门拦下的
    #     异常轮不写历史、不改开关，避免把检测故障误判成源质量下降。
    round_now = time.time()
    now = datetime.fromtimestamp(round_now, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    source_summary = []
    try:
        new_sources_doc, new_history_doc, source_actions = source_mgmt.apply_round(
            sources_doc, history_doc, round_stats, round_now, mgmt_cfg)
        source_mgmt.save_sources(sources_path, new_sources_doc)
        source_mgmt.save_history(history_path, new_history_doc)
        sources_doc, history_doc = new_sources_doc, new_history_doc
        source_summary = source_mgmt.build_sources_summary(
            sources_doc, history_doc, round_stats, mgmt_cfg, round_now)
        for action in source_actions:
            print("[sources] {}".format(action))
        print("[sources] round recorded: attempted={} enabled={} disabled={} probation={} pinned={}".format(
            len(round_stats),
            sum(1 for s in source_summary if s["enabled"]),
            sum(1 for s in source_summary if not s["enabled"]),
            sum(1 for s in source_summary if s["probation"]),
            sum(1 for s in source_summary if s["pinned"])))
    except Exception as exc:
        print("[sources] FAIL {}: {} -> config/history untouched".format(type(exc).__name__, str(exc)[:200]))

    proto_counts = Counter(item["node"]["protocol"] for item in final)
    region_counts = Counter((item.get("region") or "??") for item in final)
    ai_hist = Counter(int(item.get("ai_pass") or 0) for item in final)
    ai_total = int(final[0].get("ai_total") or 0) if final else 0
    # 国内三网 tcping 统计（口径：api.hk0.cc 探测入口 host:port 的 TCP 握手，不是完整代理可用）
    dom_out_tiers = Counter("unknown" if item.get("cn_tier") is None else str(item.get("cn_tier"))
                            for item in final)
    dom_carriers_hit = {c: 0 for c in domestic.CARRIERS}
    for item in final:
        entry = dom_map.get(domestic.target_key(item["node"]))
        if not isinstance(entry, dict):
            continue
        carriers = entry.get("carriers") or {}
        for carrier in domestic.CARRIERS:
            if carriers.get(carrier) is not None:
                dom_carriers_hit[carrier] += 1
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
        "latency_ok": speed_counts.get("latency_ok", 0),
        "openai_ok": speed_counts.get("ai_ok", 0),
        "pure_ok": len(real),
        "ai_total": ai_total,
        "output": len(final),
        "asia_output": sum(1 for item in final if purity.asia_tier(item.get("region")) < 2),
        "preferred_asia_output": sum(1 for item in final if purity.asia_tier(item.get("region")) == 0),
        "by_region": {k: v for k, v in region_counts.most_common()},
        "ai_histogram": {str(k): ai_hist.get(k, 0) for k in range(0, ai_total + 1)} if ai_total else {},
        "china_high": sum(1 for item in final if item.get("china_score", 0) >= 50),
        "cf_entry": cf_used,
        "real_non_cf": sum(1 for item in final if item.get("real") and not cf_flags.get(id(item["node"]))),
        "by_protocol": {p: proto_counts.get(p, 0) for p in parse.SUPPORTED},
        "by_source_tier": {str(k): sum(1 for item in final if source_tier(item["node"]) == k) for k in (0, 1, 2, 3)},
        "domain_entry": sum(1 for item in final if not china.is_ip(item["node"].get("host") or "")),
        "domestic": {
            "enabled": bool(dom_cfg.get("enabled", True)),
            "take": int(dom_cfg.get("take", 400)),
            "candidates": len(dom_targets),
            "with_result": sum(1 for t in dom_targets if isinstance(dom_map.get(t), dict)),
            "cache_hits": sum(1 for t in dom_targets if (dom_map.get(t) or {}).get("cached")),
            "probed": sum(1 for item in final if item.get("cn_tier") is not None),
            "by_tier": {str(k): dom_out_tiers.get(str(k), 0) for k in ("3", "2", "1", "0", "unknown")},
            "carriers_hit": dom_carriers_hit,
        },
        "sources": source_summary,
        "top": [
            {
                "protocol": item["node"]["protocol"],
                "name": item["node"].get("name", ""),
                "host": item["node"]["host"],
                "port": item["node"]["port"],
                "latency_ms": item["latency_ms"],
                "speed_kbps": None,
                "region": item.get("region"),
                "asia_tier": purity.asia_tier(item.get("region")),
                "openai_ok": bool(item.get("openai_ok")),
                "ai_pass": item.get("ai_pass", 0),
                "ai_total": item.get("ai_total", 0),
                "ai_detail": item.get("ai_detail") or {},
                "china_score": item.get("china_score", 0),
                "cn_priority": cn_priority(item["node"], item.get("china_score", 0)),
                "source_tier": source_tier(item["node"]),
                "domain_entry": not china.is_ip(item["node"].get("host") or ""),
                "cn_tier": item.get("cn_tier"),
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

    dom = stats["domestic"]
    print(
        "[done] raw={} parsed={} unique={} invalid={} unsupported={} alive={} tested={} pure_ok={} output={} asia={} "
        "domestic(probed={} t3={} t2={} t1={} t0={} unknown={}) in {}s".format(
            raw_lines, len(parsed), len(unique), invalid, unsupported, len(alive), speed_tested, len(real),
            len(final), stats["asia_output"],
            dom["probed"], dom["by_tier"]["3"], dom["by_tier"]["2"], dom["by_tier"]["1"],
            dom["by_tier"]["0"], dom["by_tier"]["unknown"], stats["elapsed_s"],
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(run())
