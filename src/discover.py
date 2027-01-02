"""定期发现新订阅源：GitHub Search API 找候选仓库 → 尝试常见路径抓取 → 解析与 TCP 抽查 →
达标且 URL 不重复的候选以 probation=true 加入 config/sources.json（每周最多 max_per_week 个）。

只用 Python 标准库 + 仓库现有模块；在 source-discovery.yml 里用 GITHUB_TOKEN 提高 Search API 配额。
运行日志只打印到 Actions 控制台，不写调试日志文件。
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import check  # noqa: E402
import fetch  # noqa: E402
import parse  # noqa: E402
import source_mgmt  # noqa: E402

SEARCH_API = "https://api.github.com/search/repositories"
RAW_BASE = "https://raw.githubusercontent.com/"


def _iso(ts):
    return datetime.fromtimestamp(float(ts), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _norm_url(url):
    return (url or "").strip().lower().rstrip("/")


def pushed_since(now, days):
    return datetime.fromtimestamp(float(now) - float(days) * 86400.0, timezone.utc).strftime("%Y-%m-%d")


def search_query(keyword, min_stars, pushed):
    """构造 GitHub Search 查询：关键词 + stars 下限 + 最近推送日期（pushed:>=YYYY-MM-DD）。"""
    return "{} stars:>={} pushed:>={}".format(keyword, int(min_stars), pushed)


def search_url(query, per_page=30):
    return "{}?q={}&sort=updated&order=desc&per_page={}".format(
        SEARCH_API, urllib.parse.quote(query), int(per_page))


def _http_get_json(url, token="", timeout=20):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "v2ray-sub-source-discovery/1.0",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def _fetch_text(url, timeout=10):
    return fetch.fetch_source(url, timeout=timeout, retries=0)


def repo_of_source(src):
    """从源条目推导 owner/repo（raw.githubusercontent.com URL 的前两段，或 name 本身含 /）。"""
    name = (src.get("name") or "").strip()
    if "/" in name:
        return name.strip("/").lower()
    try:
        parts = urllib.parse.urlsplit(src.get("url") or "")
        if parts.netloc.lower() == "raw.githubusercontent.com":
            segs = [s for s in parts.path.split("/") if s]
            if len(segs) >= 2:
                return (segs[0] + "/" + segs[1]).lower()
    except Exception:
        pass
    return ""


def existing_repo_set(sources_doc):
    out = set()
    for src in (sources_doc or {}).get("sources", []):
        repo = repo_of_source(src)
        if repo:
            out.add(repo)
    return out


def existing_url_set(sources_doc):
    return {_norm_url(src.get("url")) for src in (sources_doc or {}).get("sources", []) if src.get("url")}


def is_duplicate_url(url, existing_urls):
    return _norm_url(url) in {_norm_url(u) for u in (existing_urls or [])}


def repo_candidates(api_items, existing_repos, existing_urls, cfg):
    """从 GitHub Search 的 items 里筛出候选仓库：跳过已有仓库、fork/归档/禁用、stars 不足。"""
    c = source_mgmt.merged_config({"discovery": cfg})["discovery"]
    min_stars = int(c.get("min_stars", 50))
    existing = {str(r).lower() for r in (existing_repos or [])}
    out = []
    for item in api_items or []:
        if not isinstance(item, dict):
            continue
        full_name = (item.get("full_name") or "").strip()
        if not full_name or "/" not in full_name:
            continue
        key = full_name.lower()
        if key in existing:
            continue
        if item.get("fork") or item.get("archived") or item.get("disabled"):
            continue
        try:
            stars = int(item.get("stargazers_count") or 0)
        except (TypeError, ValueError):
            stars = 0
        if stars < min_stars:
            continue
        out.append({
            "repo": full_name,
            "repo_key": key,
            "default_branch": item.get("default_branch") or "main",
            "stars": stars,
            "pushed_at": item.get("pushed_at"),
            "html_url": item.get("html_url"),
        })
    return out


def candidate_urls(repo, cfg):
    """按 default_branch 优先、再常见分支，与配置里的常见文件路径组合出 raw 抓取 URL。"""
    c = source_mgmt.merged_config({"discovery": cfg})["discovery"]
    branches = []
    for branch in [repo.get("default_branch")] + list(c.get("branches") or []):
        branch = (branch or "").strip().strip("/")
        if branch and branch not in branches:
            branches.append(branch)
    urls = []
    seen = set()
    max_urls = int(c.get("max_urls_per_repo", 10))
    for path in c.get("paths") or []:
        path = str(path).strip().lstrip("/")
        if not path:
            continue
        # 同一路径先把所有分支都排上，优先尝试常见根路径（sub / sub.txt 等）
        for branch in branches:
            url = "{}{}/{}/{}".format(RAW_BASE, repo.get("repo", ""), branch, path)
            if url in seen:
                continue
            seen.add(url)
            urls.append(url)
            if max_urls > 0 and len(urls) >= max_urls:
                return urls
    return urls


def evaluate_url(url, cfg):
    """抓取并评估单个候选 URL：解析数、去重后静态有效节点数、抽查 TCP 存活率。"""
    c = source_mgmt.merged_config({"discovery": cfg})["discovery"]
    info = {"url": url, "ok": False, "parsed": 0, "unique": 0, "sample": 0, "alive": 0, "alive_rate": 0.0}
    try:
        text = _fetch_text(url, timeout=float(c.get("fetch_timeout", 10)))
    except Exception as exc:
        info["error"] = "{}: {}".format(type(exc).__name__, str(exc)[:120])
        return info
    nodes = []
    for line in fetch.decode_payload(text):
        scheme = line.split("://", 1)[0].strip().lower() if "://" in line else ""
        if scheme not in parse.SUPPORTED:
            continue
        node = parse.parse_line(line)
        if node is not None:
            nodes.append(node)
    info["parsed"] = len(nodes)
    if info["parsed"] < int(c.get("min_parsed", 50)):
        info["error"] = "parsed {} < {}".format(info["parsed"], int(c.get("min_parsed", 50)))
        return info
    unique = []
    seen = set()
    for node in nodes:
        if not check.static_ok(node):
            continue
        key = parse.node_key(node)
        if key in seen:
            continue
        seen.add(key)
        unique.append(node)
    info["unique"] = len(unique)
    sample = unique[: max(0, int(c.get("sample_nodes", 120)))]
    info["sample"] = len(sample)
    if sample:
        alive = check.check_nodes(sample, timeout=float(c.get("tcp_timeout", 2.5)),
                                  concurrency=int(c.get("tcp_concurrency", 100)))
        info["alive"] = len(alive)
        info["alive_rate"] = float(len(alive)) / len(sample)
    if info["alive_rate"] < float(c.get("min_alive_rate", 0.2)):
        info["error"] = "alive_rate {:.1%} < {:.0%}".format(
            info["alive_rate"], float(c.get("min_alive_rate", 0.2)))
        return info
    info["ok"] = True
    return info


def pick_candidate(repo, existing_urls, cfg, log=None):
    """尝试候选仓库的常见路径，返回第一个达标且 URL 不重复的评估结果；没有则返回 None。"""
    log = log or (lambda msg: None)
    tried = 0
    for url in candidate_urls(repo, cfg):
        if is_duplicate_url(url, existing_urls):
            continue
        tried += 1
        info = evaluate_url(url, cfg)
        log("[discover] try {} parsed={} unique={} sample={} alive={} ({:.1%}){}".format(
            url, info["parsed"], info["unique"], info["sample"], info["alive"], info["alive_rate"],
            " -> OK" if info["ok"] else " -> skip ({})".format(info.get("error", "below threshold"))))
        if info["ok"]:
            info["url"] = url
            info["tried"] = tried
            return info
    log("[discover] no usable url for {} (tried={})".format(repo.get("repo"), tried))
    return None


def _added_ts(entry):
    if not isinstance(entry, dict):
        return None
    value = entry.get("ts")
    if value is None:
        value = source_mgmt.parse_iso(entry.get("added_at"))
    try:
        return float(value) if value is not None else None
    except (TypeError, ValueError):
        return None


def quota_remaining(added_history, now, cfg):
    """滚动 7 天窗口内还能新增几个源（每周最多 max_per_week 个）。"""
    c = source_mgmt.merged_config({"discovery": cfg})["discovery"]
    max_per_week = max(0, int(c.get("max_per_week", 2)))
    cutoff = float(now) - 7 * 86400.0
    used = 0
    for entry in added_history or []:
        ts = _added_ts(entry)
        if ts is not None and ts >= cutoff:
            used += 1
    return max(0, max_per_week - used)


def prune_added(added_history, now, keep_days=30):
    cutoff = float(now) - float(keep_days) * 86400.0
    kept = []
    for entry in added_history or []:
        ts = _added_ts(entry)
        if ts is None or ts >= cutoff:
            kept.append(entry)
    return kept


def run():
    settings = source_mgmt.merged_config(
        (json.load(open(os.path.join(ROOT, "config", "settings.json"), encoding="utf-8"))
         .get("source_management") or {}))
    disc = settings["discovery"]
    if not disc.get("enabled", True):
        print("[discover] disabled in settings, skip")
        return 0

    now = time.time()
    sources_path = os.path.join(ROOT, "config", "sources.json")
    with open(sources_path, "r", encoding="utf-8") as fh:
        sources_doc = json.load(fh)
    sources_doc.setdefault("sources", [])
    for src in sources_doc["sources"]:
        source_mgmt.normalize_source(src)
    state = sources_doc.setdefault("discovery", {})
    added = prune_added(state.get("added") or [], now, 30)
    state["added"] = added
    state["last_run_at"] = _iso(now)

    remaining = quota_remaining(added, now, disc)
    print("[discover] start: existing_sources={} quota_remaining={} min_stars={} pushed_days={}".format(
        len(sources_doc["sources"]), remaining, disc.get("min_stars"), disc.get("pushed_days")))
    if remaining <= 0:
        print("[discover] weekly quota already used, skip search")
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
        existing_repos = existing_repo_set(sources_doc)
        existing_urls = existing_url_set(sources_doc)
        pushed = pushed_since(now, disc.get("pushed_days", 30))
        repos = []
        seen = set()
        max_repos = max(1, int(disc.get("max_repos", 12)))
        for keyword in disc.get("keywords") or []:
            if len(repos) >= max_repos:
                break
            query = search_query(keyword, disc.get("min_stars", 50), pushed)
            url = search_url(query, disc.get("per_page", 30))
            try:
                data = _http_get_json(url, token)
            except Exception as exc:
                print("[discover] search FAIL keyword={!r}: {}: {}".format(
                    keyword, type(exc).__name__, str(exc)[:160]))
                continue
            found = repo_candidates(data.get("items") or [], existing_repos, existing_urls, disc)
            print("[discover] keyword={!r} items={} usable_repos={}".format(
                keyword, len(data.get("items") or []), len(found)))
            for repo in found:
                if repo["repo_key"] in seen:
                    continue
                seen.add(repo["repo_key"])
                repo["keyword"] = keyword
                repos.append(repo)
                if len(repos) >= max_repos:
                    break

        added_count = 0
        for repo in repos:
            if remaining <= 0:
                break
            info = pick_candidate(repo, existing_urls, disc, log=print)
            if not info:
                continue
            entry = {
                "name": repo["repo"],
                "url": info["url"],
                "enabled": True,
                "pinned": False,
                "probation": True,
                "disabled_reason": None,
                "disabled_at": None,
                "added_at": _iso(now),
                "recheck_pass": 0,
            }
            sources_doc["sources"].append(entry)
            existing_repos.add(repo["repo_key"])
            existing_urls.add(_norm_url(info["url"]))
            added.append({"name": repo["repo"], "url": info["url"], "ts": now, "added_at": _iso(now)})
            remaining -= 1
            added_count += 1
            print("[discover] ADD {} probation=true url={} parsed={} unique={} alive={}/{} ({:.1%}) stars={}".format(
                repo["repo"], info["url"], info["parsed"], info["unique"], info["alive"], info["sample"],
                info["alive_rate"], repo["stars"]))
        print("[discover] done: added={} total_sources={} quota_remaining={}".format(
            added_count, len(sources_doc["sources"]), remaining))

    source_mgmt.save_sources(sources_path, sources_doc)
    return 0


if __name__ == "__main__":
    sys.exit(run())
