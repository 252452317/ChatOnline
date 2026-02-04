"""
聊天显示区域组件
"""

from datetime import datetime

try:
    from PyQt6.QtWidgets import (
        QWidget, QVBoxLayout, QScrollArea, QFrame
    )
    from PyQt6.QtCore import Qt
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False

from core.touch_support import apply_touch_support
from core.dpi_adaptive import DPIAdaptive, dp, sp
from .message_bubble import MessageBubble


class ChatDisplay(QScrollArea):
    """聊天显示区域"""
    
    def __init__(self, config: dict = None, parent=None):
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt6 未安装")
        
        super().__init__(parent)
        
        self.config = config or {}
        
        self.setup_ui()
    
    def setup_ui(self):
        """初始化界面"""
        # DPI 缩放
        self.dpi_scale = DPIAdaptive.get_scale_factor()
        
        # 滚动区域设置
        self.setWidgetResizable(True)
        self.setFrameStyle(QFrame.Shape.NoFrame)
        
        # 启用触摸支持
        apply_touch_support(self)
        
        # 消息容器
        self.container = QWidget()
        self.container.setStyleSheet("background-color: transparent;")
        
        self.messages_layout = QVBoxLayout(self.container)
        self.messages_layout.setSpacing(dp(5))
        self.messages_layout.setContentsMargins(dp(10), dp(10), dp(10), dp(10))
        self.messages_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        
        self.setWidget(self.container)
        
        # 滚动条样式（DPI 自适应）
        self.setStyleSheet(f"""
            QScrollArea {{
                background-color: #f0f2f5;
                border: none;
            }}
            QScrollBar:vertical {{
                background-color: #f1f1f1;
                width: {dp(12)}px;
                border-radius: {dp(6)}px;
            }}
            QScrollBar::handle:vertical {{
                background-color: #c1c1c1;
                border-radius: {dp(6)}px;
                min-height: {dp(30)}px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: #a1a1a1;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
    
    def clear_messages(self):
        """清空所有消息"""
        while self.messages_layout.count():
            item = self.messages_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
    def add_system_message(self, content: str, timestamp: str = None):
        """添加系统消息"""
        if timestamp is None:
            timestamp = datetime.now().strftime(
                self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')
            )
        
        bubble = MessageBubble(self.config)
        bubble.set_system_message(content, timestamp)
        self.messages_layout.addWidget(bubble)
        self.scroll_to_bottom()
    
    def add_my_message(self, content: str, timestamp: str = None):
        """添加自己的消息"""
        if timestamp is None:
            timestamp = datetime.now().strftime(
                self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')
            )
        
        bubble = MessageBubble(self.config)
        bubble.set_my_message(content, timestamp)
        self.messages_layout.addWidget(bubble)
        self.scroll_to_bottom()
    
    def add_other_message(self, sender: str, content: str, timestamp: str = None):
        """添加他人消息"""
        if timestamp is None:
            timestamp = datetime.now().strftime(
                self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')
            )
        
        bubble = MessageBubble(self.config)
        bubble.set_other_message(sender, content, timestamp)
        self.messages_layout.addWidget(bubble)
        self.scroll_to_bottom()
    
    def scroll_to_bottom(self):
        """滚动到底部"""
        scrollbar = self.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
