"""
樱色学园 Android 版
Buildozer 入口 - 设置移动模式后启动游戏
"""
import os
import sys

os.environ["MOBILE_MODE"] = "1"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 执行移动版主程序
exec(open(os.path.join(os.path.dirname(__file__), "mobile_main.py"), encoding="utf-8").read())
