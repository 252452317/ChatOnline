"""
日志系统
提供统一的日志记录功能
"""

import os
import sys
import logging
import logging.handlers
from pathlib import Path
from datetime import datetime
from typing import Optional


class ColoredFormatter(logging.Formatter):
    """带颜色的日志格式化器"""
    
    # ANSI 颜色代码
    COLORS = {
        'DEBUG': '\033[36m',      # 青色
        'INFO': '\033[32m',       # 绿色
        'WARNING': '\033[33m',    # 黄色
        'ERROR': '\033[31m',      # 红色
        'CRITICAL': '\033[35m',   # 紫色
        'RESET': '\033[0m'        # 重置
    }
    
    def format(self, record):
        # 保存原始级别名称
        levelname = record.levelname
        
        # 添加颜色
        if hasattr(sys.stderr, 'isatty') and sys.stderr.isatty():
            color = self.COLORS.get(levelname, self.COLORS['RESET'])
            record.levelname = f"{color}{levelname}{self.COLORS['RESET']}"
        
        result = super().format(record)
        record.levelname = levelname  # 恢复原始级别名称
        return result


class ChatLogger:
    """聊天日志记录器"""
    
    def __init__(self, log_file: str = None):
        self.log_file = log_file
        self.enabled = log_file is not None
    
    def log(self, timestamp: str, sender: str, content: str):
        """记录聊天消息"""
        if not self.enabled:
            return
        
        try:
            # 确保目录存在
            Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"{timestamp}  {sender}: {content}\n")
        except Exception as e:
            print(f"记录聊天日志失败: {e}")
    
    def log_system(self, timestamp: str, content: str):
        """记录系统消息"""
        if not self.enabled:
            return
        
        try:
            Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"{timestamp}  [系统] {content}\n")
        except Exception as e:
            print(f"记录系统日志失败: {e}")
    
    def log_server_start(self, host: str, port: int):
        """记录服务器启动"""
        if not self.enabled:
            return
        
        try:
            Path(self.log_file).parent.mkdir(parents=True, exist_ok=True)
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"\n{'='*50}\n")
                f.write(f"服务器启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"监听地址: {host}:{port}\n")
                f.write(f"{'='*50}\n\n")
        except Exception as e:
            print(f"记录服务器启动日志失败: {e}")


def setup_logging(
    level: str = "INFO",
    log_file: Optional[str] = None,
    console_output: bool = True,
    format_string: Optional[str] = None
) -> logging.Logger:
    """
    设置日志系统
    
    Args:
        level: 日志级别
        log_file: 日志文件路径
        console_output: 是否输出到控制台
        format_string: 日志格式
        
    Returns:
        配置好的 Logger
    """
    if format_string is None:
        format_string = "%(asctime)s [%(levelname)s] %(message)s"
    
    # 获取或创建 logger
    logger = logging.getLogger("ChatOnline")
    logger.setLevel(getattr(logging, level.upper()))
    logger.handlers = []  # 清除已有处理器
    
    # 创建格式化器
    formatter = ColoredFormatter(format_string, datefmt="%Y-%m-%d %H:%M:%S")
    
    # 控制台处理器
    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
    
    # 文件处理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # 使用 RotatingFileHandler，最大 10MB，保留 5 个备份
        file_handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: Optional[str] = None) -> logging.Logger:
    """
    获取 Logger 实例
    
    Args:
        name: Logger 名称，None 返回根 Logger
        
    Returns:
        Logger 实例
    """
    if name:
        return logging.getLogger(f"ChatOnline.{name}")
    return logging.getLogger("ChatOnline")
