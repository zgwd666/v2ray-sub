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


# ISO 3166-1 alpha-2 → 中文地区名（地区代码来自 Cloudflare trace 的 loc 字段）
REGION_NAMES = {
    "US": "美国", "CA": "加拿大", "MX": "墨西哥", "BR": "巴西", "AR": "阿根廷", "CL": "智利",
    "CO": "哥伦比亚", "PE": "秘鲁", "VE": "委内瑞拉", "EC": "厄瓜多尔", "UY": "乌拉圭",
    "PY": "巴拉圭", "BO": "玻利维亚", "CR": "哥斯达黎加", "PA": "巴拿马", "GT": "危地马拉",
    "DO": "多米尼加", "PR": "波多黎各", "CU": "古巴", "JM": "牙买加", "TT": "特立尼达和多巴哥",
    "BS": "巴哈马", "BB": "巴巴多斯", "HN": "洪都拉斯", "SV": "萨尔瓦多", "NI": "尼加拉瓜",
    "HT": "海地", "GY": "圭亚那", "SR": "苏里南", "BZ": "伯利兹", "AW": "阿鲁巴",
    "CW": "库拉索", "VG": "英属维尔京群岛", "KY": "开曼群岛", "BM": "百慕大", "GL": "格陵兰",
    "GB": "英国", "DE": "德国", "FR": "法国", "NL": "荷兰", "IT": "意大利", "ES": "西班牙",
    "PT": "葡萄牙", "BE": "比利时", "CH": "瑞士", "AT": "奥地利", "SE": "瑞典", "NO": "挪威",
    "DK": "丹麦", "FI": "芬兰", "IE": "爱尔兰", "PL": "波兰", "CZ": "捷克", "SK": "斯洛伐克",
    "HU": "匈牙利", "RO": "罗马尼亚", "BG": "保加利亚", "GR": "希腊", "HR": "克罗地亚",
    "SI": "斯洛文尼亚", "RS": "塞尔维亚", "BA": "波黑", "ME": "黑山", "MK": "北马其顿",
    "AL": "阿尔巴尼亚", "XK": "科索沃", "UA": "乌克兰", "BY": "白俄罗斯", "MD": "摩尔多瓦",
    "LT": "立陶宛", "LV": "拉脱维亚", "EE": "爱沙尼亚", "IS": "冰岛", "LU": "卢森堡",
    "MT": "马耳他", "CY": "塞浦路斯", "MC": "摩纳哥", "AD": "安道尔", "SM": "圣马力诺",
    "LI": "列支敦士登", "GI": "直布罗陀", "FO": "法罗群岛", "AX": "奥兰群岛", "JE": "泽西",
    "GG": "根西", "IM": "马恩岛",
    "RU": "俄罗斯", "TR": "土耳其", "CN": "中国", "HK": "中国香港", "MO": "中国澳门",
    "TW": "中国台湾", "JP": "日本", "KR": "韩国", "KP": "朝鲜", "SG": "新加坡",
    "MY": "马来西亚", "TH": "泰国", "VN": "越南", "PH": "菲律宾", "ID": "印度尼西亚",
    "IN": "印度", "PK": "巴基斯坦", "BD": "孟加拉国", "LK": "斯里兰卡", "NP": "尼泊尔",
    "MM": "缅甸", "KH": "柬埔寨", "LA": "老挝", "BN": "文莱", "MN": "蒙古",
    "KZ": "哈萨克斯坦", "UZ": "乌兹别克斯坦", "KG": "吉尔吉斯斯坦", "TJ": "塔吉克斯坦",
    "TM": "土库曼斯坦", "AZ": "阿塞拜疆", "AM": "亚美尼亚", "GE": "格鲁吉亚", "IR": "伊朗",
    "IQ": "伊拉克", "IL": "以色列", "JO": "约旦", "LB": "黎巴嫩", "SY": "叙利亚",
    "SA": "沙特阿拉伯", "AE": "阿联酋", "QA": "卡塔尔", "KW": "科威特", "BH": "巴林",
    "OM": "阿曼", "YE": "也门", "AF": "阿富汗", "PS": "巴勒斯坦",
    "AU": "澳大利亚", "NZ": "新西兰", "FJ": "斐济", "PG": "巴布亚新几内亚", "GU": "关岛",
    "SB": "所罗门群岛", "VU": "瓦努阿图", "WS": "萨摩亚", "TO": "汤加", "NC": "新喀里多尼亚",
    "PF": "法属波利尼西亚",
    "ZA": "南非", "EG": "埃及", "MA": "摩洛哥", "DZ": "阿尔及利亚", "TN": "突尼斯",
    "LY": "利比亚", "NG": "尼日利亚", "KE": "肯尼亚", "ET": "埃塞俄比亚", "GH": "加纳",
    "TZ": "坦桑尼亚", "UG": "乌干达", "AO": "安哥拉", "MZ": "莫桑比克", "ZW": "津巴布韦",
    "ZM": "赞比亚", "CM": "喀麦隆", "CI": "科特迪瓦", "SN": "塞内加尔", "ML": "马里",
    "BF": "布基纳法索", "NE": "尼日尔", "TD": "乍得", "SD": "苏丹", "SS": "南苏丹",
    "SO": "索马里", "RW": "卢旺达", "BI": "布隆迪", "MU": "毛里求斯", "MG": "马达加斯加",
    "BW": "博茨瓦纳", "NA": "纳米比亚", "SZ": "斯威士兰", "LS": "莱索托", "MW": "马拉维",
    "GA": "加蓬", "CG": "刚果（布）", "CD": "刚果（金）", "CF": "中非", "DJ": "吉布提",
    "ER": "厄立特里亚", "GM": "冈比亚", "GN": "几内亚", "GW": "几内亚比绍", "LR": "利比里亚",
    "SL": "塞拉利昂", "TG": "多哥", "BJ": "贝宁", "MR": "毛里塔尼亚", "CV": "佛得角",
    "ST": "圣多美和普林西比", "SC": "塞舌尔", "KM": "科摩罗",
}


