"""源自动管理：记录每轮各源贡献、窗口聚合、自动停用 / 复检恢复 / 试用期转正与淘汰。

设计要点：
- 纯函数为主（apply_round 返回新的 sources 配置与历史），便于离线单测。
- 历史文件 source_history.json 保留最近 keep_days 天且最多 keep_rounds 轮。
- 质量停用只在“集齐最近 window_rounds 轮”且“累计 tested >= min_tested”时判定，
  单轮波动不会误伤；连续 fetch_fail_rounds 轮抓取失败单独触发（不受 tested 门槛限制）。
- pinned=true 的源跳过所有质量判定，只在连续 pinned_fetch_fail_days 天抓取失败时停用。
- 自动停用的源每 recheck_days 天复检一次（由 main.collect 临时抓取），单轮达到常规门槛记 1 次，
  连续 recheck_passes_needed 次恢复；恢复时清空该源历史，避免旧数据让它马上又被停用。
- probation=true 的试用源只观察 probation_rounds 轮：累计达到 probation_* 门槛转正，否则从配置移除。
"""
import copy
import json
import os
from datetime import datetime, timezone

METRIC_KEYS = ("lines", "parsed", "unique", "alive", "tested", "latency_ok",
               "pure", "final", "domestic_tier3", "fetch_fail")

DEFAULT_SOURCE_MANAGEMENT = {
    "enabled": True,
    "window_rounds": 5,
    "min_tested": 100,
    "min_unique": 200,
    "min_alive_rate": 0.2,
    "min_pure_rate": 0.05,
    "fetch_fail_rounds": 3,
    "pinned_fetch_fail_days": 7,
    "recheck_days": 7,
    "recheck_passes_needed": 2,
    "probation_rounds": 3,
    "probation_min_unique": 50,
    "probation_min_tested": 10,
    "probation_min_alive_rate": 0.2,
    "probation_min_pure_rate": 0.05,
    "keep_days": 7,
    "keep_rounds": 28,
    "discovery": {
        "enabled": True,
        "keywords": ["v2ray free nodes", "free v2ray", "v2ray subscription", "v2ray configs"],
        "pushed_days": 30,
        "min_stars": 50,
        "max_per_week": 2,
        "min_parsed": 50,
        "min_alive_rate": 0.2,
        "sample_nodes": 120,
        "branches": ["main", "master"],
        "paths": [
            "sub", "sub.txt", "v2ray.txt", "list.txt", "all.txt", "subscribe/v2ray.txt",
            "configs/all.txt", "all/configs_base64.txt", "All_Configs_base64_Sub.txt",
            "subscriptions/base64/all_sub.txt", "sub/sub_merge_base64.txt",
            "nodes/freeclashnode.txt", "configs.txt", "base64.txt", "clash.yaml",
        ],
        "fetch_timeout": 10,
        "tcp_timeout": 2.5,
        "tcp_concurrency": 100,
        "per_page": 30,
        "max_repos": 8,
        "max_urls_per_repo": 10,
    },
}


def merged_config(cfg=None):
    """合并默认配置（discovery 子字典单独合并），返回新字典。"""
    base = dict(DEFAULT_SOURCE_MANAGEMENT)
    cfg = cfg or {}
    for key, value in cfg.items():
        if key != "discovery":
            base[key] = value
    disc = dict(DEFAULT_SOURCE_MANAGEMENT["discovery"])
    disc.update(cfg.get("discovery") or {})
    base["discovery"] = disc
    return base


