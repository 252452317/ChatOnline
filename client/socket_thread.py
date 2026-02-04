"""
Socket 通信线程
处理与服务器的通信
"""

import socket
from datetime import datetime
from typing import Optional

try:
    from PyQt6.QtCore import QThread, pyqtSignal
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    import threading
    # 创建假的信号类用于非PyQt环境
    class pyqtSignal:
        def __init__(self, *args):
            pass
        def emit(self, *args):
            pass
    
    class QThread:
        pass

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.protocol import Protocol, MessageType


class SocketThread(QThread if PYQT_AVAILABLE else threading.Thread):
    """Socket 通信线程"""
    
    # 信号定义
    message_received = pyqtSignal(str, str, str, dict)  # type, sender, content, data
    user_joined = pyqtSignal(str)  # username
    user_left = pyqtSignal(str)    # username
    user_list_updated = pyqtSignal(list)  # user list
    connected = pyqtSignal()
    disconnected = pyqtSignal()
    error_occurred = pyqtSignal(str)
    
    def __init__(self, host: str, port: int, nickname: str, parent=None):
        if PYQT_AVAILABLE:
            super().__init__(parent)
        else:
            super().__init__()
            self.daemon = True
        
        self.host = host
        self.port = port
        self.nickname = nickname
        self.socket: Optional[socket.socket] = None
        self.running = False
        self.official_nickname: Optional[str] = None
    
    def run(self):
        """线程主函数"""
        try:
            # 创建连接
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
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
                            self.official_nickname = users[-1]  # 最后一个通常是新加入的用户
                        self.user_list_updated.emit(users)
            except socket.timeout:
                pass
            
            self.connected.emit()
            
            # 消息接收循环
            while self.running:
                try:
                    data = self.socket.recv(4096)
                    if not data:
                        break
                    
                    self._handle_message(data)
                    
                except Exception as e:
                    if self.running:
                        self.error_occurred.emit(f"接收消息失败: {str(e)}")
                    break
                    
        except Exception as e:
            self.error_occurred.emit(f"连接失败: {str(e)}")
        finally:
            self.running = False
            self.disconnected.emit()
            self._close_socket()
    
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
            self.message_received.emit('system', sender, content, extra_data)
            
            # 解析用户进出
            if '进入了聊天室' in content:
                username = content.split(' 进入了聊天室')[0]
                self.user_joined.emit(username)
            elif '离开了聊天室' in content:
                username = content.split(' 离开了聊天室')[0]
                self.user_left.emit(username)
        
        # 处理用户列表
        elif msg_type == MessageType.USER_LIST.value:
            users = extra_data.get('users', [])
            self.user_list_updated.emit(users)
        
        # 处理私聊
        elif msg_type == MessageType.PRIVATE.value:
            self.message_received.emit('private', sender, content, extra_data)
        
        # 处理普通聊天
        elif msg_type == MessageType.CHAT.value:
            self.message_received.emit('chat', sender, content, extra_data)
        
        # 处理错误
        elif msg_type == MessageType.ERROR.value:
            self.message_received.emit('error', sender, content, extra_data)
    
    def send_message(self, content: str) -> bool:
        """
        发送消息
        
        Args:
            content: 消息内容
            
        Returns:
            是否发送成功
        """
        if not (self.socket and self.running):
            return False
        
        try:
            # 判断是否为私聊
            if content.startswith('@'):
                msg_type = MessageType.PRIVATE
            else:
                msg_type = MessageType.CHAT
            
            data = Protocol.encode(msg_type, self.official_nickname or self.nickname, content)
            self.socket.send(data)
            return True
            
        except Exception as e:
            self.error_occurred.emit(f"发送失败: {str(e)}")
            return False
    
    def send_heartbeat(self):
        """发送心跳"""
        if self.socket and self.running:
            try:
                self.socket.send(Protocol.create_heartbeat())
            except:
                pass
    
    def stop(self):
        """停止线程"""
        self.running = False
        self._close_socket()
        
        if PYQT_AVAILABLE:
            self.wait(1000)
    
    def _close_socket(self):
        """关闭套接字"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None
