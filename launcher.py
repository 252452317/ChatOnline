#!/usr/bin/env python
# coding: utf-8
"""
ChatOnline 启动器
提供统一的启动入口
"""

import sys
import subprocess
from pathlib import Path

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QMessageBox
    )
    from PyQt6.QtCore import Qt
    from PyQt6.QtGui import QFont, QIcon
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False


class LauncherWindow(QMainWindow):
    """启动器主窗口"""
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("ChatOnline 启动器 🚀")
        self.setFixedSize(500, 400)
        
        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QVBoxLayout(central)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 30, 40, 30)
        
        # 标题
        title = QLabel("💬 ChatOnline")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 副标题
        subtitle = QLabel("现代化模块化聊天室")
        subtitle.setStyleSheet("font-size: 14px; color: #6c757d;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(30)
        
        # 按钮区域
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(15)
        
        # 启动服务器按钮
        server_btn = QPushButton("🖥️  启动服务器")
        server_btn.setFixedHeight(50)
        server_btn.setStyleSheet(self.get_button_style('#28a745'))
        server_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        server_btn.clicked.connect(self.start_server)
        btn_layout.addWidget(server_btn)
        
        # 启动客户端按钮
        client_btn = QPushButton("💻  启动客户端")
        client_btn.setFixedHeight(50)
        client_btn.setStyleSheet(self.get_button_style('#007bff'))
        client_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        client_btn.clicked.connect(self.start_client)
        btn_layout.addWidget(client_btn)
        
        # 配置编辑器按钮
        config_btn = QPushButton("⚙️  配置编辑器")
        config_btn.setFixedHeight(50)
        config_btn.setStyleSheet(self.get_button_style('#6c757d'))
        config_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        config_btn.clicked.connect(self.open_config_editor)
        btn_layout.addWidget(config_btn)
        
        layout.addLayout(btn_layout)
        
        layout.addStretch()
        
        # 版本信息
        version = QLabel("v2.0.0 | ChatOnline Project")
        version.setStyleSheet("color: #95a5a6; font-size: 11px;")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f8f9fa;
            }
            QWidget {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
            }
        """)
    
    def get_button_style(self, color: str) -> str:
        """获取按钮样式"""
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color)};
            }}
            QPushButton:pressed {{
                background-color: {self.darken_color(color, 0.8)};
            }}
        """
    
    def darken_color(self, hex_color: str, factor: float = 0.9) -> str:
        """加深颜色"""
        # 简单的颜色加深
        hex_color = hex_color.lstrip('#')
        r = int(int(hex_color[0:2], 16) * factor)
        g = int(int(hex_color[2:4], 16) * factor)
        b = int(int(hex_color[4:6], 16) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"
    
    def start_server(self):
        """启动服务器"""
        self.launch_script('start_server.py', '服务器')
    
    def start_client(self):
        """启动客户端"""
        self.launch_script('start_client.py', '客户端')
    
    def open_config_editor(self):
        """打开配置编辑器"""
        self.launch_script('edit_config.py', '配置编辑器')
    
    def launch_script(self, script_name: str, display_name: str):
        """启动脚本"""
        script_path = Path(__file__).parent / script_name
        
        if not script_path.exists():
            QMessageBox.critical(self, "错误", f"找不到文件: {script_name}")
            return
        
        try:
            # 在新窗口中启动
            if sys.platform == 'win32':
                subprocess.Popen(
                    [sys.executable, str(script_path)],
                    creationflags=subprocess.CREATE_NEW_CONSOLE
                )
            else:
                # Linux/Mac
                subprocess.Popen(
                    [sys.executable, str(script_path)],
                    start_new_session=True
                )
            
            QMessageBox.information(
                self, "启动成功",
                f"{display_name} 已在新窗口中启动"
            )
            
        except Exception as e:
            QMessageBox.critical(
                self, "启动失败",
                f"启动 {display_name} 失败:\n{str(e)}"
            )


def main():
    """主函数"""
    if not PYQT_AVAILABLE:
        print("❌ 错误: PyQt6 未安装")
        print("请运行: pip install PyQt6")
        return 1
    
    app = QApplication(sys.argv)
    app.setFont(QFont("Microsoft YaHei UI", 10))
    
    window = LauncherWindow()
    window.show()
    
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
