"""
客户端主窗口
"""

import sys
from datetime import datetime
from typing import Optional

try:
    from PyQt6.QtWidgets import (
        QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
        QPushButton, QLineEdit, QListWidget, QListWidgetItem,
        QSplitter, QFrame, QMessageBox, QStackedWidget, QScrollArea
    )
    from PyQt6.QtCore import Qt, QSettings
    from PyQt6.QtGui import QColor, QFont, QIcon
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False

from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.utils import escape_html, parse_private_message
from core.touch_support import apply_touch_support, setup_touch_stylesheet
from core.dpi_adaptive import DPIAdaptive, dp, sp, get_adaptive_stylesheet
from themes import get_theme
from .socket_thread import SocketThread
from .session_manager import SessionManager
from .chat_display import ChatDisplay


class MainWindow(QMainWindow):
    """主窗口"""
    
    def __init__(self, nickname: str, config: dict = None, parent=None):
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt6 未安装")
        
        super().__init__(parent)
        
        self.config = config or {}
        self.nickname = nickname
        self.official_nickname: Optional[str] = None
        
        # 主题
        self.theme = get_theme(self.config.get('ui', {}).get('theme', 'default'))
        
        # 会话管理
        self.session_manager = SessionManager(config)
        
        # 用户列表
        self.user_list: list = []
        
        # Socket 线程
        self.socket_thread: Optional[SocketThread] = None
        
        # UI 组件引用
        self.displays: dict = {}  # session_id -> ChatDisplay
        self.tab_buttons: dict = {}  # session_id -> QPushButton
        
        # DPI 缩放
        self.dpi_scale = DPIAdaptive.get_scale_factor()
        
        self.setup_ui()
        self.apply_theme()
        self.setup_touch()
        self.connect_to_server()
    
    def setup_ui(self):
        """初始化界面"""
        # 窗口设置（使用 DPI 自适应大小）
        self.setWindowTitle(f"{self.config.get('ui', {}).get('window_title', 'ChatOnline')} - {self.nickname}")
        self.setMinimumSize(
            dp(self.config.get('ui', {}).get('min_window_width', 800)),
            dp(self.config.get('ui', {}).get('min_window_height', 500))
        )
        self.resize(
            dp(self.config.get('ui', {}).get('window_width', 1200)),
            dp(self.config.get('ui', {}).get('window_height', 800))
        )
        
        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        
        layout = QHBoxLayout(central)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)
        
        # 左侧面板
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # 右侧面板
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # 设置分割比例
        sidebar_width = self.config.get('ui', {}).get('sidebar_width', 250)
        total_width = self.width()
        splitter.setSizes([sidebar_width, total_width - sidebar_width])
    
    def create_left_panel(self) -> QWidget:
        """创建左侧面板"""
        panel = QWidget()
        panel.setStyleSheet("""
            QWidget {
                background-color: #2c3e50;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(dp(10))
        layout.setContentsMargins(dp(15), dp(20), dp(15), dp(20))
        
        # 标题
        title = QLabel("[在线用户]")
        title.setStyleSheet(f"""
            font-weight: bold; 
            font-size: {sp(15)}px; 
            color: #ecf0f1;
            padding-bottom: {dp(10)}px;
        """)
        layout.addWidget(title)
        
        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: #34495e;")
        layout.addWidget(line)
        
        # 用户列表
        self.user_list_widget = QListWidget()
        self.user_list_widget.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
                color: white;
                outline: none;
            }}
            QListWidget::item {{
                padding: {dp(12)}px;
                border-radius: {dp(8)}px;
                margin: {dp(3)}px 0;
                font-size: {sp(13)}px;
                min-height: {dp(24)}px;
            }}
            QListWidget::item:selected {{
                background-color: #3498db;
            }}
            QListWidget::item:hover {{
                background-color: #34495e;
            }}
        """)
        self.user_list_widget.setSpacing(dp(5))
        self.user_list_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        
        # 双击开启私聊
        if self.config.get('private_chat', {}).get('double_click_to_chat', True):
            self.user_list_widget.itemDoubleClicked.connect(self.on_user_double_clicked)
        
        layout.addWidget(self.user_list_widget)
        
        # 提示
        hint = QLabel("[提示] 双击用户开始私聊")
        hint.setStyleSheet(f"color: #95a5a6; font-size: {sp(11)}px; padding: {dp(5)}px;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hint.setWordWrap(True)
        layout.addWidget(hint)
        
        # 我的信息
        layout.addSpacing(dp(15))
        me_line = QFrame()
        me_line.setFrameShape(QFrame.Shape.HLine)
        me_line.setStyleSheet("background-color: #34495e;")
        layout.addWidget(me_line)
        
        self.my_info_label = QLabel(f"[我] {self.nickname}")
        self.my_info_label.setStyleSheet(f"""
            color: #ecf0f1;
            font-size: {sp(13)}px;
            padding: {dp(15)}px {dp(5)}px;
            font-weight: 500;
        """)
        layout.addWidget(self.my_info_label)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """创建右侧面板"""
        panel = QWidget()
        panel.setStyleSheet("background-color: #f0f2f5;")
        
        layout = QVBoxLayout(panel)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # ========== 会话标签栏 ==========
        tabs_container = QWidget()
        tabs_container.setStyleSheet("""
            QWidget {
                background-color: white;
                border-bottom: 1px solid #e0e0e0;
            }
        """)
        tabs_layout = QHBoxLayout(tabs_container)
        tabs_layout.setSpacing(dp(5))
        tabs_layout.setContentsMargins(dp(10), dp(5), dp(10), dp(5))
        
        # 大厅标签
        self.hall_btn = self.create_tab_button("[大厅]", "hall")
        self.hall_btn.setChecked(True)
        tabs_layout.addWidget(self.hall_btn)
        
        # 私聊标签容器
        self.private_tabs_layout = QHBoxLayout()
        self.private_tabs_layout.setSpacing(dp(5))
        tabs_layout.addLayout(self.private_tabs_layout)
        
        tabs_layout.addStretch()
        layout.addWidget(tabs_container)
        
        # ========== 会话显示区域 ==========
        self.session_stack = QStackedWidget()
        
        # 创建大厅显示区域
        self.hall_display = ChatDisplay(self.config)
        self.session_stack.addWidget(self.hall_display)
        self.displays["hall"] = self.hall_display
        
        layout.addWidget(self.session_stack, 1)
        
        # ========== 会话信息栏 ==========
        info_bar = QWidget()
        info_bar.setStyleSheet("""
            QWidget {
                background-color: white;
                border-top: 1px solid #e0e0e0;
                border-bottom: 1px solid #e0e0e0;
            }
        """)
        info_layout = QHBoxLayout(info_bar)
        info_layout.setContentsMargins(dp(20), dp(8), dp(20), dp(8))
        
        self.session_info = QLabel("[大厅] 群聊大厅")
        self.session_info.setStyleSheet(f"""
            font-size: {sp(13)}px; 
            font-weight: bold;
            color: #2c3e50;
        """)
        info_layout.addWidget(self.session_info)
        info_layout.addStretch()
        
        self.input_hint = QLabel("发送到大厅")
        self.input_hint.setStyleSheet(f"color: #007bff; font-size: {sp(12)}px;")
        info_layout.addWidget(self.input_hint)
        
        layout.addWidget(info_bar)
        
        # ========== 输入区域 ==========
        input_container = QWidget()
        input_container.setStyleSheet("background-color: white;")
        
        input_layout = QVBoxLayout(input_container)
        input_layout.setSpacing(dp(10))
        input_layout.setContentsMargins(dp(20), dp(15), dp(20), dp(20))
        
        # 输入框
        input_row = QHBoxLayout()
        input_row.setSpacing(dp(10))
        
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("输入消息，按 Enter 发送... (使用 @用户名 可私聊)")
        
        # 回车发送
        if self.config.get('messages', {}).get('enter_to_send', True):
            self.message_input.returnPressed.connect(self.send_message)
        
        self.message_input.setEnabled(False)
        self.message_input.setMinimumHeight(dp(40))
        self.message_input.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid #ddd;
                border-radius: {dp(20)}px;
                padding: {dp(10)}px {dp(20)}px;
                font-size: {sp(14)}px;
                background-color: #f8f9fa;
            }}
            QLineEdit:focus {{
                border-color: #007bff;
                background-color: white;
            }}
            QLineEdit:disabled {{
                background-color: #e9ecef;
                color: #6c757d;
            }}
        """)
        input_row.addWidget(self.message_input)
        
        # 发送按钮
        send_btn = QPushButton("发送")
        send_btn.setFixedWidth(dp(90))
        send_btn.setMinimumHeight(dp(40))
        send_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        send_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #007bff;
                color: white;
                border: none;
                padding: {dp(10)}px {dp(20)}px;
                border-radius: {dp(20)}px;
                font-size: {sp(14)}px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #0056b3;
            }}
            QPushButton:pressed {{
                background-color: #004494;
            }}
            QPushButton:disabled {{
                background-color: #6c757d;
            }}
        """)
        send_btn.clicked.connect(self.send_message)
        input_row.addWidget(send_btn)
        
        input_layout.addLayout(input_row)
        layout.addWidget(input_container)
        
        return panel
    
    def create_tab_button(self, text: str, session_id: str) -> QPushButton:
        """创建标签按钮"""
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setProperty("session_id", session_id)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(dp(32))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: #6c757d;
                padding: {dp(8)}px {dp(16)}px;
                border: none;
                border-radius: {dp(6)}px;
                font-size: {sp(13)}px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: #e9ecef;
                color: #495057;
            }}
            QPushButton:checked {{
                background-color: #007bff;
                color: white;
            }}
        """)
        btn.clicked.connect(lambda: self.switch_session(session_id))
        self.tab_buttons[session_id] = btn
        return btn

    def connect_to_server(self):
        """连接服务器"""
        host = self.config.get('connection', {}).get('server_host', '127.0.0.1')
        port = self.config.get('connection', {}).get('server_port', 30000)
        
        self.socket_thread = SocketThread(host, port, self.nickname)
        
        # 连接信号
        self.socket_thread.message_received.connect(self.on_message_received)
        self.socket_thread.user_joined.connect(self.on_user_joined)
        self.socket_thread.user_left.connect(self.on_user_left)
        self.socket_thread.user_list_updated.connect(self.on_user_list_updated)
        self.socket_thread.connected.connect(self.on_connected)
        self.socket_thread.disconnected.connect(self.on_disconnected)
        self.socket_thread.error_occurred.connect(self.on_error)
        
        self.socket_thread.start()
        
        self.hall_display.add_system_message("正在连接服务器...", 
            datetime.now().strftime(self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')))
    
    def on_connected(self):
        """连接成功"""
        self.hall_display.add_system_message("[连接成功] 连接成功！",
            datetime.now().strftime(self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')))
        self.message_input.setEnabled(True)
        self.message_input.setFocus()
    
    def on_disconnected(self):
        """连接断开"""
        self.hall_display.add_system_message("[断开] 与服务器断开连接",
            datetime.now().strftime(self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')))
        self.message_input.setEnabled(False)
    
    def on_error(self, error_msg: str):
        """错误处理"""
        self.hall_display.add_system_message(f"[错误] {error_msg}",
            datetime.now().strftime(self.config.get('ui', {}).get('timestamp_format', '%H:%M:%S')))
        QMessageBox.critical(self, "错误", error_msg)
    
    def on_user_list_updated(self, user_list: list):
        """用户列表更新"""
        self.user_list = user_list
        self.update_user_list_display()
        
        # 更新我的正式昵称
        if user_list and not self.official_nickname:
            self.official_nickname = user_list[-1]
            self.my_info_label.setText(f"[我] {self.official_nickname}")
            self.setWindowTitle(f"{self.config.get('ui', {}).get('window_title', 'ChatOnline')} - {self.official_nickname}")
    
    def on_user_joined(self, username: str):
        """用户加入"""
        if username not in self.user_list:
            self.user_list.append(username)
            self.update_user_list_display()
    
    def on_user_left(self, username: str):
        """用户离开"""
        if username in self.user_list:
            self.user_list.remove(username)
            self.update_user_list_display()
    
    def update_user_list_display(self):
        """更新用户列表显示"""
        self.user_list_widget.clear()
        for user in self.user_list:
            if user == self.official_nickname:
                item = QListWidgetItem(f"[我] {user}")
                item.setForeground(QColor("#3498db"))
            else:
                item = QListWidgetItem(f"[用户] {user}")
                item.setForeground(QColor("#ecf0f1"))
            self.user_list_widget.addItem(item)
    
    def on_message_received(self, msg_type: str, sender: str, content: str, data: dict):
        """收到消息"""
        timestamp = data.get('timestamp', datetime.now().strftime('%H:%M:%S'))
        
        # 系统消息
        if msg_type == 'system':
            self.hall_display.add_system_message(content, timestamp)
            return
        
        # 错误消息
        if msg_type == 'error':
            QMessageBox.warning(self, "服务器提示", content)
            return
        
        # 检查是否为私聊
        is_private, target_user, actual_content = parse_private_message(content)
        
        if is_private:
            # 确定私聊对象
            if sender == self.official_nickname:
                other_user = target_user
            else:
                other_user = sender
            
            if other_user and other_user != self.official_nickname:
                session = self.session_manager.get_or_create_private_session(other_user)
                
                # 创建显示区域（如果不存在）
                if session.session_id not in self.displays:
                    self.create_private_session_ui(session)
                
                # 显示消息
                display = self.displays[session.session_id]
                if sender == self.official_nickname:
                    display.add_my_message(actual_content, timestamp)
                else:
                    display.add_other_message(sender, actual_content, timestamp)
                
                # 如果不是当前会话，增加未读
                if self.session_manager.current_session_id != session.session_id:
                    session.increment_unread()
                    self.update_tab_labels()
                
                return
        
        # 大厅消息
        is_self = (sender == self.official_nickname)
        self.session_manager.add_message("hall", sender, content, timestamp, is_self)
        
        if is_self:
            self.hall_display.add_my_message(content, timestamp)
        else:
            self.hall_display.add_other_message(sender, content, timestamp)
        
        # 如果不是在大厅，增加未读
        if self.session_manager.current_session_id != "hall":
            self.hall_display = self.displays["hall"]
            self.session_manager.sessions["hall"].increment_unread()
            self.update_tab_labels()
    
    def create_private_session_ui(self, session):
        """创建私聊会话的 UI"""
        session_id = session.session_id
        username = session.session_name
        
        # 创建标签
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        btn = QPushButton(f"[私聊] {username}")
        btn.setCheckable(True)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setMinimumHeight(dp(28))
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: #6c757d;
                padding: {dp(8)}px {dp(12)}px;
                border: none;
                border-radius: {dp(6)}px 0 0 {dp(6)}px;
                font-size: {sp(13)}px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: #e9ecef;
            }}
            QPushButton:checked {{
                background-color: #007bff;
                color: white;
            }}
        """)
        btn.clicked.connect(lambda: self.switch_session(session_id))
        
        close_btn = QPushButton("×")
        close_btn.setFixedSize(dp(24), dp(28))
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: #adb5bd;
                font-size: {sp(14)}px;
                font-weight: bold;
                border: none;
                border-radius: 0 {dp(6)}px {dp(6)}px 0;
            }}
            QPushButton:hover {{
                background-color: #dc3545;
                color: white;
            }}
        """)
        close_btn.clicked.connect(lambda: self.close_private_session(session_id))
        
        layout.addWidget(btn)
        layout.addWidget(close_btn)
        self.private_tabs_layout.addWidget(container)
        
        # 创建显示区域
        display = ChatDisplay(self.config)
        self.session_stack.addWidget(display)
        
        # 保存引用
        session.btn = btn
        session.container = container
        self.displays[session_id] = display
        self.tab_buttons[session_id] = btn
    
    def switch_session(self, session_id: str):
        """切换会话"""
        session = self.session_manager.switch_session(session_id)
        if not session:
            return
        
        # 更新按钮状态
        for btn in self.tab_buttons.values():
            btn.setChecked(False)
        
        if session_id in self.tab_buttons:
            self.tab_buttons[session_id].setChecked(True)
        
        # 切换显示区域
        if session_id in self.displays:
            self.session_stack.setCurrentWidget(self.displays[session_id])
        
        # 更新信息栏
        if session_id == "hall":
            self.session_info.setText("[大厅] 群聊大厅")
            self.input_hint.setText("发送到大厅")
            self.message_input.setPlaceholderText("输入消息，按 Enter 发送... (使用 @用户名 可私聊)")
        else:
            self.session_info.setText(f"[私聊] {session.session_name}")
            self.input_hint.setText(f"私信给: @{session.session_name}")
            self.message_input.setPlaceholderText(f"发送私信给 @{session.session_name}...")
        
        self.update_tab_labels()
    
    def close_private_session(self, session_id: str):
        """关闭私聊会话"""
        session = self.session_manager.get_session(session_id)
        if not session:
            return
        
        # 从 UI 移除
        if hasattr(session, 'container'):
            session.container.deleteLater()
        if session_id in self.displays:
            self.session_stack.removeWidget(self.displays[session_id])
            self.displays[session_id].deleteLater()
            del self.displays[session_id]
        if session_id in self.tab_buttons:
            del self.tab_buttons[session_id]
        
        # 从管理器移除
        self.session_manager.close_private_session(session_id)
        
        # 切换回大厅
        self.switch_session("hall")
    
    def update_tab_labels(self):
        """更新标签文字（显示未读数）"""
        # 大厅
        hall_session = self.session_manager.get_session("hall")
        if hall_session and hall_session.unread_count > 0:
            self.hall_btn.setText(f"[大厅] ({hall_session.unread_count})")
        else:
            self.hall_btn.setText("[大厅]")
        
        # 私聊
        for session in self.session_manager.get_private_sessions():
            if hasattr(session, 'btn'):
                if session.unread_count > 0:
                    session.btn.setText(f"[私聊] {session.session_name} [新]")
                    session.btn.setStyleSheet(f"""
                        QPushButton {{
                            background-color: transparent;
                            color: #dc3545;
                            padding: {dp(8)}px {dp(12)}px;
                            border: none;
                            border-radius: {dp(6)}px 0 0 {dp(6)}px;
                            font-size: {sp(13)}px;
                            font-weight: bold;
                        }}
                        QPushButton:hover {{
                            background-color: #e9ecef;
                        }}
                        QPushButton:checked {{
                            background-color: #007bff;
                            color: white;
                        }}
                    """)
                else:
                    session.btn.setText(f"[私聊] {session.session_name}")
                    session.btn.setStyleSheet(f"""
                        QPushButton {{
                            background-color: transparent;
                            color: #6c757d;
                            padding: {dp(8)}px {dp(12)}px;
                            border: none;
                            border-radius: {dp(6)}px 0 0 {dp(6)}px;
                            font-size: {sp(13)}px;
                            font-weight: 500;
                        }}
                        QPushButton:hover {{
                            background-color: #e9ecef;
                        }}
                        QPushButton:checked {{
                            background-color: #007bff;
                            color: white;
                        }}
                    """)
    
    def on_user_double_clicked(self, item: QListWidgetItem):
        """双击用户开始私聊"""
        text = item.text()
        
        # 提取用户名
        if text.startswith("[用户] "):
            username = text[5:].split(" (")[0]
        elif text.startswith("[我] "):
            username = text[4:].split(" (")[0]
        else:
            username = text
        
        # 不能和自己私聊
        if username == self.official_nickname:
            QMessageBox.information(self, "提示", "不能和自己私聊哦！")
            return
        
        # 创建或切换到私聊会话
        session = self.session_manager.get_or_create_private_session(username)
        if session.session_id not in self.displays:
            self.create_private_session_ui(session)
        self.switch_session(session.session_id)
    
    def send_message(self):
        """发送消息"""
        content = self.message_input.text().strip()
        if not content:
            return
        
        if not (self.socket_thread and self.socket_thread.running):
            return
        
        # 检查消息长度
        max_len = self.config.get('messages', {}).get('max_input_length', 500)
        if len(content) > max_len:
            QMessageBox.warning(self, "提示", f"消息过长，最多 {max_len} 个字符")
            return
        
        # 获取当前会话
        current_session = self.session_manager.get_current_session()
        
        message_to_send = content
        
        # 如果是私聊会话，自动添加 @用户名 前缀
        if current_session.session_type == "private":
            target_user = current_session.session_name
            
            # 检查用户是否在线
            if target_user not in self.user_list:
                QMessageBox.warning(self, "提示", f"用户 {target_user} 已离线")
                return
            
            # 自动添加前缀
            if not content.startswith('@'):
                message_to_send = f"@{target_user} {content}"
        
        # 发送
        if self.socket_thread.send_message(message_to_send):
            self.message_input.clear()
    
    def closeEvent(self, event):
        """关闭窗口"""
        reply = QMessageBox.question(
            self, '退出',
            '确定要退出聊天室吗？',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.socket_thread:
                self.socket_thread.stop()
            event.accept()
        else:
            event.ignore()
    
    def apply_theme(self):
        """应用主题"""
        pass  # 主题已在 setup_ui 中应用
    
    def setup_touch(self):
        """设置触摸支持"""
        # 为用户列表启用触摸
        apply_touch_support(self.user_list_widget)
        
        # 为聊天显示区域启用触摸
        apply_touch_support(self.hall_display)
        
        # 应用触摸优化的样式表
        self.setStyleSheet(self.styleSheet() + setup_touch_stylesheet())
