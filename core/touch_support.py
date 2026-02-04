"""
触摸支持模块
为 PyQt6 组件提供触摸优化
"""

from typing import Optional

try:
    from PyQt6.QtWidgets import (
        QWidget, QScrollArea, QListWidget, QAbstractItemView,
        QScroller, QScrollerProperties
    )
    from PyQt6.QtCore import Qt, QEvent, QObject
    from PyQt6.QtGui import QTouchEvent
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False


class TouchSupport:
    """触摸支持工具类"""
    
    @staticmethod
    def enable_touch(widget: QWidget) -> None:
        """为组件启用触摸支持"""
        if not PYQT_AVAILABLE:
            return
        
        # 启用触摸事件
        widget.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, True)
        
        # 对于可滚动区域，启用触摸滚动
        if isinstance(widget, QScrollArea):
            TouchSupport._setup_scroll_area(widget)
        
        # 对于列表组件，启用触摸选择和滚动
        if isinstance(widget, QListWidget):
            TouchSupport._setup_list_widget(widget)
    
    @staticmethod
    def _setup_scroll_area(scroll_area: QScrollArea) -> None:
        """配置滚动区域的触摸支持"""
        if not PYQT_AVAILABLE:
            return
        
        # 确保滚动条总是显示（便于触摸拖动）
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # 启用触摸滚动（如果 QScroller 可用）
        try:
            QScroller.grabGesture(scroll_area.viewport(), QScroller.ScrollerGestureType.TouchGesture)
            
            # 配置滚动属性
            scroller = QScroller.scroller(scroll_area.viewport())
            props = QScrollerProperties()
            
            # 设置拖动速度
            props.setScrollMetric(QScrollerProperties.ScrollMetric.DragVelocitySmoothingFactor, 0.6)
            props.setScrollMetric(QScrollerProperties.ScrollMetric.MinimumVelocity, 0.0)
            props.setScrollMetric(QScrollerProperties.ScrollMetric.MaximumVelocity, 0.5)
            props.setScrollMetric(QScrollerProperties.ScrollMetric.AcceleratingFlickMaximumTime, 0.4)
            props.setScrollMetric(QScrollerProperties.ScrollMetric.AcceleratingFlickSpeedupFactor, 1.2)
            
            # 设置过冲效果（弹性滚动）
            props.setScrollMetric(QScrollerProperties.ScrollMetric.OvershootDragDistanceFactor, 0.5)
            props.setScrollMetric(QScrollerProperties.ScrollMetric.OvershootScrollDistanceFactor, 0.5)
            props.setScrollMetric(QScrollerProperties.ScrollMetric.OvershootScrollTime, 0.4)
            
            scroller.setScrollerProperties(props)
        except Exception:
            # QScroller 可能不可用，忽略错误
            pass
    
    @staticmethod
    def _setup_list_widget(list_widget: QListWidget) -> None:
        """配置列表组件的触摸支持"""
        if not PYQT_AVAILABLE:
            return
        
        # 启用触摸选择模式
        list_widget.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        
        # 设置滚动模式为按像素滚动（更平滑）
        list_widget.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        list_widget.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        
        # 启用触摸滚动
        try:
            QScroller.grabGesture(list_widget.viewport(), QScroller.ScrollerGestureType.TouchGesture)
        except Exception:
            pass
    
    @staticmethod
    def enable_global_touch(app) -> None:
        """为整个应用启用全局触摸支持"""
        if not PYQT_AVAILABLE:
            return
        
        # 设置应用级别的触摸属性
        try:
            # 启用触摸事件处理
            app.setAttribute(Qt.ApplicationAttribute.AA_SynthesizeTouchForUnhandledMouseEvents, True)
            app.setAttribute(Qt.ApplicationAttribute.AA_SynthesizeMouseForUnhandledTouchEvents, True)
        except Exception:
            pass


class TouchScrollArea(QScrollArea):
    """支持触摸的滚动区域"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        TouchSupport.enable_touch(self)


def apply_touch_support(widget: QWidget) -> None:
    """
    为组件应用触摸支持
    
    Args:
        widget: 要启用触摸的组件
    """
    TouchSupport.enable_touch(widget)


def setup_touch_stylesheet() -> str:
    """
    获取触摸优化的样式表
    
    Returns:
        样式表字符串，优化触摸体验
    """
    return """
        /* 滚动条样式 - 适合触摸 */
        QScrollBar:vertical {
            background: #f1f1f1;
            width: 12px;
            margin: 0px;
            border-radius: 6px;
        }
        QScrollBar::handle:vertical {
            background: #c1c1c1;
            min-height: 40px;
            border-radius: 6px;
            margin: 2px;
        }
        QScrollBar::handle:vertical:hover {
            background: #a1a1a1;
        }
        QScrollBar::handle:vertical:pressed {
            background: #808080;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
            background: none;
        }
        
        QScrollBar:horizontal {
            background: #f1f1f1;
            height: 12px;
            margin: 0px;
            border-radius: 6px;
        }
        QScrollBar::handle:horizontal {
            background: #c1c1c1;
            min-width: 40px;
            border-radius: 6px;
            margin: 2px;
        }
        QScrollBar::handle:horizontal:hover {
            background: #a1a1a1;
        }
        QScrollBar::handle:horizontal:pressed {
            background: #808080;
        }
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            width: 0px;
        }
        QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
            background: none;
        }
        
        /* 列表项触摸优化 */
        QListWidget::item {
            min-height: 30px;
        }
        
        /* 按钮触摸反馈 */
        QPushButton {
            padding: 8px 16px;
        }
        
        /* 输入框触摸优化 */
        QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
            padding: 8px;
            min-height: 20px;
        }
        
        /* 文本编辑区触摸优化 */
        QTextEdit {
            padding: 8px;
        }
        
        /* 复选框和单选框触摸优化 */
        QCheckBox::indicator, QRadioButton::indicator {
            width: 18px;
            height: 18px;
        }
    """
