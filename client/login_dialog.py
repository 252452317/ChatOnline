"""
登录对话框
"""

import sys
from typing import Optional

try:
    from PyQt6.QtWidgets import (
        QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
        QLineEdit, QComboBox, QMessageBox, QWidget
    )
    from PyQt6.QtCore import Qt, QSettings
    from PyQt6.QtGui import QFont
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.utils import validate_nickname
from core.touch_support import apply_touch_support, setup_touch_stylesheet
from core.dpi_adaptive import DPIAdaptive, dp, sp
from themes import get_theme


class LoginDialog(QDialog):
    """登录对话框"""
    
    def __init__(self, config: dict = None, parent=None):
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt6 未安装")
        
        super().__init__(parent)
        
        self.config = config or {}
        self.nickname: Optional[str] = None
        
        # DPI 缩放
        self.dpi_scale = DPIAdaptive.get_scale_factor()
        
        # 加载设置
        self.settings = QSettings("ChatOnline", "Client")
        
        self.setup_ui()
        self.load_default_nickname()
        self.setup_touch()
    
    def setup_ui(self):
        """初始化界面"""
        # 获取主题
        theme_name = self.config.get('ui', {}).get('theme', 'default')
        theme = get_theme(theme_name)
        
        # 窗口设置（DPI 自适应）
        self.setWindowTitle(f"{self.config.get('ui', {}).get('window_title', 'ChatOnline')} - 登录")
        self.setFixedSize(dp(450), dp(350))
        
        # 应用主题样式
        self.setStyleSheet(theme.get_stylesheet('login_dialog'))
        
        # 主布局
        layout = QVBoxLayout(self)
        layout.setSpacing(dp(15))
        layout.setContentsMargins(dp(40), dp(30), dp(40), dp(30))
        
        # 标题
        title = QLabel("ChatOnline")
        title.setStyleSheet(f"font-size: {sp(28)}px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # 副标题
        subtitle = QLabel("请输入您的昵称")
        subtitle.setStyleSheet(f"font-size: {sp(13)}px; color: #6c757d;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(dp(20))
        
        # 昵称输入区域
        nickname_layout = QVBoxLayout()
        
        nickname_label = QLabel("昵称:")
        nickname_label.setStyleSheet(f"font-size: {sp(13)}px; font-weight: bold; color: #495057;")
        nickname_layout.addWidget(nickname_label)
        
        # 历史昵称下拉框
        self.nickname_combo = QComboBox()
        self.nickname_combo.setEditable(True)
        self.nickname_combo.setPlaceholderText("输入或选择昵称（最多20个字符）")
        self.nickname_combo.setMinimumHeight(dp(40))
        self.nickname_combo.setStyleSheet(f"""
            QComboBox {{
                font-size: {sp(14)}px;
                padding: {dp(8)}px;
            }}
        """)
        
        # 设置最大长度
        max_len = self.config.get('user', {}).get('max_history_nicknames', 20)
        line_edit = self.nickname_combo.lineEdit()
        if line_edit:
            line_edit.setMaxLength(20)
        
        self.load_history_nicknames()
        nickname_layout.addWidget(self.nickname_combo)
        
        layout.addLayout(nickname_layout)
        
        # 提示
        hint = QLabel("[提示] 首次使用请输入新昵称，之后可从下拉框选择历史昵称")
        hint.setStyleSheet(f"font-size: {sp(11)}px; color: #95a5a6;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setWordWrap(True)
        layout.addWidget(hint)
        
        layout.addStretch()
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.login_btn = QPushButton("登 录")
        self.login_btn.setFixedSize(dp(120), dp(45))
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet(f"""
            QPushButton {{
                font-size: {sp(14)}px;
                font-weight: bold;
            }}
        """)
        self.login_btn.clicked.connect(self.do_login)
        btn_layout.addWidget(self.login_btn)
        
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        
        # 设置焦点
        self.nickname_combo.setFocus()
    
    def load_history_nicknames(self):
        """加载历史昵称"""
        max_history = self.config.get('user', {}).get('max_history_nicknames', 10)
        
        history = self.settings.value("nicknames", [])
        if not isinstance(history, list):
            history = []
        
        # 去重并保持顺序
        seen = set()
        unique_history = []
        for name in history:
            if name and name not in seen:
                seen.add(name)
                unique_history.append(name)
        
        if unique_history:
            self.nickname_combo.addItem("[选择] 选择历史昵称...")
            for name in unique_history[:max_history]:
                self.nickname_combo.addItem(f"[历史] {name}")
                self.nickname_combo.setItemData(
                    self.nickname_combo.count() - 1, 
                    name
                )
    
    def load_default_nickname(self):
        """加载默认昵称"""
        default = self.config.get('user', {}).get('default_nickname', '')
        if default:
            self.nickname_combo.setEditText(default)
    
    def save_nickname(self, nickname: str):
        """保存昵称到历史记录"""
        max_history = self.config.get('user', {}).get('max_history_nicknames', 10)
        
        history = self.settings.value("nicknames", [])
        if not isinstance(history, list):
            history = []
        
        # 移到最前面
        if nickname in history:
            history.remove(nickname)
        history.insert(0, nickname)
        
        # 限制数量
        history = history[:max_history]
        
        self.settings.setValue("nicknames", history)
        
        # 如果启用了记住登录
        if self.config.get('user', {}).get('remember_login', True):
            self.settings.setValue("last_nickname", nickname)
    
    def do_login(self):
        """执行登录"""
        # 获取输入
        text = self.nickname_combo.currentText().strip()
        
        # 处理前缀
        if text.startswith("[历史] "):
            nickname = text[5:].strip()
        elif text.startswith("[选择] "):
            QMessageBox.warning(self, "提示", "请选择一个历史昵称或输入新昵称！")
            return
        else:
            nickname = text
        
        # 验证昵称
        max_len = self.config.get('user', {}).get('max_nickname_length', 20)
        is_valid, error = validate_nickname(nickname, max_length=max_len)
        
        if not is_valid:
            QMessageBox.warning(self, "昵称错误", error)
            return
        
        # 保存到历史
        self.save_nickname(nickname)
        
        self.nickname = nickname
        self.accept()
    
    def get_nickname(self) -> str:
        """获取昵称"""
        return self.nickname or ""
    
    def setup_touch(self):
        """设置触摸支持"""
        # 为下拉框启用触摸
        apply_touch_support(self.nickname_combo)
        
        # 应用触摸优化的样式表
        self.setStyleSheet(self.styleSheet() + setup_touch_stylesheet())
