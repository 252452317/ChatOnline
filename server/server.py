"""
聊天服务器主类
"""

import socket
import threading
from typing import Dict, List, Optional
from datetime import datetime
from pathlib import Path
import sys

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.logger import setup_logging, get_logger
from core.utils import get_unique_nickname
from config import load_server_config
from .client_handler import ClientHandler


class ChatServer:
    """聊天服务器"""
    
    def __init__(self, config_dir: str = None):
        """
        初始化服务器
        
        Args:
            config_dir: 配置目录路径
        """
        # 加载配置
        self.config = load_server_config(config_dir)
        self.config_dir = config_dir
        
        # 设置日志
        log_config = self.config.get('logging', {})
        self.logger = setup_logging(
            level=log_config.get('level', 'INFO'),
            log_file=log_config.get('log_file'),
            console_output=log_config.get('console_output', True)
        )
        
        # 服务器状态
        self.running = False
        self.server_socket: Optional[socket.socket] = None
        
        # 客户端管理
        self.clients: Dict[str, ClientHandler] = {}
        self.clients_lock = threading.Lock()
        
        # 聊天日志
        self.chat_logger = None
        if log_config.get('record_chat_history', True):
            chat_log_file = log_config.get('chat_history_file', 'logs/chat_history.log')
            from core.logger import ChatLogger
            self.chat_logger = ChatLogger(chat_log_file)
    
    def start(self):
        """启动服务器"""
        if self.running:
            self.logger.warning("服务器已在运行")
            return
        
        try:
            # 创建套接字
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            
            # 设置选项
            server_config = self.config.get('server', {})
            if server_config.get('reuse_address', True):
                self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # 绑定地址
            host = server_config.get('host', '0.0.0.0')
            port = server_config.get('port', 30000)
            self.server_socket.bind((host, port))
            
            # 开始监听
            backlog = server_config.get('backlog', 10)
            self.server_socket.listen(backlog)
            
            self.running = True
            
            # 记录启动
            self.logger.info("=" * 50)
            self.logger.info("[启动] ChatOnline 服务器已启动")
            self.logger.info(f"[地址] 监听地址: {host}:{port}")
            self.logger.info("=" * 50)
            
            if self.chat_logger:
                self.chat_logger.log_server_start(host, port)
            
            # 接受连接循环
            while self.running:
                try:
                    self.server_socket.settimeout(1.0)  # 允许定期检查 running 状态
                    conn, addr = self.server_socket.accept()
                    
                    # 处理新连接
                    self._handle_new_connection(conn, addr)
                    
                except socket.timeout:
                    continue
                except OSError:
                    # 套接字已关闭
                    break
                except Exception as e:
                    self.logger.error(f"接受连接时出错: {e}")
            
        except Exception as e:
            self.logger.error(f"启动服务器失败: {e}")
            raise
        finally:
            self.stop()
    
    def _handle_new_connection(self, conn: socket.socket, addr: tuple):
        """处理新连接"""
        max_conn = self.config.get('server', {}).get('max_connections', 100)
        
        with self.clients_lock:
            if len(self.clients) >= max_conn:
                self.logger.warning(f"连接数超限，拒绝来自 {addr} 的连接")
                try:
                    conn.send("服务器已满，请稍后重试".encode('utf-8'))
                    conn.close()
                except:
                    pass
                return
        
        # 创建客户端处理器
        handler = ClientHandler(conn, addr, self)
        
        # 在新线程中处理
        thread = threading.Thread(target=handler.handle, daemon=True)
        thread.start()
    
    def stop(self):
        """停止服务器"""
        if not self.running:
            return
        
        self.running = False
        self.logger.info("正在关闭服务器...")
        
        # 关闭所有客户端连接
        with self.clients_lock:
            for handler in list(self.clients.values()):
                handler.disconnect()
            self.clients.clear()
        
        # 关闭服务器套接字
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None
        
        self.logger.info("服务器已关闭")
    
    def register_client(self, handler: ClientHandler) -> bool:
        """
        注册客户端
        
        Args:
            handler: 客户端处理器
            
        Returns:
            是否注册成功
        """
        if not handler.nickname:
            return False
        
        with self.clients_lock:
            # 处理重名
            if self.config.get('users', {}).get('allow_duplicate_nickname', True):
                nickname = get_unique_nickname(handler.nickname, list(self.clients.keys()))
                if nickname != handler.nickname:
                    handler.nickname = nickname
            
            # 注册
            self.clients[handler.nickname] = handler
        
        return True
    
    def unregister_client(self, handler: ClientHandler):
        """
        注销客户端
        
        Args:
            handler: 客户端处理器
        """
        with self.clients_lock:
            if handler.nickname in self.clients:
                del self.clients[handler.nickname]
    
    def is_nickname_taken(self, nickname: str) -> bool:
        """检查昵称是否已被使用"""
        with self.clients_lock:
            return nickname in self.clients
    
    def get_client_by_nickname(self, nickname: str) -> Optional[ClientHandler]:
        """根据昵称获取客户端处理器"""
        with self.clients_lock:
            return self.clients.get(nickname)
    
    def get_user_list(self) -> List[str]:
        """获取在线用户列表"""
        with self.clients_lock:
            return list(self.clients.keys())
    
    def broadcast(self, data: bytes, exclude: ClientHandler = None):
        """
        广播消息
        
        Args:
            data: 字节数据
            exclude: 要排除的客户端
        """
        with self.clients_lock:
            clients = list(self.clients.values())
        
        for handler in clients:
            if handler != exclude:
                handler.send(data)
    
    def log_chat(self, sender: str, content: str):
        """记录聊天消息"""
        if self.chat_logger:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.chat_logger.log(timestamp, sender, content)
    
    def get_stats(self) -> dict:
        """获取服务器统计信息"""
        with self.clients_lock:
            return {
                'online_users': len(self.clients),
                'user_list': list(self.clients.keys()),
                'running': self.running
            }


def main():
    """服务器入口"""
    import argparse
    
    parser = argparse.ArgumentParser(description='ChatOnline 服务器')
    parser.add_argument('-c', '--config', help='配置目录路径')
    parser.add_argument('-H', '--host', help='监听地址')
    parser.add_argument('-p', '--port', type=int, help='监听端口')
    args = parser.parse_args()
    
    # 创建服务器
    server = ChatServer(args.config)
    
    # 命令行参数覆盖配置
    if args.host:
        server.config['server']['host'] = args.host
    if args.port:
        server.config['server']['port'] = args.port
    
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n收到中断信号")
    finally:
        server.stop()


if __name__ == '__main__':
    main()
