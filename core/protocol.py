"""
通信协议定义
定义消息格式、消息类型和编解码方法
"""

import json
from enum import Enum, auto
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from datetime import datetime


class MessageType(Enum):
    """消息类型枚举"""
    CHAT = "chat"           # 普通聊天消息
    SYSTEM = "system"       # 系统消息
    PRIVATE = "private"     # 私聊消息
    USER_JOIN = "user_join" # 用户加入
    USER_LEAVE = "user_leave" # 用户离开
    USER_LIST = "user_list" # 用户列表
    HEARTBEAT = "heartbeat" # 心跳
    ERROR = "error"         # 错误消息
    AUTH = "auth"           # 认证消息
    NICKNAME = "nickname"   # 昵称消息


@dataclass
class ChatMessage:
    """聊天消息数据类"""
    sender: str
    content: str
    timestamp: str
    msg_type: str = "chat"
    recipient: Optional[str] = None
    is_self: bool = False
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ChatMessage':
        """从字典创建消息对象"""
        return cls(
            sender=data.get('sender', ''),
            content=data.get('content', ''),
            timestamp=data.get('timestamp', ''),
            msg_type=data.get('msg_type', 'chat'),
            recipient=data.get('recipient'),
            is_self=data.get('is_self', False)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def format_display(self, show_timestamp: bool = True, timestamp_format: str = "%H:%M:%S") -> str:
        """格式化为显示文本"""
        if show_timestamp:
            return f"[{self.timestamp}] {self.sender}: {self.content}"
        return f"{self.sender}: {self.content}"


class Protocol:
    """
    通信协议类
    处理消息的编码和解码
    
    消息格式:
    {
        "type": "chat|system|private|...",
        "sender": "用户名",
        "content": "消息内容",
        "timestamp": "2024-01-01 12:00:00",
        "data": {}  # 额外数据
    }
    """
    
    ENCODING = 'utf-8'
    
    @staticmethod
    def encode(msg_type: MessageType, sender: str = "", content: str = "", 
               data: Dict = None) -> bytes:
        """
        编码消息
        
        Args:
            msg_type: 消息类型
            sender: 发送者
            content: 消息内容
            data: 额外数据
            
        Returns:
            编码后的字节
        """
        message = {
            "type": msg_type.value,
            "sender": sender,
            "content": content,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": data or {}
        }
        return json.dumps(message, ensure_ascii=False).encode(Protocol.ENCODING)
    
    @staticmethod
    def decode(data: bytes) -> Optional[Dict[str, Any]]:
        """
        解码消息
        
        Args:
            data: 字节数据
            
        Returns:
            解码后的字典，失败返回 None
        """
        try:
            return json.loads(data.decode(Protocol.ENCODING))
        except (json.JSONDecodeError, UnicodeDecodeError):
            # 兼容旧版纯文本消息
            try:
                text = data.decode(Protocol.ENCODING)
                return {
                    "type": "chat",
                    "sender": "",
                    "content": text,
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "data": {}
                }
            except:
                return None
    
    @staticmethod
    def create_system_message(content: str) -> bytes:
        """创建系统消息"""
        return Protocol.encode(MessageType.SYSTEM, "系统", content)
    
    @staticmethod
    def create_chat_message(sender: str, content: str) -> bytes:
        """创建聊天消息"""
        return Protocol.encode(MessageType.CHAT, sender, content)
    
    @staticmethod
    def create_private_message(sender: str, recipient: str, content: str) -> bytes:
        """创建私聊消息"""
        return Protocol.encode(
            MessageType.PRIVATE, 
            sender, 
            content,
            {"recipient": recipient}
        )
    
    @staticmethod
    def create_user_join_message(username: str) -> bytes:
        """创建用户加入消息"""
        return Protocol.encode(MessageType.USER_JOIN, "系统", f"{username} 进入了聊天室")
    
    @staticmethod
    def create_user_leave_message(username: str) -> bytes:
        """创建用户离开消息"""
        return Protocol.encode(MessageType.USER_LEAVE, "系统", f"{username} 离开了聊天室")
    
    @staticmethod
    def create_user_list_message(users: list) -> bytes:
        """创建用户列表消息"""
        return Protocol.encode(
            MessageType.USER_LIST, 
            "系统", 
            f"在线用户: {', '.join(users)}",
            {"users": users}
        )
    
    @staticmethod
    def create_heartbeat() -> bytes:
        """创建心跳消息"""
        return Protocol.encode(MessageType.HEARTBEAT, "", "ping")
    
    @staticmethod
    def create_error_message(error: str) -> bytes:
        """创建错误消息"""
        return Protocol.encode(MessageType.ERROR, "系统", error)
    
    @staticmethod
    def create_nickname_message(nickname: str) -> bytes:
        """创建昵称消息（登录时发送）"""
        return Protocol.encode(MessageType.NICKNAME, nickname, "")


# 便捷函数
def encode_message(msg_type: str, sender: str, content: str, **kwargs) -> bytes:
    """便捷编码函数"""
    try:
        message_type = MessageType(msg_type)
    except ValueError:
        message_type = MessageType.CHAT
    return Protocol.encode(message_type, sender, content, kwargs)


def decode_message(data: bytes) -> Optional[Dict[str, Any]]:
    """便捷解码函数"""
    return Protocol.decode(data)
