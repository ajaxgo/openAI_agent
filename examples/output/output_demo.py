"""最轻量级结构化输出示例：Agent 返回强类型 Pydantic 对象，而不是自由文本。

运行：uv run python examples/output/output_demo.py
"""
import asyncio
import os
import sys

from agents import (
    Agent,
    Runner,
    set_default_openai_api,
    set_default_openai_client,
    set_tracing_disabled,
)
from dotenv import load_dotenv
from pydantic import BaseModel

from tools.session_store import get_session


# 输出契约：Pydantic 模型会被 SDK 转成 JSON Schema 约束模型输出
class CalendarEvent(BaseModel):
    name: str
    date: str
    participants: list[str]


agent = Agent(
    name="EventExtractor",
    instructions="从文本中提取日程事件信息。",
    output_type=CalendarEvent,  # ← 唯一的新配置：输出契约生效
)


async def main() -> None:
    session = get_session("output_demo")   # 历史统一落到项目根目录的 chat.db
    result = await Runner.run(agent, "明天下午3点和王经理、李总监开产品评审会。", session=session)
    event = result.final_output  # ← 直接是 CalendarEvent 实例，不是字符串
    print(f"类型: {type(event).__name__}")
    print(f"事件: {event.name}")
    print(f"时间: {event.date}")
    print(f"参与人: {event.participants}")


def run() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    load_dotenv()

    base_url = os.environ.get("OPENAI_BASE_URL")
    if base_url:
        set_default_openai_api("chat_completions")
        set_tracing_disabled(True)
        # 本地模型绕过系统代理（与 main.py 相同的原因）
        if "localhost" in base_url or "127.0.0.1" in base_url:
            import httpx2 as httpx
            from openai import AsyncOpenAI

            set_default_openai_client(
                AsyncOpenAI(
                    base_url=base_url,
                    api_key=os.environ.get("OPENAI_API_KEY") or "local-vllm",
                    http_client=httpx.AsyncClient(trust_env=False, timeout=120.0),
                )
            )

    asyncio.run(main())


if __name__ == "__main__":
    run()


