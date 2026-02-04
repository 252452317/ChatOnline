"""
配置编辑器 GUI
提供友好的图形界面来编辑配置文件
"""

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QPushButton, QLineEdit, QSpinBox, QDoubleSpinBox,
        QCheckBox, QComboBox, QTextEdit, QTabWidget, QScrollArea,
        QGroupBox, QMessageBox, QFileDialog, QSplitter, QTreeWidget,
        QTreeWidgetItem, QDialog, QDialogButtonBox, QFormLayout,
        QToolBar, QStatusBar, QMenuBar, QMenu, QFrame
    )
    from PyQt6.QtCore import Qt, QSettings, QSize
    from PyQt6.QtGui import QAction, QFont, QIcon, QKeySequence
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    print("PyQt6 未安装，配置编辑器需要 PyQt6")

from core.touch_support import apply_touch_support, setup_touch_stylesheet
from .config_manager import ConfigManager, get_config_manager


# 配置项中文翻译映射
CONFIG_TRANSLATIONS = {
    # 服务器配置
    'server': '服务器设置',
    'host': '监听地址',
    'port': '监听端口',
    'max_connections': '最大连接数',
    'backlog': '连接队列长度',
    'reuse_address': '地址复用',
    
    # 日志配置
    'logging': '日志设置',
    'level': '日志级别',
    'log_file': '日志文件路径',
    'console_output': '控制台输出',
    'format': '日志格式',
    'record_chat_history': '记录聊天记录',
    'chat_history_file': '聊天记录文件',
    
    # 用户配置
    'users': '用户设置',
    'max_nickname_length': '最大昵称长度',
    'min_nickname_length': '最小昵称长度',
    'allow_duplicate_nickname': '允许重复昵称',
    'enable_auth': '启用认证',
    
    # 消息配置
    'messages': '消息设置',
    'max_message_length': '最大消息长度',
    'filter_sensitive_words': '过滤敏感词',
    'sensitive_words': '敏感词列表',
    'enable_broadcast': '启用广播',
    'max_input_length': '最大输入长度',
    'enter_to_send': '回车发送',
    'shift_enter_to_newline': 'Shift+Enter换行',
    'show_system_messages': '显示系统消息',
    'notification_sound': '通知声音',
    
    # 高级配置
    'advanced': '高级设置',
    'recv_buffer_size': '接收缓冲区大小',
    'socket_timeout': '套接字超时',
    'enable_heartbeat': '启用心跳',
    'heartbeat_interval': '心跳间隔',
    'high_dpi_scaling': '高DPI缩放',
    'message_buffer_size': '消息缓冲区大小',
    'debug_mode': '调试模式',
    
    # 连接配置
    'connection': '连接设置',
    'server_host': '服务器地址',
    'server_port': '服务器端口',
    'connect_timeout': '连接超时',
    'auto_reconnect': '自动重连',
    'reconnect_interval': '重连间隔',
    
    # UI配置
    'ui': '界面设置',
    'window_title': '窗口标题',
    'window_width': '窗口宽度',
    'window_height': '窗口高度',
    'min_window_width': '最小窗口宽度',
    'min_window_height': '最小窗口高度',
    'sidebar_width': '侧边栏宽度',
    'theme': '主题',
    'font_family': '字体',
    'font_size': '字体大小',
    'show_timestamp': '显示时间戳',
    'timestamp_format': '时间格式',
    
    # 用户配置（客户端）
    'user': '用户设置',
    'default_nickname': '默认昵称',
    'max_history_nicknames': '最大历史昵称数',
    'remember_login': '记住登录',
    
    # 私聊配置
    'private_chat': '私聊设置',
    'double_click_to_chat': '双击开始私聊',
    'show_private_notification': '显示私聊通知',
}


