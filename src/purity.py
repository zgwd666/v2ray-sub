"""亚洲地区与 AI 纯净度（实际可用）辅助函数。

纯净度 = 经节点出口实际访问 AI 服务的结果：OpenAI（ChatGPT）是硬门槛，必须返回 200；
Claude / Gemini / Google AI Studio / Grok / Copilot / Anthropic 作为加分项，通过越多越纯。
亚洲 = 先按出口地区代码（Cloudflare trace 的 loc）分档：
  0 档：日本、新加坡、韩国、台湾（AI 支持好、延迟低）
  1 档：其余亚洲地区（含香港、澳门及东南亚、南亚、中东等）
  2 档：非亚洲
节点名里的国旗/国家关键词只用于挑选测速候选（asia_hint），最终以实测出口地区为准。
"""
import re

PREFERRED_ASIA = frozenset(("JP", "SG", "KR", "TW"))
ASIA = frozenset((
    "JP", "SG", "KR", "TW", "HK", "MO", "MY", "TH", "VN", "PH", "ID", "IN", "PK", "BD",
    "LK", "NP", "MM", "KH", "LA", "BN", "MN", "KZ", "UZ", "KG", "TJ", "TM", "AZ", "GE",
    "AM", "TR", "IL", "AE", "SA", "QA", "KW", "BH", "OM", "JO", "LB", "IQ", "IR", "AF",
    "SY", "YE", "PS", "CN", "KP",
))

PREFERRED_KEYWORDS = (
    "日本", "东京", "東京", "大阪", "japan", "tokyo", "osaka", "新加坡", "狮城", "獅城", "singapore",
    "韩国", "韓國", "首尔", "首爾", "korea", "seoul", "台湾", "台灣", "台北", "taiwan", "taipei",
)
ASIA_KEYWORDS = (
    "香港", "hongkong", "hong kong", "澳门", "澳門", "macau", "马来西亚", "馬來西亞", "吉隆坡", "malaysia",
    "泰国", "泰國", "曼谷", "thailand", "bangkok", "越南", "vietnam", "菲律宾", "菲律賓", "philippines",
    "印尼", "印度尼西亚", "indonesia", "jakarta", "印度", "india", "mumbai", "迪拜", "dubai", "阿联酋",
    "土耳其", "turkey", "israel", "以色列", "哈萨克", "kazakhstan", "柬埔寨", "cambodia", "缅甸", "myanmar",
    "老挝", "laos", "蒙古", "mongolia", "巴基斯坦", "pakistan", "孟加拉", "bangladesh", "斯里兰卡",
    "sri lanka", "尼泊尔", "nepal", "沙特", "saudi", "卡塔尔", "qatar",
)

_FLAG_RE = re.compile("([\U0001F1E6-\U0001F1FF])([\U0001F1E6-\U0001F1FF])")


def _is_alpha2(code):
    return len(code) == 2 and code.isalpha()


def flag_codes(name):
    """从名称里解码国旗 emoji 对应的两字母地区代码。"""
    codes = []
    for m in _FLAG_RE.finditer(name or ""):
        code = "".join(chr(ord(ch) - 0x1F1E6 + 65) for ch in m.groups())
        if _is_alpha2(code):
            codes.append(code)
    return codes


def asia_hint(node):
    """按节点名里的国旗/国家关键词估计亚洲属性：2=优先亚洲，1=其他亚洲，0=未知/非亚洲。"""
    name = node.get("name") or ""
    best = 0
    for code in flag_codes(name):
        if code in PREFERRED_ASIA:
            return 2
        if code in ASIA:
            best = max(best, 1)
    low = name.lower()
    if any(k in low for k in PREFERRED_KEYWORDS):
        return 2
    if any(k in low for k in ASIA_KEYWORDS):
        best = max(best, 1)
    return best


def asia_tier(region):
    """出口地区分档：0=优先亚洲（日新韩台），1=其余亚洲，2=非亚洲/未知。"""
    code = (region or "").strip().upper()
    if code in PREFERRED_ASIA:
        return 0
    if code in ASIA:
        return 1
    return 2
