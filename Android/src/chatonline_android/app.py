"""
ChatOnline Android 主应用
"""

import toga
from toga.style import Pack
from toga.style.pack import COLUMN, ROW, LEFT, CENTER, RIGHT
from datetime import datetime
from pathlib import Path

from .core.protocol import Protocol, MessageType
from .core.config import load_client_config
from .core.utils import validate_nickname, parse_private_message, escape_html
from .client.socket_client import SocketClient


class ChatOnlineApp(toga.App):
    """ChatOnline Android 应用主类"""
    
    def startup(self):
        """应用启动时调用"""
        # 加载配置
        self.config = load_client_config()
        
        # 用户状态
        self.nickname = None
        self.official_nickname = None
        self.user_list = []
        self.current_tab = "hall"  # hall 或 private:username
        self.private_sessions = {}  # username -> messages list
        self.hall_messages = []
        self.unread_counts = {"hall": 0}
        
        # Socket 客户端
        self.socket_client = None
        
        # 构建主界面
        self.build_main_window()
        
        # 显示登录对话框
        self.show_login_dialog()
    
    def build_main_window(self):
        """构建主窗口"""
        # 主容器 - 使用垂直布局
        self.main_box = toga.Box(style=Pack(direction=COLUMN, flex=1))
        
        # ========== 顶部标题栏 ==========
        header_box = toga.Box(
            style=Pack(
                direction=ROW, 
                padding=10, 
                background_color="#2c3e50"
            )
        )
        
        self.title_label = toga.Label(
            "ChatOnline",
            style=Pack(
                font_size=18, 
                font_weight="bold", 
                color="white",
                flex=1
            )
        )
        
        self.my_info_label = toga.Label(
            "未登录",
            style=Pack(
                font_size=12, 
                color="#bdc3c7",
                text_align=RIGHT
            )
        )
        
        header_box.add(self.title_label)
        header_box.add(self.my_info_label)
        
        # ========== 标签导航 ==========
        self.tabs_box = toga.Box(
            style=Pack(
                direction=ROW, 
                padding=5,
                background_color="#ecf0f1"
            )
        )
        
        # 大厅标签按钮
        self.hall_tab_btn = toga.Button(
            "大厅",
            on_press=lambda w: self.switch_tab("hall"),
            style=Pack(padding=5, flex=1)
        )
        self.hall_tab_btn.style.background_color = "#3498db"
        self.hall_tab_btn.style.color = "white"
        
        # 用户列表按钮
        self.users_tab_btn = toga.Button(
            f"用户(0)",
            on_press=lambda w: self.show_users_dialog(),
            style=Pack(padding=5, flex=1)
        )
        
        self.tabs_box.add(self.hall_tab_btn)
        self.tabs_box.add(self.users_tab_btn)
        
        # ========== 消息显示区域 ==========
        # 使用 ScrollContainer 来滚动消息
        self.messages_box = toga.Box(
            style=Pack(
                direction=COLUMN, 
                padding=10,
                flex=1
            )
        )
        
        self.messages_container = toga.ScrollContainer(
            content=self.messages_box,
            style=Pack(flex=1)
        )
        
        # 显示连接状态
        self.status_label = toga.Label(
            "等待连接...",
            style=Pack(
                font_size=12, 
                color="#7f8c8d",
                padding=5,
                text_align=CENTER
            )
        )
        
        # ========== 输入区域 ==========
        input_box = toga.Box(
            style=Pack(
                direction=COLUMN, 
                padding=10,
                background_color="#f8f9fa"
            )
        )
        
        # 私聊目标显示
        self.target_label = toga.Label(
            "发送到大厅",
            style=Pack(font_size=11, color="#007bff", padding_bottom=5)
        )
        
        # 输入框和发送按钮的行
        input_row = toga.Box(style=Pack(direction=ROW))
        
        self.message_input = toga.TextInput(
            placeholder="输入消息...",
            style=Pack(flex=1, padding_right=10),
            on_confirm=self.send_message
        )
        
        send_btn = toga.Button(
            "发送",
            on_press=self.send_message,
            style=Pack(width=80, background_color="#007bff", color="white")
        )
        
        input_row.add(self.message_input)
        input_row.add(send_btn)
        
        input_box.add(self.target_label)
        input_box.add(input_row)
        
        # 组装主界面
        self.main_box.add(header_box)
        self.main_box.add(self.tabs_box)
        self.main_box.add(self.messages_container)
        self.main_box.add(self.status_label)
        self.main_box.add(input_box)
        
        # 创建主窗口
        self.main_window = toga.MainWindow(
            title="ChatOnline 💬",
            size=(400, 700)
        )
        self.main_window.content = self.main_box
        self.main_window.show()
    
    def show_login_dialog(self):
        """显示登录对话框"""
        # 创建登录框内容
        login_box = toga.Box(style=Pack(direction=COLUMN, padding=20))
        
        title = toga.Label(
            "ChatOnline",
            style=Pack(font_size=24, font_weight="bold", text_align=CENTER, padding_bottom=10)
        )
        
        subtitle = toga.Label(
            "请输入您的昵称",
            style=Pack(font_size=14, color="#666", text_align=CENTER, padding_bottom=20)
        )
        
        self.nickname_input = toga.TextInput(
            placeholder="昵称（最多20个字符）",
            style=Pack(padding_bottom=15)
        )
        
        # 服务器地址输入
        server_row = toga.Box(style=Pack(direction=COLUMN, padding_bottom=15))
        
        host_label = toga.Label(
            "服务器地址:",
            style=Pack(font_size=12, padding_bottom=5)
        )
        
        self.host_input = toga.TextInput(
            value=self.config.get('connection', {}).get('server_host', '10.0.2.2'),
            placeholder="服务器IP"
        )
        
        port_label = toga.Label(
            "端口:",
            style=Pack(font_size=12, padding_bottom=5, padding_top=10)
        )
        
        self.port_input = toga.NumberInput(
            value=self.config.get('connection', {}).get('server_port', 30000),
            min_value=1,
            max_value=65535
        )
        
        server_row.add(host_label)
        server_row.add(self.host_input)
        server_row.add(port_label)
        server_row.add(self.port_input)
        
        # 登录按钮
        login_btn = toga.Button(
            "登录",
            on_press=self.do_login,
            style=Pack(
                background_color="#007bff", 
                color="white",
                padding=15,
                font_weight="bold"
            )
        )
        
        # 提示文字
        hint = toga.Label(
            "提示: 使用 @用户名 可以发送私聊消息",
            style=Pack(font_size=11, color="#999", text_align=CENTER, padding_top=20)
        )
        
        login_box.add(title)
        login_box.add(subtitle)
        login_box.add(self.nickname_input)
        login_box.add(server_row)
        login_box.add(login_btn)
        login_box.add(hint)
        
        # 创建登录窗口
        self.login_window = toga.Window(
            title="登录 - ChatOnline",
            size=(350, 500)
        )
        self.login_window.content = login_box
        self.login_window.show()
    
    def do_login(self, widget=None):
        """执行登录"""
        nickname = self.nickname_input.value.strip()
        
        # 验证昵称
        is_valid, error = validate_nickname(nickname, max_length=20)
        if not is_valid:
            self.show_info_dialog("错误", error)
            return
        
        self.nickname = nickname
        self.my_info_label.text = f"我: {nickname}"
        
        # 关闭登录窗口
        if hasattr(self, 'login_window'):
            self.login_window.close()
        
        # 连接服务器
        host = self.host_input.value.strip()
        port = int(self.port_input.value)
        
        self.connect_to_server(host, port)
    
    def connect_to_server(self, host, port):
        """连接服务器"""
        self.status_label.text = f"正在连接到 {host}:{port}..."
        
        # 创建 Socket 客户端
        self.socket_client = SocketClient(
            host=host,
            port=port,
            nickname=self.nickname,
            on_message=self.on_message_received,
            on_connected=self.on_connected,
            on_disconnected=self.on_disconnected,
            on_error=self.on_error,
            on_user_list=self.on_user_list_updated,
            on_user_join=self.on_user_joined,
            on_user_left=self.on_user_left
        )
        
        # 在后台线程中连接
        import threading
        threading.Thread(target=self.socket_client.connect, daemon=True).start()
    
    def on_connected(self):
        """连接成功回调"""
        self.status_label.text = "已连接"
        self.status_label.style.color = "#27ae60"
        self.add_system_message("[系统] 连接成功！")
    
    def on_disconnected(self):
        """断开连接回调"""
        self.status_label.text = "已断开"
        self.status_label.style.color = "#e74c3c"
        self.add_system_message("[系统] 与服务器断开连接")
    
    def on_error(self, error_msg):
        """错误回调"""
        self.status_label.text = f"错误: {error_msg}"
        self.status_label.style.color = "#e74c3c"
        self.add_system_message(f"[错误] {error_msg}")
        
        # 显示错误对话框
        self.show_error_dialog("连接错误", error_msg)
    
    def on_user_list_updated(self, users):
        """用户列表更新回调"""
        self.user_list = users
        
        # 更新正式昵称
        if users and not self.official_nickname:
            self.official_nickname = users[-1]
            self.my_info_label.text = f"我: {self.official_nickname}"
            self.main_window.title = f"ChatOnline - {self.official_nickname}"
        
        # 更新用户列表按钮
        self.users_tab_btn.text = f"用户({len(users)})"
        
        self.add_system_message(f"[系统] 在线用户: {', '.join(users)}")
    
    def on_user_joined(self, username):
        """用户加入回调"""
        if username not in self.user_list:
            self.user_list.append(username)
        self.users_tab_btn.text = f"用户({len(self.user_list)})"
        self.add_system_message(f"[系统] {username} 进入了聊天室")
    
    def on_user_left(self, username):
        """用户离开回调"""
        if username in self.user_list:
            self.user_list.remove(username)
        self.users_tab_btn.text = f"用户({len(self.user_list)})"
        self.add_system_message(f"[系统] {username} 离开了聊天室")
    
    def on_message_received(self, msg_type, sender, content, data):
        """收到消息回调"""
        timestamp = data.get('timestamp', datetime.now().strftime('%H:%M:%S'))
        
        # 系统消息
        if msg_type == 'system':
            self.add_system_message(f"[系统] {content}")
            return
        
        # 错误消息
        if msg_type == 'error':
            self.add_system_message(f"[错误] {content}")
            return
        
        # 检查是否为私聊
        is_private, target_user, actual_content = parse_private_message(content)
        
        if is_private and target_user and target_user != self.official_nickname:
            # 这是发给我的私聊，或者是别人发给我的
            if sender == self.official_nickname:
                # 我发给别人的
                self.add_private_message(sender, target_user, actual_content, timestamp, is_self=True)
            else:
                # 别人发给我的
                self.add_private_message(sender, sender, content, timestamp, is_self=False)
        elif is_private and target_user == self.official_nickname:
            # 我发的私聊
            self.add_private_message(sender, target_user, actual_content, timestamp, is_self=True)
        else:
            # 大厅消息
            is_self = (sender == self.official_nickname)
            self.add_hall_message(sender, content, timestamp, is_self)
    
    def add_system_message(self, text):
        """添加系统消息到当前显示"""
        self._add_message_box(text, "#7f8c8d", "#ecf0f1")
    
    def add_hall_message(self, sender, content, timestamp, is_self=False):
        """添加大厅消息"""
        self.hall_messages.append({
            'sender': sender,
            'content': content,
            'timestamp': timestamp,
            'is_self': is_self
        })
        
        # 如果当前在大厅，显示消息
        if self.current_tab == "hall":
            self._display_message(sender, content, timestamp, is_self)
        else:
            # 增加未读数
            self.unread_counts["hall"] = self.unread_counts.get("hall", 0) + 1
            self.update_tab_labels()
    
    def add_private_message(self, sender, target, content, timestamp, is_self=False):
        """添加私聊消息"""
        # 确定私聊对象
        other_user = target if is_self else sender
        session_key = f"private:{other_user}"
        
        # 创建私聊会话
        if session_key not in self.private_sessions:
            self.private_sessions[session_key] = {
                'username': other_user,
                'messages': []
            }
            self.unread_counts[session_key] = 0
        
        # 保存消息
        self.private_sessions[session_key]['messages'].append({
            'sender': sender,
            'content': content,
            'timestamp': timestamp,
            'is_self': is_self
        })
        
        # 如果当前在此私聊会话，显示消息
        if self.current_tab == session_key:
            self._display_message(sender, content, timestamp, is_self)
        else:
            # 增加未读数
            self.unread_counts[session_key] = self.unread_counts.get(session_key, 0) + 1
            self.update_tab_labels()
    
    def _display_message(self, sender, content, timestamp, is_self):
        """在界面上显示单条消息"""
        # 消息容器
        msg_box = toga.Box(
            style=Pack(
                direction=COLUMN,
                padding=5
            )
        )
        
        # 头部（发送者 + 时间）
        header_text = f"{timestamp} {sender}" if is_self else f"{sender} {timestamp}"
        header = toga.Label(
            header_text,
            style=Pack(
                font_size=10, 
                color="#7f8c8d"
            )
        )
        
        # 内容 - 使用不同颜色表示自己/他人
        bg_color = "#007bff" if is_self else "#ecf0f1"
        text_color = "white" if is_self else "#2c3e50"
        
        content_label = toga.Label(
            content,
            style=Pack(
                font_size=14,
                color=text_color,
                background_color=bg_color,
                padding=10
            )
        )
        
        msg_box.add(header)
        msg_box.add(content_label)
        
        self.messages_box.add(msg_box)
        
        # 尝试滚动到底部
        try:
            self.messages_container.scroll_to_bottom()
        except:
            pass
    
    def _add_message_box(self, text, text_color, bg_color):
        """添加简单消息框"""
        msg_box = toga.Box(
            style=Pack(
                direction=COLUMN,
                padding=5,
                alignment=CENTER
            )
        )
        
        label = toga.Label(
            text,
            style=Pack(
                font_size=12,
                color=text_color,
                text_align=CENTER,
                padding=5
            )
        )
        
        msg_box.add(label)
        self.messages_box.add(msg_box)
        
        self.messages_container.scroll_to_bottom()
    
    def switch_tab(self, tab_name):
        """切换标签/会话"""
        self.current_tab = tab_name
        
        # 清空消息显示区
        self.messages_box.children.clear()
        
        # 重置未读数
        if tab_name in self.unread_counts:
            self.unread_counts[tab_name] = 0
        
        # 更新标签样式
        if tab_name == "hall":
            self.hall_tab_btn.style.background_color = "#3498db"
            self.hall_tab_btn.style.color = "white"
            self.target_label.text = "发送到大厅"
            
            # 显示大厅消息
            for msg in self.hall_messages:
                self._display_message(
                    msg['sender'], 
                    msg['content'], 
                    msg['timestamp'], 
                    msg['is_self']
                )
        else:
            self.hall_tab_btn.style.background_color = "#bdc3c7"
            self.hall_tab_btn.style.color = "#2c3e50"
            
            # 私聊
            if tab_name.startswith("private:"):
                username = tab_name[8:]
                self.target_label.text = f"私信给: @{username}"
                
                # 显示私聊消息
                if tab_name in self.private_sessions:
                    for msg in self.private_sessions[tab_name]['messages']:
                        self._display_message(
                            msg['sender'],
                            msg['content'],
                            msg['timestamp'],
                            msg['is_self']
                        )
        
        self.update_tab_labels()
    
    def update_tab_labels(self):
        """更新标签显示"""
        # 大厅标签
        unread = self.unread_counts.get("hall", 0)
        self.hall_tab_btn.text = f"大厅 ({unread})" if unread > 0 else "大厅"
    
    def show_users_dialog(self):
        """显示用户列表对话框"""
        users_box = toga.Box(style=Pack(direction=COLUMN, padding=10))
        
        # 标题
        title = toga.Label(
            f"在线用户 ({len(self.user_list)})",
            style=Pack(font_size=16, font_weight="bold", padding_bottom=10)
        )
        users_box.add(title)
        
        # 用户列表
        for user in self.user_list:
            is_me = (user == self.official_nickname)
            user_row = toga.Box(
                style=Pack(
                    direction=ROW, 
                    padding=5,
                    background_color="#ecf0f1" if not is_me else "#d5f5e3"
                )
            )
            
            user_label = toga.Label(
                f"{user} {'(我)' if is_me else ''}",
                style=Pack(flex=1, font_size=14)
            )
            
            user_row.add(user_label)
            
            # 如果不是自己，添加私聊按钮
            if not is_me:
                chat_btn = toga.Button(
                    "私聊",
                    on_press=lambda w, u=user: self.start_private_chat(u),
                    style=Pack(width=60, background_color="#3498db", color="white")
                )
                user_row.add(chat_btn)
            
            users_box.add(user_row)
        
        # 关闭按钮
        close_btn = toga.Button(
            "关闭",
            on_press=lambda w: self.users_window.close(),
            style=Pack(padding=10, background_color="#95a5a6", color="white")
        )
        users_box.add(close_btn)
        
        self.users_window = toga.Window(
            title="在线用户",
            size=(300, 400)
        )
        self.users_window.content = users_box
        self.users_window.show()
    
    def start_private_chat(self, username):
        """开始私聊"""
        session_key = f"private:{username}"
        
        # 创建私聊会话
        if session_key not in self.private_sessions:
            self.private_sessions[session_key] = {
                'username': username,
                'messages': []
            }
            self.unread_counts[session_key] = 0
        
        # 关闭用户列表窗口
        if hasattr(self, 'users_window'):
            self.users_window.close()
        
        # 切换到私聊
        self.switch_tab(session_key)
    
    def send_message(self, widget=None):
        """发送消息"""
        content = self.message_input.value.strip()
        if not content:
            return
        
        if not self.socket_client or not self.socket_client.connected:
            self.add_system_message("[错误] 未连接到服务器")
            return
        
        # 检查消息长度
        max_len = self.config.get('messages', {}).get('max_input_length', 500)
        if len(content) > max_len:
            self.show_info_dialog("提示", f"消息过长，最多 {max_len} 个字符")
            return
        
        # 构造消息
        message_to_send = content
        
        # 如果是私聊会话，自动添加 @用户名 前缀
        if self.current_tab.startswith("private:"):
            target_user = self.current_tab[8:]
            
            # 检查用户是否在线
            if target_user not in self.user_list:
                self.add_system_message(f"[错误] 用户 {target_user} 已离线")
                return
            
            # 自动添加前缀
            if not content.startswith('@'):
                message_to_send = f"@{target_user} {content}"
        
        # 发送
        if self.socket_client.send_message(message_to_send):
            self.message_input.value = ""
    
    def show_info_dialog(self, title, message):
        """显示信息对话框"""
        try:
            self.main_window.info_dialog(title, message)
        except:
            pass
    
    def show_error_dialog(self, title, message):
        """显示错误对话框"""
        try:
            self.main_window.error_dialog(title, message)
        except:
            pass
    
    def on_exit(self):
        """应用退出时调用"""
        if self.socket_client:
            self.socket_client.disconnect()


def main():
    """应用入口点"""
    return ChatOnlineApp("ChatOnline", "com.chatonline.android")
