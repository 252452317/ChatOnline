"""
会话管理器
管理多个聊天会话（大厅、私聊）
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class ChatSession:
    """聊天会话"""
    session_id: str          # 唯一标识 (如 "hall" 或 "@username")
    session_name: str        # 显示名称 (如 "大厅" 或 "张三")
    session_type: str        # "hall" 或 "private"
    messages: List[dict] = field(default_factory=list)
    unread_count: int = 0
    
    def add_message(self, msg: dict):
        """添加消息"""
        self.messages.append(msg)
    
    def mark_as_read(self):
        """标记为已读"""
        self.unread_count = 0
    
    def increment_unread(self):
        """增加未读计数"""
        self.unread_count += 1


class SessionManager:
    """会话管理器"""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.sessions: Dict[str, ChatSession] = {}
        self.current_session_id: str = "hall"
        
        # 创建大厅会话
        self.sessions["hall"] = ChatSession("hall", "[大厅] 群聊大厅", "hall")
    
    def get_or_create_private_session(self, username: str) -> ChatSession:
        """获取或创建私聊会话"""
        session_id = f"@{username}"
        
        if session_id not in self.sessions:
            session = ChatSession(session_id, username, "private")
            self.sessions[session_id] = session
        
        return self.sessions[session_id]
    
    def get_session(self, session_id: str) -> Optional[ChatSession]:
        """获取会话"""
        return self.sessions.get(session_id)
    
    def close_private_session(self, session_id: str) -> bool:
        """关闭私聊会话"""
        if session_id == "hall" or session_id not in self.sessions:
            return False
        
        del self.sessions[session_id]
        return True
    
    def switch_session(self, session_id: str) -> Optional[ChatSession]:
        """切换会话"""
        if session_id not in self.sessions:
            return None
        
        self.current_session_id = session_id
        session = self.sessions[session_id]
        session.mark_as_read()
        
        return session
    
    def get_current_session(self) -> ChatSession:
        """获取当前会话"""
        return self.sessions.get(self.current_session_id, self.sessions["hall"])
    
    def add_message(self, session_id: str, sender: str, content: str, 
                    timestamp: str = None, is_self: bool = False) -> bool:
        """添加消息到会话"""
        session = self.sessions.get(session_id)
        if not session:
            return False
        
        if timestamp is None:
            timestamp = datetime.now().strftime("%H:%M:%S")
        
        msg = {
            'sender': sender,
            'content': content,
            'timestamp': timestamp,
            'is_self': is_self
        }
        
        session.add_message(msg)
        
        # 如果不是当前会话，增加未读
        if session_id != self.current_session_id:
            session.increment_unread()
        
        return True
    
    def get_private_sessions(self) -> List[ChatSession]:
        """获取所有私聊会话"""
        return [s for s in self.sessions.values() if s.session_type == "private"]
    
    def has_unread(self, session_id: str) -> bool:
        """检查会话是否有未读消息"""
        session = self.sessions.get(session_id)
        return session.unread_count > 0 if session else False
