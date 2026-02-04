"""
DPI 自适应和字体缩放支持模块
提供跨平台的高 DPI 适配和控件自适应大小
"""

import sys
from typing import Optional

try:
    from PyQt6.QtWidgets import QApplication, QWidget
    from PyQt6.QtCore import Qt, QScreen
    from PyQt6.QtGui import QFont, QFontMetrics
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False


class DPIAdaptive:
    """DPI 自适应工具类"""
    
    _instance = None
    _initialized = False
    
    # 基准 DPI (96 DPI 是标准 Windows 100% 缩放)
    BASE_DPI = 96.0
    
    # 基准字体大小
    BASE_FONT_SIZE = 10
    
    # 当前缩放比例
    scale_factor = 1.0
    font_scale_factor = 1.0
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if DPIAdaptive._initialized:
            return
        DPIAdaptive._initialized = True
        self._update_scale_factor()
    
    def _update_scale_factor(self):
        """更新缩放比例"""
        if not PYQT_AVAILABLE:
            return
        
        app = QApplication.instance()
        if app is None:
            return
        
        # 获取主屏幕 DPI
        screen = app.primaryScreen()
        if screen:
            dpi = screen.logicalDotsPerInch()
            DPIAdaptive.scale_factor = dpi / self.BASE_DPI
            
            # 字体缩放比例（可以根据用户设置调整）
            DPIAdaptive.font_scale_factor = DPIAdaptive.scale_factor
    
    @classmethod
    def get_scale_factor(cls) -> float:
        """获取当前缩放比例"""
        if not cls._initialized:
            cls()
        return cls.scale_factor
    
    @classmethod
    def get_font_scale_factor(cls) -> float:
        """获取字体缩放比例"""
        if not cls._initialized:
            cls()
        return cls.font_scale_factor
    
    @classmethod
    def scale(cls, value: int) -> int:
        """
        根据 DPI 缩放数值
        
        Args:
            value: 基准数值（基于 96 DPI）
            
        Returns:
            缩放后的数值
        """
        return int(value * cls.get_scale_factor())
    
    @classmethod
    def scale_font(cls, size: int) -> int:
        """
        根据设置缩放字体大小
        
        Args:
            size: 基准字体大小
            
        Returns:
            缩放后的字体大小
        """
        return int(size * cls.get_font_scale_factor())
    
    @classmethod
    def set_font_scale(cls, scale: float):
        """设置字体缩放比例"""
        cls.font_scale_factor = scale


# 便捷函数
def dp(value: int) -> int:
    """
    密度无关像素 - 根据 DPI 自动缩放
    
    Args:
        value: 基准数值（基于 96 DPI 设计）
        
    Returns:
        缩放后的数值
    """
    return DPIAdaptive.scale(value)


def sp(value: int) -> int:
    """
    可缩放像素 - 字体大小专用
    
    Args:
        value: 基准字体大小
        
    Returns:
        缩放后的字体大小
    """
    return DPIAdaptive.scale_font(value)


