import asyncio
import os
import sys

from agents import Agent, Runner, set_default_openai_api, set_tracing_disabled
from dotenv import load_dotenv

agent = Agent(
    name="Assistant",
    instructions="You are a helpful assistant.",
)


async def main() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        sys.exit(
            "未检测到 OPENAI_API_KEY，请在项目根目录的 .env 文件中填写：\n"
            "  OPENAI_API_KEY=sk-...\n"
            "走第三方中转时还需配置 OPENAI_BASE_URL（模型名可用 OPENAI_DEFAULT_MODEL 指定）。\n"
            "（可参考 .env.example）"
        )

    result = await Runner.run(agent, "Write a haiku about recursion in programming.")
    print(result.final_output)


def run() -> None:
    load_dotenv()

    # 防止 .env 中留空的变量覆盖 SDK 默认值（如模型名变成空字符串）
    for var in ("OPENAI_API_KEY", "OPENAI_BASE_URL", "OPENAI_DEFAULT_MODEL"):
        if os.environ.get(var) == "":
            del os.environ[var]

    if os.environ.get("OPENAI_BASE_URL"):
        # 第三方中转：普遍只支持 Chat Completions（不支持 Responses API），
        # 且不应向 OpenAI 平台上报 trace。若中转明确支持 Responses API，可删除下一行。
        set_default_openai_api("chat_completions")
        set_tracing_disabled(True)

    asyncio.run(main())


if __name__ == "__main__":
    run()
