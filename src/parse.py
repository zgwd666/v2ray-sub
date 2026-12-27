"""节点解析：把各种协议的分享链接解析成统一的节点对象。"""
import base64
import json
import re
from urllib.parse import parse_qs, unquote, urlsplit

SUPPORTED = ("vmess", "vless", "trojan", "ss")
_UUID_RE = re.compile(r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$")


def _b64decode(text):
    s = re.sub(r"\s+", "", text or "")
    if not s:
        raise ValueError("empty base64")
    s = s.replace("-", "+").replace("_", "/")
    s += "=" * ((-len(s)) % 4)
    return base64.b64decode(s)


def _int(value, default=None):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def _q(query, *names, **kw):
    default = kw.get("default", "")
    for name in names:
        if query.get(name) and query[name][0]:
            return query[name][0]
    return default


def _valid_host(host):
    return bool(host) and " " not in host and len(host) <= 253


def _valid_port(port):
    return port is not None and 1 <= port <= 65535


def _split_hostport(hp):
    hp = hp.strip().strip("/")
    if hp.startswith("["):
        host, _, rest = hp[1:].partition("]")
        if not rest.startswith(":"):
            return None, None
        return host, _int(rest[1:])
    host, _, port = hp.rpartition(":")
    if not host:
        return None, None
    return host, _int(port)


def _parse_vmess(rest, raw):
    # vmess://<base64(json)>，个别源会在末尾附加 #备注
    body = rest.split("#", 1)[0].strip()
    try:
        payload = json.loads(_b64decode(body).decode("utf-8", "replace"))
    except Exception:
        return None
    if not isinstance(payload, dict):
        return None
    host = str(payload.get("add") or "").strip()
    port = _int(payload.get("port"))
    credential = str(payload.get("id") or "").strip()
    if not _valid_host(host) or not _valid_port(port) or not credential:
        return None
    net = str(payload.get("net") or "tcp").strip().lower() or "tcp"
    tls = str(payload.get("tls") or "").strip().lower()
    host_header = str(payload.get("host") or "").strip()
    sni = str(payload.get("sni") or "").strip()
    return {
        "protocol": "vmess",
        "host": host,
        "port": port,
        "credential": credential,
        "transport": net,
        "tls": tls in ("tls", "reality", "true", "1"),
        "sni": sni or host_header,
        "host_header": host_header,
        "path": str(payload.get("path") or "").strip(),
        "name": str(payload.get("ps") or "").strip(),
        "raw": raw,
    }


def _parse_url(protocol, raw):
    try:
        parts = urlsplit(raw)
        port = parts.port
        host = parts.hostname or ""
        credential = unquote(parts.username or "")
    except ValueError:
        return None
    if not _valid_host(host) or not _valid_port(port):
        return None
    query = parse_qs(parts.query)
    name = unquote(parts.fragment or "").strip()

    if protocol == "vless":
        credential = credential.strip()
        if not credential:
            return None
        transport = _q(query, "type", default="tcp").strip().lower() or "tcp"
        security = _q(query, "security").strip().lower()
        host_header = _q(query, "host").strip()
        path = _q(query, "path", "serviceName").strip()
    else:  # trojan
        if not credential:
            return None
        transport = _q(query, "type", default="tcp").strip().lower() or "tcp"
        security = _q(query, "security", default="tls").strip().lower() or "tls"
        host_header = _q(query, "host").strip()
        path = _q(query, "path", "serviceName").strip()

    tls = security in ("tls", "reality", "xtls", "true", "1")
    sni = _q(query, "sni", "peer").strip()
    return {
        "protocol": protocol,
        "host": host,
        "port": port,
        "credential": credential,
        "transport": transport,
        "tls": tls,
        "sni": sni or host_header,
        "host_header": host_header,
        "path": path,
        "name": name,
        "raw": raw,
    }


def _parse_ss(rest, raw):
    body, _, frag = rest.partition("#")
    name = unquote(frag).strip()
    body = body.split("?", 1)[0].strip().rstrip("/")
    if not body:
        return None

    if "@" in body:
        # SIP002：ss://base64(method:password)@host:port  或  ss://method:password@host:port
        userinfo, _, hostport = body.rpartition("@")
        ui = unquote(userinfo)
        if ":" not in ui:
            try:
                ui = _b64decode(ui).decode("utf-8", "replace")
            except Exception:
                return None
        if ":" not in ui:
            return None
        method, _, password = ui.partition(":")
    else:
        # 旧格式：ss://base64(method:password@host:port)
        try:
            decoded = _b64decode(unquote(body)).decode("utf-8", "replace")
        except Exception:
            return None
        if "@" not in decoded:
            return None
        creds, _, hostport = decoded.rpartition("@")
        if ":" not in creds:
            return None
        method, _, password = creds.partition(":")

    host, port = _split_hostport(hostport)
    if not _valid_host(host) or not _valid_port(port) or not method.strip():
        return None
    return {
        "protocol": "ss",
        "host": host,
        "port": port,
        "credential": (method.strip() + ":" + password),
        "transport": "tcp",
        "tls": False,
        "sni": "",
        "host_header": "",
        "path": "",
        "name": name,
        "raw": raw,
    }


def parse_line(line):
    """把一条分享链接解析成统一节点；不支持的协议或格式错误返回 None。"""
    line = (line or "").strip()
    if "://" not in line:
        return None
    scheme, _, rest = line.partition("://")
    scheme = scheme.strip().lower()
    try:
        if scheme == "vmess":
            return _parse_vmess(rest, line)
        if scheme in ("vless", "trojan"):
            return _parse_url(scheme, line)
        if scheme == "ss":
            return _parse_ss(rest, line)
    except Exception:
        return None
    return None


def node_key(node):
    """去重键：同一协议 + 主机 + 端口 + 凭据 + 传输参数视为同一节点。"""
    parts = [
        node["protocol"], node["host"], str(node["port"]), node["credential"],
        node.get("transport", ""), "1" if node.get("tls") else "0",
        node.get("path", ""), node.get("sni", ""), node.get("host_header", ""),
    ]
    return "|".join(parts)
