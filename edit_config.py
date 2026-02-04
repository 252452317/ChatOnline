#!/usr/bin/env python
# coding: utf-8
"""
ChatOnline 配置编辑器启动脚本
提供友好的图形界面来编辑配置文件
"""

import sys
from pathlib import Path

# 添加项目目录到路径
sys.path.insert(0, str(Path(__file__).parent))

try:
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtGui import QFont
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    print("[错误] PyQt6 未安装")
    print("请运行: pip install PyQt6 PyYAML")
    sys.exit(1)

from config import ConfigEditor
from core.touch_support import TouchSupport


def main():
    """主函数"""
    # 创建应用
    app = QApplication(sys.argv)
    
    # 启用全局触摸支持
    TouchSupport.enable_global_touch(app)
    
    # 设置应用信息
    app.setApplicationName("ChatOnline 配置编辑器")
    app.setApplicationVersion("1.0.0")
    
    # 设置全局字体
    app.setFont(QFont("Microsoft YaHei UI", 10))
    
    print("=" * 50)
    print("[配置编辑器] ChatOnline 配置编辑器")
    print("=" * 50)
    print()
    print("使用说明:")
    print("- 左侧面板: 选择要编辑的配置文件")
    print("- 右侧面板: 编辑配置项")
    print("- 点击保存: 保存修改到配置文件")
    print()
    
    # 配置目录
    config_dir = Path(__file__).parent / "config"
    config_dir.mkdir(exist_ok=True)
    
    # 创建并显示主窗口
    window = ConfigEditor(str(config_dir))
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
