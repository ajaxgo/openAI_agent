"""项目入口：把 src 目录加入模块搜索路径后启动应用。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from main import run

if __name__ == "__main__":
    run()
