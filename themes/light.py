"""
浅色主题
清新的浅色调设计
"""


class LightTheme:
    """浅色主题 - 清新的浅色调设计"""
    
    name = "light"
    display_name = "浅色主题"
    
    # 颜色定义
    colors = {
        # 主色调
        'primary': '#2196f3',
        'primary_dark': '#1976d2',
        'primary_light': '#64b5f6',
        
        # 背景色
        'bg_main': '#fafafa',
        'bg_sidebar': '#e3f2fd',
        'bg_chat': '#ffffff',
        'bg_input': '#ffffff',
        'bg_card': '#ffffff',
        
        # 文字颜色
        'text_primary': '#212121',
        'text_secondary': '#757575',
        'text_light': '#424242',
        'text_muted': '#9e9e9e',
        
        # 边框颜色
        'border': '#e0e0e0',
        'border_light': '#eeeeee',
        
        # 状态颜色
        'success': '#4caf50',
        'warning': '#ff9800',
        'danger': '#f44336',
        'info': '#00bcd4',
    }
    
    # 聊天消息气泡颜色
    message_bubbles = {
        'self_bg': '#2196f3',
        'self_text': '#ffffff',
        'other_bg': '#f5f5f5',
        'other_text': '#212121',
        'system_bg': 'rgba(158, 158, 158, 0.2)',
        'system_text': '#757575',
    }
    
    # 样式表
    stylesheets = {
        'main_window': """
            QMainWindow {
                background-color: #fafafa;
            }
            QWidget {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
            }
        """,
        
        'sidebar': """
            QWidget {
                background-color: #e3f2fd;
            }
            QLabel {
                color: #424242;
            }
        """,
        
        'user_list': """
            QListWidget {
                background-color: transparent;
                border: none;
                color: #424242;
                outline: none;
            }
            QListWidget::item {
                padding: 12px;
                border-radius: 8px;
                margin: 3px 0;
                font-size: 13px;
            }
            QListWidget::item:selected {
                background-color: #2196f3;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #bbdefb;
            }
        """,
        
        'chat_area': """
            QScrollArea {
                background-color: #ffffff;
                border: none;
            }
        """,
        
        'input_area': """
            QWidget {
                background-color: #ffffff;
            }
            QLineEdit {
                border: 1px solid #e0e0e0;
                border-radius: 20px;
                padding: 10px 20px;
                font-size: 14px;
                background-color: #fafafa;
            }
            QLineEdit:focus {
                border-color: #2196f3;
                background-color: #ffffff;
            }
        """,
        
        'send_button': """
            QPushButton {
                background-color: #2196f3;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976d2;
            }
            QPushButton:pressed {
                background-color: #1565c0;
            }
            QPushButton:disabled {
                background-color: #bdbdbd;
            }
        """,
        
        'tab_button': """
            QPushButton {
                background-color: transparent;
                color: #757575;
                padding: 8px 16px;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #eeeeee;
                color: #424242;
            }
            QPushButton:checked {
                background-color: #2196f3;
                color: white;
            }
        """,
        
        'login_dialog': """
            QDialog {
                background-color: #ffffff;
            }
            QLabel {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
            }
            QLineEdit {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                padding: 12px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 14px;
                background-color: #fafafa;
            }
            QLineEdit:focus {
                border-color: #2196f3;
            }
            QPushButton {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                background-color: #2196f3;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #1976d2;
            }
            QPushButton:pressed {
                background-color: #1565c0;
            }
        """,
        
        'message_bubble_self': """
            QLabel {
                background-color: #2196f3;
                color: white;
                padding: 10px 16px;
                border-radius: 18px 18px 4px 18px;
                font-size: 14px;
                line-height: 1.5;
            }
        """,
        
        'message_bubble_other': """
            QLabel {
                background-color: #f5f5f5;
                color: #212121;
                padding: 10px 16px;
                border-radius: 18px 18px 18px 4px;
                font-size: 14px;
                line-height: 1.5;
                border: 1px solid #eeeeee;
            }
        """,
        
        'message_system': """
            QLabel {
                color: #757575;
                font-size: 12px;
                background-color: rgba(158, 158, 158, 0.2);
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
