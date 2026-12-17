"""全局会话存储：统一 chat.db 路径与 Session 创建。

路径锚定到项目根目录，无论从哪个目录运行程序，
所有模块都读写同一个 chat.db，避免历史分散到多个数据库文件。

用法：
    from tools.session_store import get_session
    session = get_session("user_alice")
"""
from pathlib import Path

from agents import SQLiteSession

# 本文件位于 src/tools/，上两级即项目根目录
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "chat.db"


def get_session(session_id: str) -> SQLiteSession:
    """按 session_id 获取（或创建）一个会话。

    所有需要持久化历史的模块都应通过本函数创建 Session，
    保证数据库路径全局唯一，不会因运行目录不同而产生多个 chat.db。
    """
    return SQLiteSession(session_id, str(DB_PATH))
