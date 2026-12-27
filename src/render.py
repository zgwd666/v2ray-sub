"""把聚合结果写成订阅文件、统计 JSON 和 README。"""
import base64
import json
import os
from urllib.parse import quote

import parse

PROTOCOL_ORDER = ("vmess", "vless", "trojan", "ss")


def _b64(text):
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def _clean(text, limit=40):
    s = " ".join(str(text or "").split())
    s = s.replace("|", "/").replace("`", "'")
    if len(s) > limit:
        s = s[: limit - 1] + "…"
    return s or "-"


def format_speed(speed_bps):
    """把字节/秒格式化成客户端名称里的速度文字：161.2MB/s 或 850KB/s。"""
    if speed_bps is None:
        return None
    kbps = speed_bps / 1024.0
    if kbps >= 1024:
        return "{:.1f}MB/s".format(kbps / 1024.0)
    return "{:.0f}KB/s".format(kbps)


def decorate_raw(node, latency_ms=None, speed_bps=None):
    """把“延迟 + 下载速度”写进节点的显示名，客户端列表里一眼能看到。

    名称格式：<原名> | 54ms 161.2MB/s；只过了 TCP 初筛、没实测的标 <原名> | 54ms 未测速。
    vmess 改 JSON 里的 ps 字段后重新 base64；vless/trojan/ss 改写 # 后面的备注。
    """
    orig = " ".join(str(node.get("name") or "").replace("#", " ").split())
    parts = []
    if latency_ms is not None:
        parts.append("{:.0f}ms".format(latency_ms))
    parts.append(format_speed(speed_bps) or "未测速")
    tag = " ".join(parts)
    name = orig + " | " + tag if orig else tag
    raw = node.get("raw") or ""
    proto = node.get("protocol")
    try:
        if proto == "vmess":
            rest = raw.partition("://")[2]
            body = rest.split("#", 1)[0].strip()
            payload = json.loads(parse._b64decode(body).decode("utf-8", "replace"))
            if isinstance(payload, dict):
                payload["ps"] = name
                text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
                return "vmess://" + base64.b64encode(text.encode("utf-8")).decode("ascii")
        elif proto in ("vless", "trojan", "ss"):
            return raw.split("#", 1)[0] + "#" + quote(name, safe="")
    except Exception:
        pass
    return raw


def write_dist(dist_dir, items):
    """items: [{"node", "latency_ms", "speed_bps", ...}]，调用前已排序并截断。"""
    os.makedirs(dist_dir, exist_ok=True)

    def line(item):
        return decorate_raw(item["node"], item.get("latency_ms"), item.get("speed_bps"))

    all_lines = [line(item) for item in items]
    with open(os.path.join(dist_dir, "all.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(_b64("\n".join(all_lines)))
    for proto in PROTOCOL_ORDER:
        lines = [line(item) for item in items if item["node"]["protocol"] == proto]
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
    out.append("自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实测速"
               "（延迟 + 下载速度）→ 综合排序截断。每 6 小时由 GitHub Actions 自动更新，无需人工干预。")
    out.append("")
    out.append("> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，"
               "请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。")
    out.append("")
    out.append("## 订阅地址")
    out.append("")
    out.append("把下面的链接直接填进客户端（内容为 base64 编码的订阅，按延迟与下载速度综合排序，越靠前越好）：")
    out.append("")
    out.append("每个节点名称末尾都带实测标签，例如 \"原名 | 54ms 161.2MB/s\"（延迟为 sing-box 真实延迟，速度为 10MB 文件实测下载速度）；只过了 TCP 初筛、未实测的节点标 \"未测速\"。")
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
    speed_ok = stats.get("speed_ok", 0)
    speed_tested = stats.get("speed_tested", 0)
    if speed_tested:
        out.append("- 真实测速：选取 {} 个节点经 sing-box 实测（真实延迟 + 下载速度均通过），通过 {} 个".format(speed_tested, speed_ok))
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
        out.append("## 延迟低、速度快的 {} 个节点".format(len(top)))
        out.append("")
        out.append("| # | 名称 | 协议 | 地址 | 延迟 | 下载速度 |")
        out.append("| --- | --- | --- | --- | --- | --- |")
        for i, item in enumerate(top, 1):
            latency = item.get("latency_ms")
            lat = "{} ms".format(latency) if latency is not None else "-"
            kbps = item.get("speed_kbps")
            if kbps is None:
                spd = "-"
            elif kbps >= 1024:
                spd = "{:.1f} MB/s".format(kbps / 1024.0)
            else:
                spd = "{:.0f} KB/s".format(kbps)
            out.append("| {} | {} | {} | {}:{} | {} | {} |".format(
                i, _clean(item.get("name")), item.get("protocol", ""),
                item.get("host", ""), item.get("port", ""), lat, spd))
        out.append("")
    out.append("## 配置")
    out.append("")
    out.append("- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。")
    out.append("- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实测速（开关、并发、超时、测速地址）、最低存活阈值。")
    out.append("- 真实测速依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。")
    out.append("- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。")
    out.append("")
    return "\n".join(out)
