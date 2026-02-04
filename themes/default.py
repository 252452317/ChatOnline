"""
默认主题
现代化的蓝色调设计
"""


class DefaultTheme:
    """默认主题 - 现代化蓝色调"""
    
    name = "default"
    display_name = "默认主题"
    
    # 颜色定义
    colors = {
        # 主色调
        'primary': '#007bff',
        'primary_dark': '#0056b3',
        'primary_light': '#4da3ff',
        
        # 背景色
        'bg_main': '#f0f2f5',
        'bg_sidebar': '#2c3e50',
        'bg_chat': '#f0f2f5',
        'bg_input': '#ffffff',
        'bg_card': '#ffffff',
        
        # 文字颜色
        'text_primary': '#2c3e50',
        'text_secondary': '#6c757d',
        'text_light': '#ecf0f1',
        'text_muted': '#95a5a6',
        
        # 边框颜色
        'border': '#e0e0e0',
        'border_light': '#e9ecef',
        
        # 状态颜色
        'success': '#28a745',
        'warning': '#ffc107',
        'danger': '#dc3545',
        'info': '#17a2b8',
    }
    
    # 聊天消息气泡颜色
    message_bubbles = {
        'self_bg': '#007bff',
        'self_text': '#ffffff',
        'other_bg': '#ffffff',
        'other_text': '#2c3e50',
        'system_bg': 'rgba(189, 195, 199, 0.3)',
        'system_text': '#7f8c8d',
    }
    
    # 样式表
    stylesheets = {
        'main_window': """
            QMainWindow {
                background-color: #f0f2f5;
            }
            QWidget {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
            }
        """,
        
        'sidebar': """
            QWidget {
                background-color: #2c3e50;
            }
            QLabel {
                color: #ecf0f1;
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
                background-color: #3498db;
            }
            QListWidget::item:hover {
                background-color: #34495e;
            }
        """,
        
        'chat_area': """
            QScrollArea {
                background-color: #f0f2f5;
                border: none;
            }
        """,
        
        'input_area': """
            QWidget {
                background-color: white;
            }
            QLineEdit {
                border: 1px solid #ddd;
                border-radius: 20px;
                padding: 10px 20px;
                font-size: 14px;
                background-color: #f8f9fa;
            }
            QLineEdit:focus {
                border-color: #007bff;
                background-color: white;
            }
        """,
        
        'send_button': """
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004494;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """,
        
        'tab_button': """
            QPushButton {
                background-color: transparent;
                color: #6c757d;
                padding: 8px 16px;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #e9ecef;
                color: #495057;
            }
            QPushButton:checked {
                background-color: #007bff;
                color: white;
            }
        """,
        
        'login_dialog': """
            QDialog {
                background-color: #f8f9fa;
            }
            QLabel {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
            }
            QLineEdit {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                padding: 12px;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                font-size: 14px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #007bff;
            }
            QPushButton {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                background-color: #007bff;
                color: white;
                padding: 12px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004494;
            }
        """,
        
        'message_bubble_self': """
            QLabel {
                background-color: #007bff;
                color: white;
                padding: 10px 16px;
                border-radius: 18px 18px 4px 18px;
                font-size: 14px;
                line-height: 1.5;
            }
        """,
        
        'message_bubble_other': """
            QLabel {
                background-color: white;
                color: #2c3e50;
                padding: 10px 16px;
                border-radius: 18px 18px 18px 4px;
                font-size: 14px;
                line-height: 1.5;
                border: 1px solid #e9ecef;
            }
        """,
        
        'message_system': """
            QLabel {
                color: #7f8c8d;
                font-size: 12px;
                background-color: rgba(189, 195, 199, 0.3);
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