def _iso(ts):
    return datetime.fromtimestamp(float(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(value):
    """把 ISO 时间（Z 结尾）或 epoch 数字转成 epoch 秒；无法解析返回 None。"""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip()
    if not s:
        return None
    if s.endswith("Z"):
        s = s[:-1]
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc).timestamp()
        except ValueError:
            pass
    return None


def _num(value):
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return value
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _pct(value):
    return "{:g}%".format(round(float(value) * 100.0, 1))


def blank_stats():
    return {key: 0 for key in METRIC_KEYS}


def normalize_source(src):
    """补齐源条目的管理字段（原地修改并返回）。"""
    src.setdefault("enabled", True)
    src.setdefault("pinned", False)
    src.setdefault("probation", False)
    src.setdefault("disabled_reason", None)
    src.setdefault("disabled_at", None)
    src.setdefault("added_at", None)
    src.setdefault("recheck_pass", 0)
    return src


def load_history(path):
    """读取 source_history.json；文件缺失或损坏时返回空历史。"""
    try:
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
    except Exception:
        return {"version": 1, "updated_at": None, "rounds": []}
    if isinstance(raw, list):
        raw_rounds = raw
        updated = None
    elif isinstance(raw, dict):
        raw_rounds = raw.get("rounds") or []
        updated = raw.get("updated_at")
    else:
        raw_rounds = []
        updated = None
    rounds = []
    for item in raw_rounds:
        if not isinstance(item, dict):
            continue
        try:
            ts = float(item.get("ts"))
        except (TypeError, ValueError):
            continue
        srcs = item.get("sources") if isinstance(item.get("sources"), dict) else {}
        rounds.append({
            "ts": ts,
            "time": item.get("time") or _iso(ts),
            "sources": {str(k): dict(v) for k, v in srcs.items() if isinstance(v, dict)},
        })
    rounds.sort(key=lambda r: r["ts"])
    return {"version": 1, "updated_at": updated, "rounds": rounds}


def save_history(path, history):
    _write_json(path, history)


def save_sources(path, doc):
    _write_json(path, doc)


def _write_json(path, obj):
    parent = os.path.dirname(os.path.abspath(path))
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def record_round(history, now, round_stats):
    """把本轮各源统计追加到历史（只保留 METRIC_KEYS 与 recheck 标记）。"""
    now = float(now)
    rounds = history.setdefault("rounds", [])
    sources = {}
    for name, rec in (round_stats or {}).items():
        rec = rec if isinstance(rec, dict) else {}
        entry = {key: _num(rec.get(key, 0)) for key in METRIC_KEYS}
        if rec.get("recheck"):
            entry["recheck"] = True
        sources[str(name)] = entry
    rounds.append({"ts": now, "time": _iso(now), "sources": sources})
    history["updated_at"] = _iso(now)
    return history


def prune_history(history, now, cfg=None):
    """保留最近 keep_days 天且最多 keep_rounds 轮（按轮时间升序）。"""
    c = merged_config(cfg)
    keep_days = float(c.get("keep_days", 7))
    keep_rounds = int(c.get("keep_rounds", 28))
    rounds = [r for r in (history.get("rounds") or []) if isinstance(r, dict) and r.get("ts") is not None]
    if keep_days > 0:
        cutoff = float(now) - keep_days * 86400.0
        rounds = [r for r in rounds if float(r["ts"]) >= cutoff]
    rounds.sort(key=lambda r: float(r["ts"]))
    if keep_rounds > 0:
        rounds = rounds[-keep_rounds:]
    history["rounds"] = rounds
    return history


def source_entries(history, name):
    """返回某源在历史里的 [(ts, metrics), ...]（按时间升序）。"""
    out = []
    for round_item in sorted(history.get("rounds") or [], key=lambda r: float(r.get("ts", 0))):
        rec = (round_item.get("sources") or {}).get(name)
        if isinstance(rec, dict):
            out.append((float(round_item.get("ts", 0)), rec))
    return out


def aggregate(records):
    """把若干轮的指标记录求和，并给出 alive_rate = alive/unique、pure_rate = pure/tested。"""
    agg = blank_stats()
    agg["rounds"] = 0
    for rec in records:
        if not isinstance(rec, dict):
            continue
        for key in METRIC_KEYS:
            agg[key] += _num(rec.get(key, 0))
        agg["rounds"] += 1
    agg["alive_rate"] = (float(agg["alive"]) / agg["unique"]) if agg["unique"] else 0.0
    agg["pure_rate"] = (float(agg["pure"]) / agg["tested"]) if agg["tested"] else 0.0
    return agg


def _shortfalls(agg, label, min_unique, min_alive_rate, min_pure_rate):
    reasons = []
    if agg["unique"] < float(min_unique):
        reasons.append("{} unique {} < {}".format(label, agg["unique"], int(min_unique)))
    if agg["alive_rate"] < float(min_alive_rate):
        reasons.append("{}存活率 {} < {}".format(label, _pct(agg["alive_rate"]), _pct(min_alive_rate)))
    if agg["pure_rate"] < float(min_pure_rate):
        reasons.append("{}纯率 {} < {}".format(label, _pct(agg["pure_rate"]), _pct(min_pure_rate)))
    return reasons


def _probation_reasons(agg, c):
    reasons = []
    if agg["tested"] < int(c.get("probation_min_tested", 10)):
        reasons.append("试用 tested {} < {}".format(agg["tested"], int(c.get("probation_min_tested", 10))))
    reasons.extend(_shortfalls(agg, "试用", c.get("probation_min_unique", 50),
                               c.get("probation_min_alive_rate", 0.2), c.get("probation_min_pure_rate", 0.05)))
    return reasons


def probation_ok(agg, c):
    """试用期累计是否达标（tested 门槛 + unique / alive_rate / pure_rate）。"""
    return not _probation_reasons(agg, c)


def recheck_min_tested(c):
    """复检单轮的 tested 下限：常规门槛均摊到 window_rounds 轮（默认 100 / 5 = 20）。

    常规停用看最近 window_rounds 轮合计；复检只有一轮，用均摊下限既避免“测 1 条过 1 条”
    的假达标，也不会让每轮实测 20~99 条但质量良好的源永远达不到累计 100 条而无法恢复。
    """
    tested = int(c.get("min_tested", 100))
    rounds = max(1, int(c.get("window_rounds", 5)))
    return max(1, (tested + rounds - 1) // rounds)


def recheck_ok(src, rec, cfg=None):
    """复检单轮是否达标。普通源要求 unique / 存活率 / 纯率达标且 tested >= recheck_min_tested；
    试用源用 probation 门槛。"""
    c = merged_config(cfg)
    rec = rec or {}
    if rec.get("fetch_fail"):
        return False
    agg = aggregate([rec])
    if src.get("probation"):
        return probation_ok(agg, c)
    if agg["tested"] < recheck_min_tested(c):
        return False
    return not _shortfalls(agg, "", c.get("min_unique", 200),
                           c.get("min_alive_rate", 0.2), c.get("min_pure_rate", 0.05))


def trailing_fetch_fails(records):
    """历史记录末尾连续抓取失败的轮数。"""
    count = 0
    for rec in reversed(records or []):
        if rec.get("fetch_fail"):
            count += 1
        else:
            break
    return count


def is_recheck_due(src, now, cfg=None):
    """被自动停用的源（有 disabled_reason）是否到了复检时间；手动停用的源不复检。"""
    if src.get("enabled", True):
        return False
    if not src.get("disabled_reason"):
        return False
    c = merged_config(cfg)
    disabled_ts = parse_iso(src.get("disabled_at"))
    if disabled_ts is None:
        return True
    return (float(now) - disabled_ts) >= float(c.get("recheck_days", 7)) * 86400.0


def _disable(src, now, reason, actions):
    name = src.get("name")
    src["enabled"] = False
    src["disabled_reason"] = reason
    src["disabled_at"] = _iso(now)
    src["recheck_pass"] = 0
    actions.append("disable {} ({})".format(name, reason))


def _drop_source_history(history, name):
    kept = []
    for round_item in history.get("rounds") or []:
        srcs = round_item.get("sources") or {}
        srcs.pop(name, None)
        if srcs:
            kept.append(round_item)
    history["rounds"] = kept


def apply_round(sources_doc, history_doc, round_stats, now, cfg=None):
    """记录一轮并执行自动开关。

    返回 (new_sources_doc, new_history, actions)；不修改传入对象。
    """
    c = merged_config(cfg)
    now = float(now)
    doc = copy.deepcopy(sources_doc or {})
    doc.setdefault("sources", [])
    for src in doc["sources"]:
        normalize_source(src)
    history = copy.deepcopy(history_doc or {"version": 1, "rounds": []})
    history.setdefault("rounds", [])
    history.setdefault("version", 1)
    actions = []

    record_round(history, now, round_stats or {})
    prune_history(history, now, c)

    if not c.get("enabled", True):
        actions.append("management disabled; round recorded only")
        return doc, history, actions

    window_rounds = max(1, int(c.get("window_rounds", 5)))
    min_tested = int(c.get("min_tested", 100))
    fetch_fail_rounds = max(1, int(c.get("fetch_fail_rounds", 3)))
    pinned_days = float(c.get("pinned_fetch_fail_days", 7))
    probation_rounds = max(1, int(c.get("probation_rounds", 3)))
    passes_needed = max(1, int(c.get("recheck_passes_needed", 2)))

    for src in list(doc["sources"]):
        name = src.get("name")
        entries = source_entries(history, name)
        records = [rec for _, rec in entries]

        # 1) 试用源：观察 probation_rounds 轮，达标转正，不达标移除（不再走自动停用）
        if src.get("probation"):
            if len(entries) >= probation_rounds:
                agg = aggregate(records[-probation_rounds:])
                if probation_ok(agg, c):
                    src["probation"] = False
                    actions.append(
                        "promote {} (probation passed: rounds={} unique={} tested={} pure={} final={})".format(
                            name, agg["rounds"], agg["unique"], agg["tested"], agg["pure"], agg["final"]))
                else:
                    reasons = _probation_reasons(agg, c)
                    doc["sources"] = [s for s in doc["sources"] if s.get("name") != name]
                    _drop_source_history(history, name)
                    actions.append("remove {} (probation failed: {})".format(
                        name, "; ".join(reasons) or "below threshold"))
            continue

        # 2) 已停用源：只在复检轮（round_stats 里带 recheck 标记）更新复检进度
        if not src.get("enabled", True):
            cur = (round_stats or {}).get(name)
            if isinstance(cur, dict) and cur.get("recheck"):
                src["disabled_at"] = _iso(now)  # 无论成败，下次复检从本次起再等 recheck_days 天
                if recheck_ok(src, cur, c):
                    src["recheck_pass"] = int(src.get("recheck_pass") or 0) + 1
                    if src["recheck_pass"] >= passes_needed:
                        src["enabled"] = True
                        src["disabled_reason"] = None
                        src["disabled_at"] = None
                        src["recheck_pass"] = 0
                        _drop_source_history(history, name)
                        actions.append("restore {} (recheck passed {}/{})".format(name, passes_needed, passes_needed))
                    else:
                        actions.append("recheck {} passed {}/{} (stays disabled)".format(
                            name, src["recheck_pass"], passes_needed))
                else:
                    src["recheck_pass"] = 0
                    actions.append("recheck {} failed (stays disabled)".format(name))
            continue

        # 3) 启用中的普通源
        if not entries:
            continue

        nfail = trailing_fetch_fails(records)
        if src.get("pinned"):
            # pinned 源跳过质量判定，只在连续 pinned_fetch_fail_days 天抓取失败时停用
            if nfail > 0:
                first_fail_ts = entries[-nfail][0]
                fail_span = now - first_fail_ts
                if fail_span >= pinned_days * 86400.0:
                    _disable(src, now, "pinned 源连续 {} 天抓取失败（{} 轮）".format(
                        int(fail_span // 86400), nfail), actions)
            continue

        if nfail >= fetch_fail_rounds:
            _disable(src, now, "连续 {} 轮抓取失败".format(nfail), actions)
            continue

        # 防抖：集齐 window_rounds 轮才做质量判定；累计 tested 不足 min_tested 不判
        if len(entries) < window_rounds:
            continue
        agg = aggregate(records[-window_rounds:])
        if agg["tested"] < min_tested:
            continue
        reasons = _shortfalls(agg, "近{}轮".format(window_rounds), c.get("min_unique", 200),
                              c.get("min_alive_rate", 0.2), c.get("min_pure_rate", 0.05))
        if reasons:
            _disable(src, now, "；".join(reasons), actions)

    return doc, history, actions


def build_sources_summary(sources_doc, history_doc, round_stats, cfg=None, now=None):
    """生成 stats.json 里的每源摘要（当前轮 + 近 keep_days 天合计），供 README 源状态表使用。"""
    c = merged_config(cfg)
    summary = []
    for src in (sources_doc or {}).get("sources", []):
        name = src.get("name")
        entries = source_entries(history_doc or {}, name)
        agg = aggregate([rec for _, rec in entries])
        cur = (round_stats or {}).get(name)
        current = ({key: _num(cur.get(key, 0)) for key in METRIC_KEYS}
                   if isinstance(cur, dict) and cur else None)
        recent = {key: agg[key] for key in ("rounds", "unique", "alive", "tested", "pure", "final",
                                            "domestic_tier3", "lines", "parsed", "latency_ok", "fetch_fail",
                                            "alive_rate", "pure_rate")}
        recent["days"] = int(c.get("keep_days", 7))
        summary.append({
            "name": name,
            "enabled": bool(src.get("enabled", True)),
            "pinned": bool(src.get("pinned")),
            "probation": bool(src.get("probation")),
            "disabled_reason": src.get("disabled_reason"),
            "disabled_at": src.get("disabled_at"),
            "added_at": src.get("added_at"),
            "recheck_pass": int(src.get("recheck_pass") or 0),
            "current": current,
            "recent": recent,
        })
    return summary