def region_flag(code):
    """由两字母地区代码生成国旗 emoji。"""
    c = (code or "").strip().upper()
    if len(c) != 2 or not c.isalpha():
        return ""
    return "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in c)


def region_label(code):
    """把地区代码转成 “🇺🇸 美国”；代码不在表里时退化为 “🇽🇽 XX”，空值返回 “未知地区”。"""
    c = (code or "").strip().upper()
    if not c:
        return "未知地区"
    label = REGION_NAMES.get(c, c)
    flag = region_flag(c)
    return flag + " " + label if flag else label


def format_speed(speed_bps):
    """把字节/秒格式化成客户端名称里的速度文字，统一用 MB/s 并保留两位小数。"""
    if speed_bps is None:
        return None
    return "{:.2f}MB/s".format(speed_bps / (1024.0 * 1024.0))


def decorate_raw(node, latency_ms=None, speed_bps=None, region=None, ai_pass=None, ai_total=None):
    """把节点显示名重构成简洁标签：🇯🇵 日本 85ms AI 5/7。

    只保留三项实测信息，不再拼接冗长的原始名称（原始名称里常带广告/旧速度残留）：
      地区：节点出口 IP 经 Cloudflare trace 查到的国家/地区，查不到时写“未知地区”；
      延迟：sing-box 经该节点访问 gstatic generate_204 的实测耗时（毫秒）；
      AI x/y：7 项 AI 服务检测（OpenAI 必检 + Claude / Gemini / AI Studio / Grok / Copilot / Anthropic
              加分项）里通过的项数。
    完全没有可写信息时才退回原始名称。vmess 改 JSON 里的 ps 字段后重新 base64；
    vless/trojan/ss 改写 # 后面的备注。
    """
    parts = []
    if region:
        parts.append(region_label(region))
    elif latency_ms is not None or ai_total is not None:
        parts.append("未知地区")
    if latency_ms is not None:
        parts.append("{:.0f}ms".format(latency_ms))
    if ai_total:
        parts.append("AI {}/{}".format(int(ai_pass or 0), int(ai_total)))
    elif speed_bps is not None:
        parts.append(format_speed(speed_bps) or "")
    orig = " ".join(str(node.get("name") or "").replace("#", " ").split())
    name = " ".join(x for x in parts if x) or orig or "node"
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
        return decorate_raw(item["node"], item.get("latency_ms"), item.get("speed_bps"), item.get("region"),
                            item.get("ai_pass"), item.get("ai_total"))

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
    out.append("自动聚合公开 V2ray 订阅源：抓取 → 解码 → 解析 → 去重 → TCP 初筛 → sing-box 真实检测"
               "（延迟 + 出口地区 + ChatGPT 等 AI 可用性）→ 国内三网 tcping 可达、国内可用、AI 纯净度、延迟、亚洲排序截断。"
               "每 6 小时由 GitHub Actions 自动更新，无需人工干预。")
    out.append("")
    out.append("> 本项目只聚合公开分享的节点链接，不托管、不运营任何节点。公开免费节点安全性未知，"
               "请勿用于登录账号、支付等敏感操作；使用前请自行评估风险，并遵守所在地区的法律法规。")
    out.append("")
    out.append("## 订阅地址")
    out.append("")
    out.append("把下面的链接直接填进客户端（内容为 base64 编码的订阅，优中选优：按“国内三网 tcping 可达第一、"
               "国内可用第二、AI 纯净度第三、实测延迟第四、亚洲出口第五”排序，越靠前越好）：")
    out.append("")
    out.append("节点名称直接使用简洁标签，例如 \"🇯🇵 日本 85ms AI 5/7\"（不再保留冗长的原始名称）：地区取节点出口 IP 经 Cloudflare trace 查到的国家/地区；"
               "延迟为 sing-box 经该节点访问 gstatic generate_204 的实测耗时；AI x/7 为该节点实际访问 7 项 AI 服务检测地址的通过数"
               "（OpenAI/ChatGPT 为必检项，不通的节点不收录；Claude、Gemini、Google AI Studio、Grok、Copilot、Anthropic 为加分项，通过越多越纯）。"
               "本订阅不再检测下载速度。")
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
    pure_ok = stats.get("pure_ok", stats.get("speed_ok", 0))
    speed_tested = stats.get("speed_tested", 0)
    ai_total = stats.get("ai_total", 0)
    if speed_tested:
        out.append("- 真实检测：选取 {} 个节点经 sing-box 实测，延迟 204 通过且必检 AI（OpenAI/ChatGPT）通过的纯净节点 {} 个".format(
            speed_tested, pure_ok))
    if ai_total:
        hist = stats.get("ai_histogram") or {}
        out.append("- AI 纯净度分布（输出节点，通过 x/{} 项）：{}".format(
            ai_total, "，".join("{} 项 {} 条".format(k, hist.get(str(k), 0)) for k in range(ai_total, -1, -1) if hist.get(str(k), 0))))
    if stats.get("asia_output") is not None:
        out.append("- 出口地区：亚洲节点 {} 条（其中日/新/韩/台 {} 条），非亚洲 {} 条".format(
            stats.get("asia_output", 0), stats.get("preferred_asia_output", 0),
            stats.get("output", 0) - stats.get("asia_output", 0)))
    if stats.get("by_source_tier"):
        st = stats.get("by_source_tier") or {}
        out.append("- 国内可用性构成：高置信来源（t.me/、@ripaojiedian）{} 条，其余来源 {} 条，@Raydikalx {} 条；域名入口 {} 条，纯 IP 入口 {} 条".format(
            st.get("0", 0), st.get("1", 0), st.get("2", 0) + st.get("3", 0),
            stats.get("domain_entry", 0), stats.get("output", 0) - stats.get("domain_entry", 0)))
    dom = stats.get("domestic")
    if isinstance(dom, dict):
        bt = dom.get("by_tier") or {}
        dom_line = "- 国内可达：探测 {} 条，三网/两网/单网/不通 = {}/{}/{}/{}".format(
            dom.get("probed", 0), bt.get("3", 0), bt.get("2", 0), bt.get("1", 0), bt.get("0", 0))
        if dom.get("candidates", 0) > 0 and dom.get("with_result", 0) == 0:
            dom_line += "（本轮未取得 api.hk0.cc 数据：{} 条候选均未探测成功，全部按未探测处理，排序退回原规则）".format(
                dom.get("candidates", 0))
        dom_line += "；口径为 api.hk0.cc 的国内电信/联通/移动节点对节点入口 host:port 的 TCP 握手可达性与延迟，不等于完整代理可用"
        out.append(dom_line)
    out.append("- 订阅源：{} 个，成功 {} 个".format(
        stats.get("sources_total", 0), stats.get("sources_ok", 0)))
    out.append("- 排序优先级（只从云端实测通过的节点里选，数量上限 {max_out} 条）："
               "⓪ 国内三网 tcping 可达优先（api.hk0.cc，数据为入口 host:port 握手可达，不等于完整代理可用）："
               "三网全通 > 两网 > 单网 > 未探测（含接口不可用）> 探测了但三网全不通，只调整先后不剔除；"
               "① 非 Cloudflare 入口在前（CF 入口国内真代理成功率约 0.9%）；"
               "② 国内可用性综合分降序：域名入口 +30、非 CF +30、grpc +25 / ws +15 / xhttp、raw +10、TLS +5、8443 +25 / 443 +15、vless/trojan +5、ss -25，"
               "t.me/ 与 @ripaojiedian 高置信来源再加 40（依据多轮国内真代理复核：域名入口命中 26.3% 对纯 IP 4.1%，t.me/ 来源 33/66 对其余来源 3/55）；"
               "③ AI 纯净度：7 项 AI 服务检测通过数越多越靠前（OpenAI/ChatGPT 必检，不通过不收录）；"
               "④ 实测延迟越低越靠前；"
               "⑤ 亚洲分档：日本/新加坡/韩国/台湾 > 其余亚洲 > 非亚洲（出口地区取 Cloudflare trace 的 loc，前三项都相同时才生效）；"
               "⑥ 同分细化：端口档（443/8443/8080/2053 > 其余标准端口 > 末档）→ vless/trojan 先于 vmess、非裸 tcp 先于裸 tcp。"
               "不检测下载速度；末档端口（1270、52014、>=10000）整条不收录、@HardVpn_robot 剔除、TCP 可达节点不用于补齐；"
               "Cloudflare 入口最多 {max_cf} 条（本次 {cf} 条）。".format(
                   max_out=max_out, max_cf=settings.get("max_cf", 150), cf=stats.get("cf_entry", 0)))
    out.append("")
    out.append("| 协议 | 节点数 |")
    out.append("| --- | --- |")
    for proto in PROTOCOL_ORDER:
        out.append("| {} | {} |".format(proto, by.get(proto, 0)))
    out.append("")
    top = stats.get("top", [])
    if top:
        out.append("## 推荐前 {} 个节点（国内三网可达 → 国内可用 → AI 纯净度 → 延迟 → 亚洲）".format(len(top)))
        out.append("")
        out.append("| # | 名称 | 地区 | 协议 | 地址 | 延迟 | AI 纯净度 | 国内三网 |")
        out.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        cn_labels = {3: "三网", 2: "两网", 1: "单网", 0: "不通"}
        for i, item in enumerate(top, 1):
            latency = item.get("latency_ms")
            lat = "{} ms".format(latency) if latency is not None else "-"
            total_ai = item.get("ai_total") or ai_total
            purity_txt = "{}/{}".format(item.get("ai_pass", 0), total_ai) if total_ai else "-"
            out.append("| {} | {} | {} | {} | {}:{} | {} | {} | {} |".format(
                i, _clean(item.get("name")), region_label(item.get("region")), item.get("protocol", ""),
                item.get("host", ""), item.get("port", ""), lat, purity_txt,
                cn_labels.get(item.get("cn_tier"), "-")))
        out.append("")
    out.append("## 后续可选项（TODO，尚未实现）")
    out.append("")
    out.append("- 国内多线 HTTP 延迟 / 下载速率：当前只做 TCP 握手可达性，不含完整代理握手与出口验证。")
    out.append("- 国内探针真实代理回归：用 sing-box 在国内机器上端到端复核，持续校准国内可用性权重。")
    out.append("- 国内探测备用 provider：当前使用 api.hk0.cc（免费无鉴权，QPS 10）；若其限流或改协议会自动 fail-open 退回原排序，后续可加备用数据源。")
    out.append("- 节点名中加入国内三网标记与更多 AI 服务（如 Perplexity、Meta AI）检测。")
    out.append("")
    out.append("## 配置")
    out.append("")
    out.append("- 订阅源：`config/sources.json`，增删条目即可，`enabled` 设为 false 可临时停用。")
    out.append("- 参数：`config/settings.json`，可调节点上限、TCP 初筛、真实检测（开关、并发、超时、延迟地址、出口地区地址、`ai_checks` 里的 AI 检测地址与必检/加分项）、最低存活与纯净节点阈值。")
    out.append("- 真实检测依赖 `sing-box` 与 `curl`，GitHub Actions 工作流会自动安装；本地运行需自行准备。")
    out.append("- 手动触发：仓库 Actions 页面里选择 Update subscription → Run workflow。")
    out.append("")
    return "\n".join(out)
