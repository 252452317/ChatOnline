"""
配置管理器
支持 YAML 和 JSON 格式的配置文件
"""

import os
import yaml
import json
from pathlib import Path
from typing import Any, Dict, Optional, Union
from dataclasses import dataclass, asdict
from threading import Lock


class ConfigManager:
    """配置管理器 - 单例模式"""
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, config_dir: str = None):
        if self._initialized:
            return
            
        self._initialized = True
        self._config_dir = Path(config_dir) if config_dir else Path(__file__).parent
        self._configs: Dict[str, Dict[str, Any]] = {}
        self._observers: Dict[str, list] = {}
        
        # 确保配置目录存在
        self._config_dir.mkdir(parents=True, exist_ok=True)
    
    def load_config(self, name: str, default_config: Dict = None) -> Dict[str, Any]:
        """
        加载配置文件
        
        Args:
            name: 配置文件名 (如 'server_config.yaml')
            default_config: 默认配置，如果文件不存在则创建
            
        Returns:
            配置字典
        """
        config_path = self._config_dir / name
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    if name.endswith('.yaml') or name.endswith('.yml'):
                        config = yaml.safe_load(f) or {}
                    elif name.endswith('.json'):
                        config = json.load(f)
                    else:
                        config = {}
                self._configs[name] = config
                return config
            except Exception as e:
                print(f"加载配置文件 {name} 失败: {e}")
                if default_config:
                    self._configs[name] = default_config.copy()
                    return self._configs[name]
                return {}
        else:
            # 文件不存在，使用默认配置
            config = default_config.copy() if default_config else {}
            self._configs[name] = config
            self.save_config(name)  # 保存默认配置
            return config
    
    def save_config(self, name: str, config: Dict = None) -> bool:
        """
        保存配置文件
        
        Args:
            name: 配置文件名
            config: 配置字典，如果为 None 则保存已加载的配置
            
        Returns:
            是否保存成功
        """
        if config is None:
            config = self._configs.get(name, {})
        else:
            self._configs[name] = config
            
        config_path = self._config_dir / name
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                if name.endswith('.yaml') or name.endswith('.yml'):
                    yaml.dump(config, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
                elif name.endswith('.json'):
                    json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置文件 {name} 失败: {e}")
            return False
    
    def get(self, config_name: str, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            config_name: 配置文件名
            key: 配置键，支持点号分隔 (如 'server.host')
            default: 默认值
            
        Returns:
            配置值
        """
        config = self._configs.get(config_name, {})
        keys = key.split('.')
        
        for k in keys:
            if isinstance(config, dict) and k in config:
                config = config[k]
            else:
                return default
        return config
    
    def set(self, config_name: str, key: str, value: Any) -> bool:
        """
        设置配置值
        
        Args:
            config_name: 配置文件名
            key: 配置键，支持点号分隔
            value: 配置值
            
        Returns:
            是否设置成功
        """
        if config_name not in self._configs:
            self._configs[config_name] = {}
            
        config = self._configs[config_name]
        keys = key.split('.')
        
        # 创建嵌套字典
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        
        # 通知观察者
        self._notify_observers(config_name, key, value)
        return True
    
    def add_observer(self, config_name: str, callback):
        """添加配置变更观察者"""
        if config_name not in self._observers:
            self._observers[config_name] = []
        self._observers[config_name].append(callback)
    
    def remove_observer(self, config_name: str, callback):
        """移除配置变更观察者"""
        if config_name in self._observers:
            if callback in self._observers[config_name]:
                self._observers[config_name].remove(callback)
    
    def _notify_observers(self, config_name: str, key: str, value: Any):
        """通知观察者配置变更"""
        if config_name in self._observers:
            for callback in self._observers[config_name]:
                try:
                    callback(config_name, key, value)
                except Exception as e:
                    print(f"通知观察者失败: {e}")
    
    def get_config(self, name: str) -> Dict[str, Any]:
        """获取完整的配置字典"""
        return self._configs.get(name, {})
    
    def reload_config(self, name: str) -> Dict[str, Any]:
        """重新加载配置文件"""
        if name in self._configs:
            del self._configs[name]
        return self.load_config(name)
    
    def list_configs(self) -> list:
        """列出所有配置文件"""
        configs = []
        for f in self._config_dir.iterdir():
            if f.is_file() and (f.suffix in ['.yaml', '.yml', '.json']):
                configs.append(f.name)
        return configs


# 全局配置管理器实例
def get_config_manager(config_dir: str = None) -> ConfigManager:
    """获取配置管理器实例"""
    return ConfigManager(config_dir)


# 便捷函数
def load_server_config(config_dir: str = None) -> Dict[str, Any]:
    """加载服务器配置"""
    cm = get_config_manager(config_dir)
    
    # 加载默认配置模板
    default_config = {
        'server': {
            'host': '0.0.0.0',
            'port': 30000,
            'max_connections': 100,
            'backlog': 10,
            'reuse_address': True
        },
        'logging': {
            'level': 'INFO',
            'log_file': 'logs/server.log',
            'console_output': True,
            'format': '[{timestamp}] [{level}] {message}',
            'record_chat_history': True,
            'chat_history_file': 'logs/chat_history.log'
        },
        'users': {
            'max_nickname_length': 20,
            'min_nickname_length': 1,
            'allow_duplicate_nickname': True,
            'enable_auth': False
        },
        'messages': {
            'max_message_length': 2048,
            'filter_sensitive_words': False,
            'sensitive_words': [],
            'enable_broadcast': True
        },
        'advanced': {
            'recv_buffer_size': 4096,
            'socket_timeout': 0,
            'enable_heartbeat': False,
            'heartbeat_interval': 30
        }
    }
    
    return cm.load_config('server_config.yaml', default_config)


def load_client_config(config_dir: str = None) -> Dict[str, Any]:
    """加载客户端配置"""
    cm = get_config_manager(config_dir)
    
    # 加载默认配置模板
    default_config = {
        'connection': {
            'server_host': '127.0.0.1',
            'server_port': 30000,
            'connect_timeout': 10,
            'auto_reconnect': False,
            'reconnect_interval': 5
        },
        'user': {
            'default_nickname': '',
            'max_history_nicknames': 10,
            'remember_login': True
        },
        'ui': {
            'window_title': 'ChatOnline 💬',
            'window_width': 1200,
            'window_height': 800,
            'min_window_width': 800,
            'min_window_height': 500,
            'sidebar_width': 250,
            'theme': 'default',
            'font_family': 'Microsoft YaHei UI',
            'font_size': 10,
            'show_timestamp': True,
            'timestamp_format': '%H:%M:%S'
        },
        'messages': {
            'max_input_length': 500,
            'enter_to_send': True,
            'shift_enter_to_newline': True,
            'show_system_messages': True,
            'notification_sound': False
        },
        'private_chat': {
            'double_click_to_chat': True,
            'show_private_notification': True
        },
        'advanced': {
            'high_dpi_scaling': True,
            'message_buffer_size': 1000,
            'debug_mode': False
        }
    }
    
    return cm.load_config('client_config.yaml', default_config)
