#!/usr/bin/env python
# coding: utf-8
"""
ChatOnline 服务器启动脚本
"""

import sys
import os
import io
from pathlib import Path

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加项目目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from server import ChatServer


def safe_print(text):
    """安全打印，处理编码问题"""
    try:
        print(text)
    except UnicodeEncodeError:
        # 如果无法编码，替换 emoji 为文本
        text = text.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
        print(text)


def main():
    """主函数"""
    # 获取配置目录
    config_dir = Path(__file__).parent / "config"
    
    safe_print("=" * 50)
    safe_print("[启动器] ChatOnline 服务器启动器")
    safe_print("=" * 50)
    safe_print("")
    
    try:
        # 创建并启动服务器
        server = ChatServer(str(config_dir))
        
        # 检查是否有命令行参数覆盖配置
        import argparse
        parser = argparse.ArgumentParser(description='ChatOnline 服务器')
        parser.add_argument('-H', '--host', help='监听地址 (默认: 0.0.0.0)')
        parser.add_argument('-p', '--port', type=int, help='监听端口 (默认: 30000)')
        args = parser.parse_args()
        
        if args.host:
            server.config['server']['host'] = args.host
        if args.port:
            server.config['server']['port'] = args.port
        
        server.start()
        
    except KeyboardInterrupt:
        safe_print("\n\n[中断] 收到中断信号，正在关闭...")
    except Exception as e:
        safe_print(f"\n[错误] {e}")
        import traceback
        traceback.print_exc()
    finally:
        safe_print("\n[关闭] 服务器已关闭")


if __name__ == '__main__':
    main()
