"""抓取订阅源并解码成链接行列表。"""
import base64
import re
import time
import urllib.request

MAX_BYTES = 2 * 1024 * 1024  # 单个源最多读取 2MB，防止异常大文件拖慢任务


def _try_b64(text):
    s = re.sub(r"\s+", "", text or "")
    if not s:
        return None
    s = s.replace("-", "+").replace("_", "/")
    s += "=" * ((-len(s)) % 4)
    try:
        return base64.b64decode(s).decode("utf-8", "replace")
    except Exception:
        return None


def decode_payload(text):
    """把订阅源返回的文本解码成链接行列表。

    兼容：纯文本链接 / 标准 base64 / URL-safe base64 / 无 padding 的 base64。
    """
    if not text:
        return []
    text = text.strip().lstrip("\ufeff")
    if "://" not in text:
        decoded = _try_b64(text)
        if decoded and "://" in decoded:
            text = decoded
    lines = []
    for ln in text.splitlines():
        ln = ln.strip()
        if "://" in ln:
            lines.append(ln)
    return lines


def fetch_source(url, timeout=10, retries=1):
    """拉取单个源，失败重试 retries 次后抛出异常。"""
    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "v2ray-sub-aggregator/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read(MAX_BYTES)
            return raw.decode("utf-8", "replace")
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(1 + attempt)
    raise last_err
