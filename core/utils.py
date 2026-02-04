"""
工具函数
提供各种通用的辅助函数
"""

import re
import html
from datetime import datetime
from typing import Optional, Tuple


def escape_html(text: str) -> str:
    """
    转义 HTML 特殊字符
    
    Args:
        text: 原始文本
        
    Returns:
        转义后的文本
    """
    if not text:
        return ""
    return html.escape(text, quote=True)


def unescape_html(text: str) -> str:
    """
    反转义 HTML 实体
    
    Args:
        text: 转义后的文本
        
    Returns:
        原始文本
    """
    if not text:
        return ""
    return html.unescape(text)


def format_timestamp(timestamp: Optional[datetime] = None, 
                     format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    格式化时间戳
    
    Args:
        timestamp: 时间对象，None 使用当前时间
        format_str: 时间格式字符串
        
    Returns:
        格式化后的时间字符串
    """
    if timestamp is None:
        timestamp = datetime.now()
    return timestamp.strftime(format_str)


def validate_nickname(nickname: str, 
                      min_length: int = 1, 
                      max_length: int = 20) -> Tuple[bool, str]:
    """
    验证昵称是否合法
    
    Args:
        nickname: 昵称
        min_length: 最小长度
        max_length: 最大长度
        
    Returns:
        (是否合法, 错误信息)
    """
    if not nickname:
        return False, "昵称不能为空"
    
    if len(nickname) < min_length:
        return False, f"昵称长度不能少于 {min_length} 个字符"
    
    if len(nickname) > max_length:
        return False, f"昵称长度不能超过 {max_length} 个字符"
    
    # 检查非法字符
    if re.search(r'[<>"\'&]', nickname):
        return False, "昵称包含非法字符"
    
    # 检查是否为纯空格
    if nickname.strip() == "":
        return False, "昵称不能仅包含空格"
    
    return True, ""


def parse_private_message(content: str) -> Tuple[bool, str, str]:
    """
    解析私聊消息
    
    Args:
        content: 消息内容
        
    Returns:
        (是否为私聊, 目标用户, 实际内容)
    """
    if content.startswith('@'):
        parts = content[1:].split(' ', 1)
        if len(parts) >= 1:
            target = parts[0]
            actual_content = parts[1] if len(parts) > 1 else ""
            return True, target, actual_content
    return False, "", content


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """
    截断文本
    
    Args:
        text: 原始文本
        max_length: 最大长度
        suffix: 后缀
        
    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小
    
    Args:
        size_bytes: 字节数
        
    Returns:
        格式化后的文件大小字符串
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def safe_filename(filename: str) -> str:
    """
    生成安全的文件名
    
    Args:
        filename: 原始文件名
        
    Returns:
        安全的文件名
    """
    # 移除非法字符
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # 移除控制字符
    filename = re.sub(r'[\x00-\x1f\x7f]', '', filename)
    # 限制长度
    if len(filename) > 255:
        name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
        filename = name[:255-len(ext)-1] + '.' + ext if ext else name[:255]
    return filename


def is_valid_ip(ip: str) -> bool:
    """
    验证 IP 地址是否合法
    
    Args:
        ip: IP 地址字符串
        
    Returns:
        是否合法
    """
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$|^([0-9a-fA-F:]+)$'
    if not re.match(pattern, ip):
        return False
    
    # IPv4 验证
    if '.' in ip:
        parts = ip.split('.')
        for part in parts:
            num = int(part)
            if num < 0 or num > 255:
                return False
    
    return True


def is_valid_port(port: int) -> bool:
    """
    验证端口号是否合法
    
    Args:
        port: 端口号
        
    Returns:
        是否合法
    """
    return isinstance(port, int) and 1 <= port <= 65535


def get_unique_nickname(nickname: str, existing_names: list) -> str:
    """
    获取唯一的昵称（自动添加序号）
    
    Args:
        nickname: 原始昵称
        existing_names: 已存在的昵称列表
        
    Returns:
        唯一的昵称
    """
    if nickname not in existing_names:
        return nickname
    
    i = 1
    while True:
        new_name = f"{nickname}_{i}"
        if new_name not in existing_names:
            return new_name
        i += 1


class CircularBuffer:
    """循环缓冲区 - 用于消息历史"""
    
    def __init__(self, max_size: int = 1000):
        self.max_size = max_size
        self.buffer = []
        self.index = 0
    
    def append(self, item):
        """添加元素"""
        if len(self.buffer) < self.max_size:
            self.buffer.append(item)
        else:
            self.buffer[self.index] = item
            self.index = (self.index + 1) % self.max_size
    
    def get_all(self):
        """获取所有元素（按时间顺序）"""
        if len(self.buffer) < self.max_size:
            return self.buffer[:]
        return self.buffer[self.index:] + self.buffer[:self.index]
    
    def clear(self):
        """清空缓冲区"""
        self.buffer = []
        self.index = 0
    
    def __len__(self):
        return len(self.buffer)