def get_adaptive_stylesheet(base_font_size: int = 10) -> str:
    """
    获取自适应样式表
    
    Args:
        base_font_size: 基准字体大小
        
    Returns:
        自适应样式表字符串
    """
    scale = DPIAdaptive.get_scale_factor()
    font_scale = DPIAdaptive.get_font_scale_factor()
    
    # 计算自适应大小
    font_size = int(base_font_size * font_scale)
    small_font = max(9, font_size - 1)
    large_font = font_size + 2
    
    padding_small = int(4 * scale)
    padding_medium = int(8 * scale)
    padding_large = int(12 * scale)
    
    border_radius_small = int(4 * scale)
    border_radius_medium = int(8 * scale)
    border_radius_large = int(16 * scale)
    
    return f"""
        /* 全局字体设置 */
        QWidget {{
            font-size: {font_size}px;
        }}
        
        /* 小字体 */
        .small-text, QLabel[small="true"] {{
            font-size: {small_font}px;
        }}
        
        /* 大字体 */
        .large-text, QLabel[large="true"] {{
            font-size: {large_font}px;
        }}
        
        /* 按钮自适应 */
        QPushButton {{
            padding: {padding_medium}px {padding_large}px;
            border-radius: {border_radius_small}px;
            font-size: {font_size}px;
            min-height: {int(24 * scale)}px;
        }}
        
        /* 输入框自适应 */
        QLineEdit {{
            padding: {padding_medium}px;
            border-radius: {border_radius_small}px;
            font-size: {font_size}px;
            min-height: {int(20 * scale)}px;
        }}
        
        /* 组合框自适应 */
        QComboBox {{
            padding: {padding_medium}px;
            border-radius: {border_radius_small}px;
            font-size: {font_size}px;
            min-height: {int(24 * scale)}px;
        }}
        
        /* 文本编辑自适应 */
        QTextEdit {{
            padding: {padding_medium}px;
            border-radius: {border_radius_small}px;
            font-size: {font_size}px;
        }}
        
        /* 列表自适应 */
        QListWidget::item {{
            padding: {padding_medium}px;
            min-height: {int(28 * scale)}px;
        }}
        
        /* 标签页自适应 */
        QTabBar::tab {{
            padding: {padding_small}px {padding_medium}px;
            font-size: {font_size}px;
        }}
        
        /* 分组框自适应 */
        QGroupBox {{
            font-size: {font_size}px;
            padding-top: {padding_medium}px;
            margin-top: {padding_small}px;
        }}
        
        /* 复选框和单选按钮 */
        QCheckBox::indicator, QRadioButton::indicator {{
            width: {int(16 * scale)}px;
            height: {int(16 * scale)}px;
        }}
        
        /* 滚动条自适应 */
        QScrollBar:vertical {{
            width: {int(12 * scale)}px;
        }}
        QScrollBar:horizontal {{
            height: {int(12 * scale)}px;
        }}
        QScrollBar::handle {{
            min-height: {int(30 * scale)}px;
            border-radius: {int(6 * scale)}px;
        }}
    """


def setup_high_dpi():
    """设置高 DPI 支持（在创建 QApplication 前调用）"""
    if not PYQT_AVAILABLE:
        return
    
    # PyQt6 默认启用高 DPI 支持
    # 设置环境变量以确保最佳兼容性
    import os
    os.environ['QT_ENABLE_HIGHDPI_SCALING'] = '1'
    os.environ['QT_AUTO_SCREEN_SCALE_FACTOR'] = '1'
    os.environ['QT_SCALE_FACTOR'] = '1'


def apply_global_font(app: QApplication, font_family: str = 'Microsoft YaHei UI', 
                      base_size: int = 10):
    """
    应用全局字体
    
    Args:
        app: QApplication 实例
        font_family: 字体家族
        base_size: 基准字体大小
    """
    if not PYQT_AVAILABLE:
        return
    
    # 计算自适应字体大小
    font_size = DPIAdaptive.scale_font(base_size)
    font = QFont(font_family, font_size)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)


class AdaptiveSizeMixin:
    """自适应大小混入类 - 为 QWidget 提供自适应大小支持"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._base_sizes = {}
    
    def set_base_size(self, width: int, height: int):
        """设置基准大小（基于 96 DPI）"""
        self._base_sizes['width'] = width
        self._base_sizes['height'] = height
        self._apply_adaptive_size()
    
    def set_base_minimum_size(self, width: int, height: int):
        """设置基准最小大小"""
        self._base_sizes['min_width'] = width
        self._base_sizes['min_height'] = height
        self._apply_adaptive_size()
    
    def _apply_adaptive_size(self):
        """应用自适应大小"""
        if not self._base_sizes:
            return
        
        scale = DPIAdaptive.get_scale_factor()
        
        if 'min_width' in self._base_sizes and 'min_height' in self._base_sizes:
            min_w = int(self._base_sizes['min_width'] * scale)
            min_h = int(self._base_sizes['min_height'] * scale)
            self.setMinimumSize(min_w, min_h)
        
        if 'width' in self._base_sizes and 'height' in self._base_sizes:
            w = int(self._base_sizes['width'] * scale)
            h = int(self._base_sizes['height'] * scale)
            self.resize(w, h)


def get_screen_info() -> dict:
    """获取屏幕信息"""
    if not PYQT_AVAILABLE:
        return {}
    
    app = QApplication.instance()
    if app is None:
        return {}
    
    screen = app.primaryScreen()
    if screen is None:
        return {}
    
    return {
        'size': screen.size(),
        'geometry': screen.geometry(),
        'dpi': screen.logicalDotsPerInch(),
        'physical_dpi': screen.physicalDotsPerInch(),
        'scale_factor': DPIAdaptive.get_scale_factor(),
    }
