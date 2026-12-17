import asyncio
import os
import sys
from pathlib import Path

from agents import (
    Agent,
    Runner,
    SQLiteSession,
    set_default_openai_api,
    set_default_openai_client,
    set_tracing_disabled,
)
from dotenv import load_dotenv
from openai.types.responses import ResponseTextDeltaEvent

from tools import fetch_page, get_weather, web_search


# 数据库固定在项目根目录，与启动位置无关
# src/main.py → parents[0]=src, parents[1]=项目根
DB_PATH = Path(__file__).resolve().parents[1] / "chat.db"

agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant.",
    tools=[get_weather, web_search, fetch_page],
)


async def main() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit(
            "未检测到 OPENAI_API_KEY，请在项目根目录的 .env 文件中填写：\n"
            "  OPENAI_API_KEY=sk-...\n"
            "走第三方中转时还需配置 OPENAI_BASE_URL（模型名可用 OPENAI_DEFAULT_MODEL 指定）。\n"
            "（可参考 .env.example）"
        )

    print("已加载工具：get_weather（天气）、web_search（联网搜索）、fetch_page（读取网页）")
    print("首次请输入：用户名> 内容；之后直接输入内容即可，换用户时再带前缀。\n")

    sessions = {}       # {用户名: session}，按需创建
    current_user = None # 当前用户：首次输入后自动记住，提示符随之变化

    while True:
        try:
            if current_user:
                user_input = input(f"{current_user}> ").strip()
            else:
                user_input = input("输入（格式：用户名> 内容）> ").strip()
        except EOFError:  # 管道输入结束时优雅退出
            break
        if not user_input:
            print("再见！")
            break

        # 带 "用户名>" 前缀 → 指定/切换用户；否则沿用当前用户
        if ">" in user_input:
            username, _, content = user_input.partition(">")
            username, content = username.strip(), content.strip()
            if not username or not content:
                print("格式错误，示例：alice> 北京天气怎么样")
                continue
            current_user = username
        else:
            if current_user is None:
                print("请先指定用户，格式：alice> 内容")
                continue
            content = user_input

        if current_user not in sessions:
            sessions[current_user] = SQLiteSession(f"user_{current_user}", str(DB_PATH))

        result = Runner.run_streamed(agent, content, session=sessions[current_user])  # run_streamed 是同步调用，不能 await
        async for event in result.stream_events():
          if event.type == "raw_response_event" and isinstance(
              event.data, ResponseTextDeltaEvent
          ):
            print(event.data.delta, end="", flush=True)
        print()  # 结束换行


def run() -> None:
    # Windows 控制台默认 GBK，强制 UTF-8 避免打印特殊字符报错
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    load_dotenv()

    # 防止 .env 中留空的变量覆盖 SDK 默认值（如模型名变成空字符串）
    for var in ("OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_DEFAULT_MODEL"):
        if os.environ.get(var) == "":
            del os.environ[var]

    base_url = os.environ.get("OPENAI_BASE_URL")
    if base_url:
        # 第三方中转/本地模型：普遍只支持 Chat Completions（不支持 Responses API），
        # 且不应向 OpenAI 平台上报 trace。若中转明确支持 Responses API，可删除下一行。
        set_default_openai_api("chat_completions")
        set_tracing_disabled(True)

        # 本地模型（localhost/127.0.0.1）必须绕过系统代理：
        # 代理工具会拦截 localhost 请求导致连接失败，trust_env=False 让客户端忽略代理。
        if "localhost" in base_url or "127.0.0.1" in base_url:
            import httpx2 as httpx
            from openai import AsyncOpenAI

            local_client = AsyncOpenAI(
                base_url=base_url,
                api_key=os.environ.get("OPENAI_API_KEY") or "local-vllm",
                http_client=httpx.AsyncClient(trust_env=False, timeout=120.0),
            )
            set_default_openai_client(local_client)

    asyncio.run(main())


if __name__ == "__main__":
    run()