def get_translated_label(key: str) -> str:
    """
    获取带翻译的显示标签
    
    Args:
        key: 原始键名
        
    Returns:
        格式: 中文名称 <span style='color: gray;'>(key)</span>
    """
    chinese = CONFIG_TRANSLATIONS.get(key, key)
    if chinese != key:
        return f"{chinese} <span style='color: gray; font-size: 11px;'>({key})</span>"
    return key


class ConfigValueWidget(QWidget):
    """配置值编辑器组件"""
    
    def __init__(self, key: str, value: Any, parent=None):
        super().__init__(parent)
        self.key = key
        self.original_value = value
        self.setup_ui(value)
    
    def setup_ui(self, value: Any):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 2, 5, 2)
        
        # 键名标签（带中文翻译）
        translated_label = get_translated_label(self.key)
        key_label = QLabel(f"<b>{translated_label}</b>")
        key_label.setFixedWidth(250)
        key_label.setToolTip(f"配置项: {self.key}")
        key_label.setWordWrap(True)
        layout.addWidget(key_label)
        
        # 根据值的类型创建不同的编辑器
        if isinstance(value, bool):
            self.editor = QCheckBox()
            self.editor.setChecked(value)
        elif isinstance(value, int):
            self.editor = QSpinBox()
            self.editor.setRange(-999999999, 999999999)
            self.editor.setValue(value)
        elif isinstance(value, float):
            self.editor = QDoubleSpinBox()
            self.editor.setRange(-999999999.0, 999999999.0)
            self.editor.setDecimals(6)
            self.editor.setValue(value)
        elif isinstance(value, list):
            self.editor = QLineEdit()
            self.editor.setText(str(value))
            self.editor.setPlaceholderText("逗号分隔的列表")
        elif isinstance(value, dict):
            self.editor = QLineEdit()
            self.editor.setText("<嵌套配置>")
            self.editor.setEnabled(False)
        else:
            self.editor = QLineEdit()
            self.editor.setText(str(value) if value is not None else "")
        
        layout.addWidget(self.editor)
        
        # 类型标签
        type_name = type(value).__name__ if value is not None else "any"
        type_label = QLabel(f"<span style='color: gray; font-size: 10px;'>({type_name})</span>")
        type_label.setFixedWidth(60)
        layout.addWidget(type_label)
    
    def get_value(self):
        """获取编辑后的值"""
        if isinstance(self.editor, QCheckBox):
            return self.editor.isChecked()
        elif isinstance(self.editor, QSpinBox):
            return self.editor.value()
        elif isinstance(self.editor, QDoubleSpinBox):
            return self.editor.value()
        elif isinstance(self.editor, QLineEdit):
            text = self.editor.text()
            # 尝试转换为原始类型
            if isinstance(self.original_value, int):
                try:
                    return int(text)
                except:
                    return self.original_value
            elif isinstance(self.original_value, float):
                try:
                    return float(text)
                except:
                    return self.original_value
            elif isinstance(self.original_value, list):
                # 简单解析列表
                if text.startswith('[') and text.endswith(']'):
                    text = text[1:-1]
                items = [item.strip().strip('"\'') for item in text.split(',') if item.strip()]
                return items
            return text
        return self.original_value


class ConfigSectionWidget(QGroupBox):
    """配置节组件"""
    
    def __init__(self, title: str, config: Dict, parent=None):
        self.original_title = title
        # 使用翻译后的标题
        translated_title = get_translated_label(title)
        # 移除HTML标签用于QGroupBox标题
        import re
        plain_title = re.sub(r'<[^>]+>', '', translated_title)
        super().__init__(plain_title, parent)
        self.config = config
        self.value_widgets = {}
        self.setup_ui()
    
    def setup_ui(self):
        self.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(5)
        
        # 排序并显示配置项
        for key in sorted(self.config.keys()):
            value = self.config[key]
            if isinstance(value, dict):
                # 嵌套配置节
                nested = ConfigSectionWidget(key, value)
                layout.addWidget(nested)
            else:
                widget = ConfigValueWidget(key, value)
                self.value_widgets[key] = widget
                layout.addWidget(widget)
        
        layout.addStretch()
    
    def get_values(self) -> Dict:
        """获取所有编辑后的值"""
        result = {}
        for key, widget in self.value_widgets.items():
            result[key] = widget.get_value()
        return result


