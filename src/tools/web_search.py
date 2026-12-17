from agents import function_tool
from ddgs import DDGS


@function_tool
def web_search(query: str) -> str:
    """搜索互联网获取最新信息。当问题涉及时事新闻、最新版本、实时数据，
    或你不确定的知识时使用本工具；日常闲聊和纯计算不要使用。

    Args:
        query: 搜索关键词，应具体明确，例如 "OpenAI Agents SDK 最新版本"
    """
    results = DDGS().text(query, max_results=5)
    if not results:
        return "没有找到相关结果。"

    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"{i}. {r.get('title', '')}\n   链接: {r.get('href', '')}\n   摘要: {r.get('body', '')[:200]}")
    return "\n".join(lines)
