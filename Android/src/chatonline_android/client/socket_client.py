"""
Socket 客户端模块
处理与服务器的通信，适配移动设备
"""

import socket
import threading
import time
from datetime import datetime
from typing import Optional, Callable, List

from ..core.protocol import Protocol, MessageType


class SocketClient:
    """
    Socket 客户端
    
    使用回调函数替代 PyQt 信号，适配 Toga 的事件循环
    """
    
    def __init__(self, 
                 host: str, 
                 port: int, 
                 nickname: str,
                 on_message: Callable = None,
                 on_connected: Callable = None,
                 on_disconnected: Callable = None,
                 on_error: Callable = None,
                 on_user_list: Callable = None,
                 on_user_join: Callable = None,
                 on_user_left: Callable = None):
        """
        初始化 Socket 客户端
        
        Args:
            host: 服务器地址
            port: 服务器端口
            nickname: 用户昵称
            on_message: 消息接收回调 (msg_type, sender, content, data)
            on_connected: 连接成功回调 ()
            on_disconnected: 断开连接回调 ()
            on_error: 错误回调 (error_msg)
            on_user_list: 用户列表更新回调 (user_list)
            on_user_join: 用户加入回调 (username)
            on_user_left: 用户离开回调 (username)
        """
        self.host = host
        self.port = port
        self.nickname = nickname
        self.official_nickname: Optional[str] = None
        
        # 回调函数
        self.on_message = on_message
        self.on_connected = on_connected
        self.on_disconnected = on_disconnected
        self.on_error = on_error
        self.on_user_list = on_user_list
        self.on_user_join = on_user_join
        self.on_user_left = on_user_left
        
        # Socket 和状态
        self.socket: Optional[socket.socket] = None
        self.connected = False
        self.running = False
        self._receive_thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
    
    def connect(self):
        """
        连接到服务器
        在后台线程中运行
        """
        try:
            # 创建 socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(10)  # 10秒连接超时
            
            # 连接服务器
            self.socket.connect((self.host, self.port))
            self.socket.settimeout(None)  # 清除超时
            
            # 发送昵称
            self.socket.send(Protocol.create_nickname_message(self.nickname))
            
            self.running = True
            
            # 接收初始数据（用户列表）
            try:
                self.socket.settimeout(5.0)
                data = self.socket.recv(4096)
                self.socket.settimeout(None)
                
                if data:
                    message = Protocol.decode(data)
                    if message and message.get('type') == MessageType.USER_LIST.value:
                        users = message.get('data', {}).get('users', [])
                        if users:
                            self.official_nickname = users[-1]
                        if self.on_user_list:
                            self.on_user_list(users)
            except socket.timeout:
                pass
            
            self.connected = True
            
            # 触发连接成功回调
            if self.on_connected:
                self.on_connected()
            
            # 启动接收线程
            self._receive_thread = threading.Thread(target=self._receive_loop, daemon=True)
            self._receive_thread.start()
            
        except Exception as e:
            error_msg = str(e)
            if self.on_error:
                self.on_error(f"连接失败: {error_msg}")
    
    def _receive_loop(self):
        """消息接收循环"""
        while self.running and self.connected:
            try:
                data = self.socket.recv(4096)
                if not data:
                    break
                
                self._handle_message(data)
                
            except ConnectionResetError:
                break
            except ConnectionAbortedError:
                break
            except OSError:
                break
            except Exception as e:
                if self.running:
                    if self.on_error:
                        self.on_error(f"接收消息失败: {str(e)}")
                break
        
        # 连接断开
        self._cleanup()
        
        if self.on_disconnected:
            self.on_disconnected()
    
    def _handle_message(self, data: bytes):
        """处理收到的消息"""
        message = Protocol.decode(data)
        if not message:
            return
        
        msg_type = message.get('type', 'chat')
        sender = message.get('sender', '')
        content = message.get('content', '')
        extra_data = message.get('data', {})
        
        # 添加时间戳
        timestamp = extra_data.get('timestamp') or datetime.now().strftime("%H:%M:%S")
        extra_data['timestamp'] = timestamp
        
        # 处理系统消息
        if msg_type == MessageType.SYSTEM.value:
            if self.on_message:
                self.on_message('system', sender, content, extra_data)
            
            # 解析用户进出
            if '进入了聊天室' in content:
                username = content.split(' 进入了聊天室')[0]
                if self.on_user_join:
                    self.on_user_join(username)
            elif '离开了聊天室' in content:
                username = content.split(' 离开了聊天室')[0]
                if self.on_user_left:
                    self.on_user_left(username)
        
        # 处理用户列表
        elif msg_type == MessageType.USER_LIST.value:
            users = extra_data.get('users', [])
            if self.on_user_list:
                self.on_user_list(users)
        
        # 处理私聊
        elif msg_type == MessageType.PRIVATE.value:
            if self.on_message:
                self.on_message('private', sender, content, extra_data)
        
        # 处理普通聊天
        elif msg_type == MessageType.CHAT.value:
            if self.on_message:
                self.on_message('chat', sender, content, extra_data)
        
        # 处理错误
        elif msg_type == MessageType.ERROR.value:
            if self.on_message:
                self.on_message('error', sender, content, extra_data)
    
    def send_message(self, content: str) -> bool:
        """
        发送消息
        
        Args:
            content: 消息内容
            
        Returns:
            是否发送成功
        """
        if not (self.socket and self.connected):
            return False
        
        try:
            with self._lock:
                # 判断是否为私聊
                if content.startswith('@'):
                    msg_type = MessageType.PRIVATE
                else:
                    msg_type = MessageType.CHAT
                
                data = Protocol.encode(
                    msg_type, 
                    self.official_nickname or self.nickname, 
                    content
                )
                self.socket.send(data)
            return True
            
        except Exception as e:
            if self.on_error:
                self.on_error(f"发送失败: {str(e)}")
            return False
    
    def send_heartbeat(self):
        """发送心跳"""
        if self.socket and self.connected:
            try:
                with self._lock:
                    self.socket.send(Protocol.create_heartbeat())
            except:
                pass
    
    def disconnect(self):
        """断开连接"""
        self.running = False
        self._cleanup()
    
    def _cleanup(self):
        """清理资源"""
        self.connected = False
        
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
        
        # 等待接收线程结束
        if self._receive_thread and self._receive_thread.is_alive():
            self._receive_thread.join(timeout=2)
    
    def is_connected(self) -> bool:
        """检查是否已连接"""
        return self.connected and self.socket is not None