class ConfigEditor(QMainWindow):
    """配置编辑器主窗口"""
    
    def __init__(self, config_dir: str = None, parent=None):
        super().__init__(parent)
        
        if not PYQT_AVAILABLE:
            raise ImportError("PyQt6 未安装，无法使用配置编辑器")
        
        self.config_manager = get_config_manager(config_dir)
        self.current_config_name = None
        self.current_config = {}
        self.section_widgets = {}
        
        self.setup_ui()
        self.load_settings()
        self.setup_touch()
        
        # 默认加载服务器配置
        self.load_config('server_config.yaml')
    
    def setup_ui(self):
        """初始化界面"""
        self.setWindowTitle("ChatOnline 配置编辑器 ⚙️")
        self.setMinimumSize(900, 700)
        self.resize(1000, 800)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # 创建分割器
        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)
        
        # 左侧面板 - 配置文件列表
        left_panel = self.create_left_panel()
        splitter.addWidget(left_panel)
        
        # 右侧面板 - 配置编辑区
        right_panel = self.create_right_panel()
        splitter.addWidget(right_panel)
        
        # 设置分割比例
        splitter.setSizes([250, 750])
        
        # 创建菜单栏
        self.create_menu_bar()
        
        # 创建工具栏
        self.create_tool_bar()
        
        # 创建状态栏
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("[就绪] 就绪")
        
        # 设置样式
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QWidget {
                font-family: "Microsoft YaHei UI", "Segoe UI", sans-serif;
                font-size: 13px;
            }
            QPushButton {
                background-color: #007bff;
                color: white;
                padding: 8px 16px;
                border: none;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:pressed {
                background-color: #004494;
            }
            QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
                padding: 6px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
            }
            QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {
                border-color: #007bff;
            }
            QScrollArea {
                border: none;
            }
            QTreeWidget {
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
            }
            QTreeWidget::item {
                padding: 5px;
            }
            QTreeWidget::item:selected {
                background-color: #007bff;
                color: white;
            }
        """)
    
    def create_left_panel(self) -> QWidget:
        """创建左侧面板"""
        panel = QWidget()
        panel.setMaximumWidth(300)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 标题
        title = QLabel("[文件] 配置文件")
        title.setStyleSheet("font-size: 16px; font-weight: bold; padding: 10px;")
        layout.addWidget(title)
        
        # 配置文件树
        self.config_tree = QTreeWidget()
        self.config_tree.setHeaderHidden(True)
        self.config_tree.itemClicked.connect(self.on_config_selected)
        self.refresh_config_list()
        layout.addWidget(self.config_tree)
        
        # 按钮区域
        btn_layout = QHBoxLayout()
        
        refresh_btn = QPushButton("[刷新] 刷新")
        refresh_btn.setStyleSheet("padding: 5px;")
        refresh_btn.clicked.connect(self.refresh_config_list)
        btn_layout.addWidget(refresh_btn)
        
        new_btn = QPushButton("[新建] 新建")
        new_btn.setStyleSheet("padding: 5px;")
        new_btn.clicked.connect(self.create_new_config)
        btn_layout.addWidget(new_btn)
        
        layout.addLayout(btn_layout)
        
        return panel
    
    def create_right_panel(self) -> QWidget:
        """创建右侧面板"""
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 配置标题
        self.config_title = QLabel("[提示] 请选择一个配置文件")
        self.config_title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            padding: 15px;
            background-color: white;
            border: 1px solid #ddd;
            border-radius: 8px;
        """)
        layout.addWidget(self.config_title)
        
        # 配置编辑区域 - 滚动区域
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("background-color: white; border-radius: 8px;")
        
        # 配置内容容器
        self.config_container = QWidget()
        self.config_layout = QVBoxLayout(self.config_container)
        self.config_layout.setSpacing(10)
        self.config_layout.addStretch()
        
        self.scroll_area.setWidget(self.config_container)
        layout.addWidget(self.scroll_area)
        
        # 底部按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.save_btn = QPushButton("[保存] 保存配置")
        self.save_btn.setEnabled(False)
        self.save_btn.clicked.connect(self.save_config)
        btn_layout.addWidget(self.save_btn)
        
        self.reset_btn = QPushButton("[重置] 重置")
        self.reset_btn.setEnabled(False)
        self.reset_btn.clicked.connect(self.reset_config)
        btn_layout.addWidget(self.reset_btn)
        
        layout.addLayout(btn_layout)
        
        return panel
    
    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件(&F)")
        
        open_action = QAction("打开配置目录", self)
        open_action.triggered.connect(self.open_config_dir)
        file_menu.addAction(open_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 配置菜单
        config_menu = menubar.addMenu("配置(&C)")
        
        load_server_action = QAction("加载服务器配置", self)
        load_server_action.triggered.connect(lambda: self.load_config('server_config.yaml'))
        config_menu.addAction(load_server_action)
        
        load_client_action = QAction("加载客户端配置", self)
        load_client_action.triggered.connect(lambda: self.load_config('client_config.yaml'))
        config_menu.addAction(load_client_action)
        
        config_menu.addSeparator()
        
        validate_action = QAction("验证配置", self)
        validate_action.triggered.connect(self.validate_config)
        config_menu.addAction(validate_action)
    
    def create_tool_bar(self):
        """创建工具栏"""
        toolbar = QToolBar()
        self.addToolBar(toolbar)
        
        server_btn = QPushButton("[服务器] 服务器配置")
        server_btn.clicked.connect(lambda: self.load_config('server_config.yaml'))
        toolbar.addWidget(server_btn)
        
        client_btn = QPushButton("[客户端] 客户端配置")
        client_btn.clicked.connect(lambda: self.load_config('client_config.yaml'))
        toolbar.addWidget(client_btn)
    
    def refresh_config_list(self):
        """刷新配置文件列表"""
        self.config_tree.clear()
        
        configs = self.config_manager.list_configs()
        for config in configs:
            item = QTreeWidgetItem([config])
            item.setData(0, Qt.ItemDataRole.UserRole, config)
            self.config_tree.addTopLevelItem(item)
    
    def on_config_selected(self, item: QTreeWidgetItem):
        """配置文件选中事件"""
        config_name = item.data(0, Qt.ItemDataRole.UserRole)
        if config_name:
            self.load_config(config_name)
    
    def load_config(self, config_name: str):
        """加载配置文件"""
        self.current_config_name = config_name
        self.current_config = self.config_manager.load_config(config_name)
        
        self.config_title.setText(f"[配置] {config_name}")
        self.status_bar.showMessage(f"已加载: {config_name}")
        
        # 清空现有配置显示
        self.section_widgets.clear()
        while self.config_layout.count() > 1:
            item = self.config_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # 创建配置节
        for key in sorted(self.current_config.keys()):
            value = self.current_config[key]
            if isinstance(value, dict):
                section = ConfigSectionWidget(key, value)
                self.section_widgets[key] = section
                self.config_layout.insertWidget(self.config_layout.count() - 1, section)
            else:
                # 顶层简单配置项
                widget = ConfigValueWidget(key, value)
                self.section_widgets[key] = widget
                self.config_layout.insertWidget(self.config_layout.count() - 1, widget)
        
        self.save_btn.setEnabled(True)
        self.reset_btn.setEnabled(True)
    
    def save_config(self):
        """保存配置"""
        if not self.current_config_name:
            return
        
        # 收集所有配置值
        new_config = {}
        for key, widget in self.section_widgets.items():
            if isinstance(widget, ConfigSectionWidget):
                new_config[key] = widget.get_values()
            elif isinstance(widget, ConfigValueWidget):
                new_config[key] = widget.get_value()
        
        # 保存
        if self.config_manager.save_config(self.current_config_name, new_config):
            QMessageBox.information(self, "成功", f"配置已保存到 {self.current_config_name}")
            self.status_bar.showMessage(f"已保存: {self.current_config_name}")
        else:
            QMessageBox.critical(self, "错误", "保存配置失败！")
    
    def reset_config(self):
        """重置配置"""
        if not self.current_config_name:
            return
        
        reply = QMessageBox.question(
            self, "确认重置",
            "确定要重置所有更改吗？未保存的修改将丢失。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.load_config(self.current_config_name)
            self.status_bar.showMessage("配置已重置")
    
    def create_new_config(self):
        """创建新配置文件"""
        from PyQt6.QtWidgets import QInputDialog
        
        name, ok = QInputDialog.getText(
            self, "新建配置",
            "请输入配置文件名 (如: custom_config.yaml):"
        )
        
        if ok and name:
            if not (name.endswith('.yaml') or name.endswith('.json')):
                name += '.yaml'
            
            # 创建空配置
            self.config_manager.save_config(name, {})
            self.refresh_config_list()
            self.load_config(name)
    
    def open_config_dir(self):
        """打开配置目录"""
        import os
        import platform
        
        config_dir = str(self.config_manager._config_dir)
        
        if platform.system() == 'Windows':
            os.startfile(config_dir)
        elif platform.system() == 'Darwin':  # macOS
            import subprocess
            subprocess.call(['open', config_dir])
        else:  # Linux
            import subprocess
            subprocess.call(['xdg-open', config_dir])
    
    def validate_config(self):
        """验证配置"""
        if not self.current_config:
            QMessageBox.warning(self, "警告", "请先加载配置文件")
            return
        
        errors = []
        
        # 验证服务器配置
        if 'server' in self.current_config:
            server = self.current_config.get('server', {})
            port = server.get('port')
            if port and (not isinstance(port, int) or port < 1 or port > 65535):
                errors.append("服务器端口必须是 1-65535 之间的整数")
        
        # 验证连接配置
        if 'connection' in self.current_config:
            conn = self.current_config.get('connection', {})
            port = conn.get('server_port')
            if port and (not isinstance(port, int) or port < 1 or port > 65535):
                errors.append("连接端口必须是 1-65535 之间的整数")
        
        if errors:
            QMessageBox.warning(self, "配置错误", "\n".join(errors))
        else:
            QMessageBox.information(self, "验证通过", "配置验证通过，未发现错误！")
    
    def load_settings(self):
        """加载程序设置"""
        settings = QSettings("ChatOnline", "ConfigEditor")
        geometry = settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
    
    def closeEvent(self, event):
        """关闭事件"""
        settings = QSettings("ChatOnline", "ConfigEditor")
        settings.setValue("geometry", self.saveGeometry())
        event.accept()
    
    def setup_touch(self):
        """设置触摸支持"""
        # 为配置文件树启用触摸
        apply_touch_support(self.config_tree)
        
        # 为滚动区域启用触摸
        apply_touch_support(self.scroll_area)
        
        # 应用触摸优化的样式表
        self.setStyleSheet(self.styleSheet() + setup_touch_stylesheet())


def main():
    """配置编辑器入口"""
    if not PYQT_AVAILABLE:
        print("错误: PyQt6 未安装")
        print("请运行: pip install PyQt6 PyYAML")
        return 1
    
    app = QApplication(sys.argv)
    
    # 设置应用程序样式
    app.setStyle('Fusion')
    
    # 设置字体
    font = QFont("Microsoft YaHei UI", 10)
    app.setFont(font)
    
    # 创建并显示主窗口
    window = ConfigEditor()
    window.show()
    
    return app.exec()


if __name__ == '__main__':
    sys.exit(main())
