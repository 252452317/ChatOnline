"""
深色主题
暗色调护眼设计
"""


class DarkTheme:
    """深色主题 - 暗色调护眼设计"""
    
    name = "dark"
    display_name = "深色主题"
    
    # 颜色定义
    colors = {
        # 主色调
        'primary': '#0d6efd',
        'primary_dark': '#0b5ed7',
        'primary_light': '#3d8bfd',
        
        # 背景色
        'bg_main': '#1a1a2e',
        'bg_sidebar': '#16213e',
        'bg_chat': '#0f3460',
        'bg_input': '#16213e',
        'bg_card': '#1a1a2e',
        
        # 文字颜色
        'text_primary': '#eaeaea',
        'text_secondary': '#a0a0a0',
        'text_light': '#eaeaea',
        'text_muted': '#707070',
        
        # 边框颜色
        'border': '#2a2a3e',
        'border_light': '#3a3a4e',
        
        # 状态颜色
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'info': '#17a2b8',
    }
    
    # 聊天消息气泡颜色
    message_bubbles = {
        'self_bg': '#0d6efd',
        'self_text': '#ffffff',
        'other_bg': '#2a2a3e',
        'other_text': '#eaeaea',
        'system_bg': 'rgba(100, 100, 120, 0.3)',
        'system_text': '#a0a0a0',
    }
    
    # 样式表
    stylesheets = {
        'main_window': """
            QMainWindow {
                background-color: #1a1a2e;
            }
            QWidget {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                color: #eaeaea;
            }
        """,
        
        'sidebar': """
            QWidget {
                background-color: #16213e;
            }
            QLabel {
                color: #eaeaea;
            }
        """,
        
        'user_list': """
            QListWidget {
                background-color: transparent;
                border: none;
                color: white;
                outline: none;
            }
            QListWidget::item {
                padding: 12px;
                border-radius: 8px;
                margin: 3px 0;
                font-size: 13px;
            }
            QListWidget::item:selected {
                background-color: #0d6efd;
            }
            QListWidget::item:hover {
                background-color: #0f3460;
            }
        """,
        
        'chat_area': """
            QScrollArea {
                background-color: #0f3460;
                border: none;
            }
        """,
        
        'input_area': """
            QWidget {
                background-color: #16213e;
            }
            QLineEdit {
                border: 1px solid #2a2a3e;
                border-radius: 20px;
                padding: 10px 20px;
                font-size: 14px;
                background-color: #1a1a2e;
                color: #eaeaea;
            }
            QLineEdit:focus {
                border-color: #0d6efd;
                background-color: #1a1a2e;
            }
        """,
        
        'send_button': """
            QPushButton {
                background-color: #0d6efd;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            QPushButton:pressed {
                background-color: #0a58ca;
            }
            QPushButton:disabled {
                background-color: #495057;
            }
        """,
        
        'tab_button': """
            QPushButton {
                background-color: transparent;
                color: #a0a0a0;
                padding: 8px 16px;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #2a2a3e;
                color: #eaeaea;
            }
            QPushButton:checked {
                background-color: #0d6efd;
                color: white;
            }
        """,
        
        'login_dialog': """
            QDialog {
                background-color: #16213e;
            }
            QLabel {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                color: #eaeaea;
            }
            QLineEdit {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                padding: 12px;
                border: 2px solid #2a2a3e;
                border-radius: 8px;
                font-size: 14px;
                background-color: #1a1a2e;
                color: #eaeaea;
            }
            QLineEdit:focus {
                border-color: #0d6efd;
            }
            QPushButton {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                background-color: #0d6efd;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            QPushButton:pressed {
                background-color: #0a58ca;
            }
        """,
        
        'message_bubble_self': """
            QLabel {
                background-color: #0d6efd;
                color: white;
                padding: 10px 16px;
                border-radius: 18px 18px 4px 18px;
                font-size: 14px;
                line-height: 1.5;
            }
        """,
        
        'message_bubble_other': """
            QLabel {
                background-color: #2a2a3e;
                color: #eaeaea;
                padding: 10px 16px;
                border-radius: 18px 18px 18px 4px;
                font-size: 14px;
                line-height: 1.5;
                border: 1px solid #3a3a4e;
            }
        """,
        
        'message_system': """
            QLabel {
                color: #a0a0a0;
                font-size: 12px;
                background-color: rgba(100, 100, 120, 0.3);
                padding: 5px 15px;
                border-radius: 12px;
            }
        """,
    }
    
    @classmethod
    def get_color(cls, name: str, default: str = '#000000') -> str:
        """获取颜色"""
        return cls.colors.get(name, default)
    
    @classmethod
    def get_stylesheet(cls, name: str, default: str = '') -> str:
        """获取样式表"""
        return cls.stylesheets.get(name, default)
    
    @classmethod
    def apply(cls, widget, style_name: str):
        """应用样式到组件"""
        stylesheet = cls.get_stylesheet(style_name)
        if stylesheet:
            widget.setStyleSheet(stylesheet)
