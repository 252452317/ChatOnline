"""
客户端处理器
处理单个客户端的连接和消息
"""

import socket
import threading
from typing import Optional, Callable
from datetime import datetime

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.protocol import Protocol, MessageType
from core.logger import get_logger


class ClientHandler:
    """客户端处理器"""
    
    def __init__(self, sock: socket.socket, address: tuple, server):
        """
        初始化客户端处理器
        
        Args:
            sock: 客户端套接字
            address: 客户端地址
            server: 服务器实例
        """
        self.socket = sock
        self.address = address
        self.server = server
        self.nickname: Optional[str] = None
        self.connected = False
        self.logger = get_logger('ClientHandler')
        
        # 设置超时
        timeout = server.config.get('advanced', {}).get('socket_timeout', 0)
        if timeout > 0:
            self.socket.settimeout(timeout)
    
    def handle(self):
        """处理客户端连接"""
        self.connected = True
        
        try:
            # 接收昵称
            self._receive_nickname()
            
            if not self.nickname:
                return
            
            # 注册客户端
            if not self.server.register_client(self):
                self._send_error("注册失败，请重试")
                return
            
            self.logger.info(f"用户 {self.nickname} ({self.address[0]}:{self.address[1]}) 已连接")
            
            # 发送用户列表
            self._send_user_list()
            
            # 广播加入消息
            self.server.broadcast(
                Protocol.create_user_join_message(self.nickname),
                exclude=self
            )
            
            # 消息接收循环
            while self.connected:
                try:
                    data = self.socket.recv(
                        self.server.config.get('advanced', {}).get('recv_buffer_size', 4096)
                    )
                    if not data:
                        break
                    
                    self._handle_message(data)
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    self.logger.error(f"接收消息错误 ({self.nickname}): {e}")
                    break
                    
        except Exception as e:
            self.logger.error(f"处理客户端 {self.address} 时出错: {e}")
        finally:
            self.disconnect()
    
    def _receive_nickname(self):
        """接收并验证昵称"""
        try:
            # 接收原始数据
            data = self.socket.recv(2048)
            if not data:
                return
            
            # 尝试解析为新协议格式
            message = Protocol.decode(data)
            if message and message.get('type') == MessageType.NICKNAME.value:
                nickname = message.get('sender', '').strip()
            else:
                # 兼容旧版：直接解码为昵称
                nickname = data.decode('utf-8').strip()
            
            # 验证昵称
            if not nickname:
                self._send_error("昵称不能为空")
                return
            
            max_len = self.server.config.get('users', {}).get('max_nickname_length', 20)
            if len(nickname) > max_len:
                nickname = nickname[:max_len]
            
            # 检查重复
            if not self.server.config.get('users', {}).get('allow_duplicate_nickname', True):
                if self.server.is_nickname_taken(nickname):
                    self._send_error("昵称已被使用")
                    return
            
            self.nickname = nickname
            
        except Exception as e:
            self.logger.error(f"接收昵称失败: {e}")
    
    def _handle_message(self, data: bytes):
        """处理收到的消息"""
        message = Protocol.decode(data)
        if not message:
            return
        
        msg_type = message.get('type', 'chat')
        content = message.get('content', '')
        
        # 检查消息长度
        max_len = self.server.config.get('messages', {}).get('max_message_length', 2048)
        if len(content) > max_len:
            self._send_error(f"消息过长，最大长度: {max_len}")
            return
        
        # 记录聊天日志
        if msg_type in [MessageType.CHAT.value, MessageType.PRIVATE.value]:
            self.server.log_chat(self.nickname, content)
        
        # 处理心跳
        if msg_type == MessageType.HEARTBEAT.value:
            self.send(Protocol.create_heartbeat())
            return
        
        # 处理私聊
        if content.startswith('@'):
            self._handle_private_message(content)
            return
        
        # 广播普通消息
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        broadcast_msg = Protocol.encode(
            MessageType.CHAT,
            self.nickname,
            content,
            {"timestamp": timestamp}
        )
        self.server.broadcast(broadcast_msg, exclude=self)
        
        self.logger.debug(f"{self.nickname}: {content}")
    
    def _handle_private_message(self, content: str):
        """处理私聊消息"""
        # 解析 @用户名 消息内容
        parts = content[1:].split(' ', 1)
        if len(parts) < 1:
            return
        
        target_name = parts[0]
        actual_content = parts[1] if len(parts) > 1 else ""
        
        # 查找目标用户
        target = self.server.get_client_by_nickname(target_name)
        if target:
            # 发送给目标
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            private_msg = Protocol.encode(
                MessageType.PRIVATE,
                self.nickname,
                content,
                {"timestamp": timestamp, "recipient": target_name}
            )
            target.send(private_msg)
            
            # 也发送给自己（确认）
            self.send(private_msg)
            
            self.logger.debug(f"私聊 {self.nickname} -> {target_name}: {actual_content}")
        else:
            self._send_error(f"用户 {target_name} 不在线")
    
    def _send_user_list(self):
        """发送用户列表"""
        users = self.server.get_user_list()
        msg = Protocol.create_user_list_message(users)
        self.send(msg)
    
    def _send_error(self, error: str):
        """发送错误消息"""
        msg = Protocol.create_error_message(error)
        self.send(msg)
    
    def send(self, data: bytes) -> bool:
        """
        发送数据到客户端
        
        Args:
            data: 字节数据
            
        Returns:
            是否发送成功
        """
        try:
            self.socket.send(data)
            return True
        except Exception as e:
            self.logger.error(f"发送失败 ({self.nickname}): {e}")
            return False
    
    def disconnect(self):
        """断开连接"""
        if not self.connected:
            return
        
        self.connected = False
        
        # 注销客户端
        if self.nickname:
            self.server.unregister_client(self)
            
            # 广播离开消息
            self.server.broadcast(
                Protocol.create_user_leave_message(self.nickname),
                exclude=self
            )
            
            self.logger.info(f"用户 {self.nickname} 已断开连接")
        
        # 关闭套接字
        try:
            self.socket.close()
        except:
            pass
