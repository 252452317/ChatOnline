"""
消息气泡组件
"""

from datetime import datetime
from typing import Optional

try:
    from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
    from PyQt6.QtCore import Qt
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.utils import escape_html
from core.dpi_adaptive import DPIAdaptive, dp, sp
from themes import get_theme


class MessageBubble(QWidget):
    """消息气泡组件"""
    
    def __init__(self, config: dict = None, parent=None):
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt6 未安装")
        
        super().__init__(parent)
        
        self.config = config or {}
        self.theme = get_theme(self.config.get('ui', {}).get('theme', 'default'))
        self.dpi_scale = DPIAdaptive.get_scale_factor()
        
        self.setup_ui()
    
    def setup_ui(self):
        """初始化界面"""
        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(dp(2))
        self.layout.setContentsMargins(dp(10), dp(5), dp(10), dp(5))
        
        # 背景透明
        self.setStyleSheet("background-color: transparent;")
    
    def set_system_message(self, content: str, timestamp: str):
        """设置系统消息"""
        # 清空布局
        self._clear_layout()
        
        # 系统消息样式（带 DPI 自适应字体）
        label = QLabel(f"[{timestamp}] {escape_html(content)}")
        base_style = self.theme.get_stylesheet('message_system')
        label.setStyleSheet(base_style + f"; font-size: {sp(12)}px;")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        
        self.layout.addWidget(label, alignment=Qt.AlignmentFlag.AlignCenter)
    
    def set_my_message(self, content: str, timestamp: str):
        """设置自己的消息（右侧）"""
        self._clear_layout()
        
        # 时间标签
        time_label = QLabel(f"{timestamp} 我")
        time_label.setStyleSheet(f"color: #95a5a6; font-size: {sp(11)}px;")
        time_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.layout.addWidget(time_label, alignment=Qt.AlignmentFlag.AlignRight)
        
        # 消息内容
        bubble = QLabel(escape_html(content))
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        base_style = self.theme.get_stylesheet('message_bubble_self')
        bubble.setStyleSheet(base_style + f"font-size: {sp(14)}px;")
        bubble.setMaximumWidth(dp(500))
        
        self.layout.addWidget(bubble, alignment=Qt.AlignmentFlag.AlignRight)
    
    def set_other_message(self, sender: str, content: str, timestamp: str):
        """设置他人消息（左侧）"""
        self._clear_layout()
        
        # 发送者和时间标签
        time_label = QLabel(f"{escape_html(sender)} {timestamp}")
        time_label.setStyleSheet(f"color: #95a5a6; font-size: {sp(11)}px;")
        time_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.layout.addWidget(time_label, alignment=Qt.AlignmentFlag.AlignLeft)
        
        # 消息内容
        bubble = QLabel(escape_html(content))
        bubble.setWordWrap(True)
        bubble.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        base_style = self.theme.get_stylesheet('message_bubble_other')
        bubble.setStyleSheet(base_style + f"font-size: {sp(14)}px;")
        bubble.setMaximumWidth(dp(500))
        
        self.layout.addWidget(bubble, alignment=Qt.AlignmentFlag.AlignLeft)
    
    def _clear_layout(self):
        """清空布局"""
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
