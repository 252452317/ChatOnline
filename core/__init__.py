"""
核心模块
包含协议定义、日志系统、工具函数等
"""

from .protocol import Protocol, MessageType, ChatMessage
from .logger import get_logger, setup_logging
from .utils import escape_html, format_timestamp, validate_nickname
from .touch_support import TouchSupport, apply_touch_support, setup_touch_stylesheet
from .dpi_adaptive import (
    DPIAdaptive, dp, sp, get_adaptive_stylesheet,
    setup_high_dpi, apply_global_font, get_screen_info
)

__all__ = [
    'Protocol', 'MessageType', 'ChatMessage',
    'get_logger', 'setup_logging',
    'escape_html', 'format_timestamp', 'validate_nickname',
    'TouchSupport', 'apply_touch_support', 'setup_touch_stylesheet',
    'DPIAdaptive', 'dp', 'sp', 'get_adaptive_stylesheet',
    'setup_high_dpi', 'apply_global_font', 'get_screen_info'
]
