import re

import httpx
from agents import function_tool

MAX_CHARS = 3000  # 控制上下文消耗，超出部分截断


@function_tool
def fetch_page(url: str) -> str:
    """抓取指定网页并返回正文文本（已去除HTML标签）。
    当需要阅读 web_search 结果中某个链接的详细内容，或用户给出明确网址时使用。
    不要用于本地或内网地址。

    Args:
        url: 要抓取的完整网页地址，必须以 http:// 或 https:// 开头
    """
    # 安全边界：仅允许公网 http(s) 链接，拒绝本地/内网地址（防 SSRF）
    if not re.match(r"^https?://", url):
        return "仅支持 http/https 链接。"
    host = re.match(r"^https?://([^/]+)", url).group(1).lower()
    if (
        host in ("localhost", "127.0.0.1", "0.0.0.0")
        or host.startswith("192.168.")
        or host.startswith("10.")
        or re.match(r"^172\.(1[6-9]|2\d|3[01])\.", host)
        or host.endswith(".local")
    ):
        return "拒绝访问本地或内网地址。"

    try:
        resp = httpx.get(
            url,
            timeout=20,
            follow_redirects=True,
            headers={"User-Agent": "Mozilla/5.0 (compatible; learning-agent/0.1)"},
        )
        resp.raise_for_status()
    except httpx.HTTPError as e:
        return f"抓取失败：{e}"

    html = resp.text
    # 提取正文：去掉 script/style/noscript，再去掉所有标签，压缩空白
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    text = re.sub(r"(?s)<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        return "页面没有可提取的文本内容（可能是纯 JS 渲染页面）。"
    if len(text) > MAX_CHARS:
        return text[:MAX_CHARS] + f"\n\n[内容已截断，原文共 {len(text)} 字符]"
    return text
