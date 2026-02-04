#!/usr/bin/env python
# coding: utf-8
"""
ChatOnline Android 客户端开发模式启动脚本
用于在桌面环境测试 Toga 应用
"""

import sys
import os

# 添加 src 到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# 导入并启动应用
from chatonline_android.app import main

if __name__ == '__main__':
    app = main()
    app.main_loop()
