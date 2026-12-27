"""把聚合结果写成订阅文件、统计 JSON 和 README。"""
import base64
import json
import os

PROTOCOL_ORDER = ("vmess", "vless", "trojan", "ss")


def _b64(text):
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def _clean(text, limit=40):
    s = " ".join(str(text or "").split())
    s = s.replace("|", "/").replace("`", "'")
    if len(s) > limit:
        s = s[: limit - 1] + "…"
    return s or "-"


def write_dist(dist_dir, items):
    """items: [(node, latency_ms)]，调用前已排序并截断。"""
    os.makedirs(dist_dir, exist_ok=True)
    all_lines = [node["raw"] for node, _ in items]
    with open(os.path.join(dist_dir, "all.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(_b64("\n".join(all_lines)))
    for proto in PROTOCOL_ORDER:
        lines = [node["raw"] for node, _ in items if node["protocol"] == proto]
        path = os.path.join(dist_dir, proto + ".txt")
        if lines:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(_b64("\n".join(lines)))
        elif os.path.exists(path):
            os.remove(path)


def write_stats(dist_dir, stats):
    path = os.path.join(dist_dir, "stats.json")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def render_readme(stats, settings):
    repo = settings.get("repo", "")
    branch = settings.get("branch", "main")
    base = "https://raw.githubusercontent.com/{}/{}/dist/".format(repo, branch)
    by = stats.get("by_protocol", {})
    alive = stats.get("alive", 0)
    unique = stats.get("unique", 0)
    rate = (100.0 * alive / unique) if unique else 0.0
    max_out = settings.get("max_output", 500)

    out = []
    out.append("# v2ray-sub")
    out.append("")
    out.append("自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 测活 → 排序截断。"
               "每 6 小时由 GitHub Actions 自动更新，无需人工干预。")
    out.append("")
    out.append("> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，"
               "请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。")
    out.append("")
    out.append("## 订阅地址")
    out.append("")
    out.append("把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟从低到高排序）：")
    out.append("")
    out.append("| 文件 | 内容 | 链接 |")
    out.append("| --- | --- | --- |")
    out.append("| all.txt | 全部存活节点 | [{}all.txt]({}) |".format(base, base + "all.txt"))
    labels = {"vmess": "仅 vmess", "vless": "仅 vless", "trojan": "仅 trojan", "ss": "仅 ss"}
    for proto in PROTOCOL_ORDER:
        if by.get(proto, 0) > 0:
            out.append("| {0}.txt | {1} | [{0}.txt]({2}{0}.txt) |".format(proto, labels[proto], base))
    out.append("")
    out.append("## 当前状态")
    out.append("")
    out.append("- 最后更新：{}".format(stats.get("updated_at", "-")))
    out.append("- 输出节点：{} 条（上限 {}）".format(stats.get("output", 0), max_out))
    out.append("- 存活率：{} / {}（{:.1f}%）".format(alive, unique, rate))
    out.append("- 订阅源：{} 个，成功 {} 个".format(
        stats.get("sources_total", 0), stats.get("sources_ok", 0)))
    out.append("")
    out.append("| 协议 | 节点数 |")
    out.append("| --- | --- |")
    for proto in PROTOCOL_ORDER:
        out.append("| {} | {} |".format(proto, by.get(proto, 0)))
    out.append("")
    top = stats.get("top", [])
    if top:
        out.append("## 延迟最低的 {} 个节点".format(len(top)))
        out.append("")
        out.append("| # | 名称 | 协议 | 地址 | 延迟 |")
        out.append("| --- | --- | --- | --- | --- |")
        for i, item in enumerate(top, 1):
            latency = item.get("latency_ms")
            lat = "{} ms".format(latency) if latency is not None else "-"
            out.append("| {} | {} | {} | {}:{} | {} |".format(
                i, _clean(item.get("name")), item.get("protocol", ""),
                item.get("host", ""), item.get("port", ""), lat))
        out.append("")
    out.append("## 配置")
    out.append("")
    out.append("- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。")
    out.append("- 参数：`config/settings.json`，可调节点上限、测活开关与超时、最低存活阈值。")
    out.append("- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。")
    out.append("")
    return "\n".join(out)
