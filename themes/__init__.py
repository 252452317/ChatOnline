"""
主题系统
提供多种界面主题
"""

from .default import DefaultTheme
from .dark import DarkTheme
from .light import LightTheme

THEMES = {
    'default': DefaultTheme,
    'dark': DarkTheme,
    'light': LightTheme,
}

def get_theme(name: str):
    """获取主题类"""
    return THEMES.get(name.lower(), DefaultTheme)

def get_available_themes():
    """获取可用主题列表"""
    return list(THEMES.keys())

__all__ = ['DefaultTheme', 'DarkTheme', 'LightTheme', 'get_theme', 'get_available_themes', 'THEMES']
