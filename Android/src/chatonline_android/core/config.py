"""
配置管理模块
为 Android 版本简化配置管理
"""

import os
import json
from pathlib import Path
from typing import Any, Dict, Optional


# 默认客户端配置
DEFAULT_CLIENT_CONFIG = {
    'connection': {
        'server_host': '10.0.2.2',  # Android 模拟器访问主机的默认地址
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
        'theme': 'default',
        'show_timestamp': True,
        'timestamp_format': '%H:%M:%S'
    },
    'messages': {
        'max_input_length': 500,
        'show_system_messages': True,
        'notification_sound': False
    },
    'private_chat': {
        'show_private_notification': True
    },
    'advanced': {
        'debug_mode': False
    }
}


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_dir: str = None):
        """
        初始化配置管理器
        
        Args:
            config_dir: 配置目录路径，默认为应用数据目录
        """
        if config_dir is None:
            # Android: 使用应用的私有数据目录
            config_dir = self._get_default_config_dir()
        
        self._config_dir = Path(config_dir)
        self._config_dir.mkdir(parents=True, exist_ok=True)
        self._configs: Dict[str, Dict[str, Any]] = {}
    
    def _get_default_config_dir(self) -> str:
        """获取默认配置目录"""
        # 尝试获取 Android 数据目录
        try:
            # 在 Android 上，通常是 /data/data/<package>/files
            android_data = os.environ.get('ANDROID_DATA')
            if android_data:
                return str(Path(android_data) / 'config')
        except:
            pass
        
        # 回退到当前目录
        return str(Path(__file__).parent.parent / 'config')
    
    def load_config(self, name: str = 'client_config') -> Dict[str, Any]:
        """
        加载配置文件
        
        Args:
            name: 配置名称
            
        Returns:
            配置字典
        """
        config_path = self._config_dir / f"{name}.json"
        
        if config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                self._configs[name] = config
                return config
            except Exception as e:
                print(f"加载配置失败: {e}")
                return DEFAULT_CLIENT_CONFIG.copy()
        else:
            # 使用默认配置
            self._configs[name] = DEFAULT_CLIENT_CONFIG.copy()
            self.save_config(name)
            return self._configs[name]
    
    def save_config(self, name: str = 'client_config') -> bool:
        """
        保存配置文件
        
        Args:
            name: 配置名称
            
        Returns:
            是否保存成功
        """
        config = self._configs.get(name, DEFAULT_CLIENT_CONFIG.copy())
        config_path = self._config_dir / f"{name}.json"
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存配置失败: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键，支持点号分隔 (如 'connection.server_host')
            default: 默认值
            
        Returns:
            配置值
        """
        config = self._configs.get('client_config', DEFAULT_CLIENT_CONFIG.copy())
        keys = key.split('.')
        
        for k in keys:
            if isinstance(config, dict) and k in config:
                config = config[k]
            else:
                return default
        return config
    
    def set(self, key: str, value: Any) -> bool:
        """
        设置配置值
        
        Args:
            key: 配置键，支持点号分隔
            value: 配置值
            
        Returns:
            是否设置成功
        """
        if 'client_config' not in self._configs:
            self._configs['client_config'] = DEFAULT_CLIENT_CONFIG.copy()
        
        config = self._configs['client_config']
        keys = key.split('.')
        
        # 创建嵌套字典
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
        return self.save_config('client_config')


# 全局配置实例
_config_manager = None


def get_config_manager() -> ConfigManager:
    """获取配置管理器实例"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def load_client_config() -> Dict[str, Any]:
    """加载客户端配置"""
    cm = get_config_manager()
    return cm.load_config('client_config')


def save_client_config(config: Dict[str, Any]) -> bool:
    """保存客户端配置"""
    cm = get_config_manager()
    cm._configs['client_config'] = config
    return cm.save_config('client_config')
