#!/usr/bin/env python
# coding: utf-8
"""
ChatOnline 客户端启动脚本
"""

import sys
from pathlib import Path

# 添加项目目录到路径
sys.path.insert(0, str(Path(__file__).parent))

# 必须在创建 QApplication 前导入和设置
from core.dpi_adaptive import setup_high_dpi, DPIAdaptive, apply_global_font

# 设置高 DPI 支持（在创建 QApplication 前）
setup_high_dpi()

try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    print("[错误] PyQt6 未安装")
    print("请运行: pip install PyQt6")
    sys.exit(1)

from config import load_client_config
from client import LoginDialog, MainWindow
from core.touch_support import TouchSupport


def main():
    """主函数"""
    # 创建应用
    app = QApplication(sys.argv)
    
    # 初始化 DPI 自适应
    dpi_adaptive = DPIAdaptive()
    scale = dpi_adaptive.get_scale_factor()
    print(f"[DPI] 当前缩放比例: {scale:.2f}x")
    
    # 启用全局触摸支持
    TouchSupport.enable_global_touch(app)
    
    # 加载配置
    config_dir = Path(__file__).parent / "config"
    config = load_client_config(str(config_dir))
    
    # 设置全局字体（自动根据 DPI 缩放）
    font_family = config.get('ui', {}).get('font_family', 'Microsoft YaHei UI')
    base_font_size = config.get('ui', {}).get('font_size', 10)
    apply_global_font(app, font_family, base_font_size)
    
    print("=" * 40)
    print("[客户端] ChatOnline 客户端启动器")
    print("=" * 40)
    
    # 登录对话框
    login = LoginDialog(config)
    if login.exec() != LoginDialog.DialogCode.Accepted:
        print("[取消] 用户取消登录")
        sys.exit(0)
    
    nickname = login.get_nickname()
    print(f"[成功] 登录成功，昵称: {nickname}")
    
    # 主窗口
    window = MainWindow(nickname, config)
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
