# 💬 ChatOnline

一个现代化的、模块化、配置文件化的聊天室应用程序。

## ✨ 特性

- 🎨 **多种主题** - 支持默认、深色、浅色主题
- ⚙️ **配置化管理** - YAML 配置文件，易于修改
- 🖱️ **图形配置编辑器** - 友好的 GUI 配置工具
- 💬 **群聊和私聊** - 支持大厅群聊和点对点私聊
- 👥 **在线用户列表** - 实时显示在线用户
- 🔔 **消息提示** - 未读消息提醒
- 📱 **现代化 UI** - 气泡式消息展示，响应式设计
- 🔧 **模块化架构** - 易于扩展和维护

## 📂 项目结构

```
ChatOnline/
├── config/                 # 配置模块
│   ├── __init__.py
│   ├── config_manager.py   # 配置管理器
│   ├── config_editor.py    # 配置编辑器 GUI
│   ├── server_config.yaml  # 服务器默认配置
│   └── client_config.yaml  # 客户端默认配置
├── core/                   # 核心模块
│   ├── __init__.py
│   ├── protocol.py         # 通信协议
│   ├── logger.py          # 日志系统
│   └── utils.py           # 工具函数
├── server/                 # 服务器模块
│   ├── __init__.py
│   ├── server.py          # 主服务器类
│   └── client_handler.py  # 客户端处理器
├── client/                 # 客户端模块
│   ├── __init__.py
│   ├── socket_thread.py   # Socket 通信线程
│   ├── login_dialog.py    # 登录对话框
│   ├── main_window.py     # 主窗口
│   ├── chat_display.py    # 聊天显示区域
│   ├── message_bubble.py  # 消息气泡
│   └── session_manager.py # 会话管理器
├── themes/                 # 主题模块
│   ├── __init__.py
│   ├── default.py         # 默认主题
│   ├── dark.py            # 深色主题
│   └── light.py           # 浅色主题
├── logs/                   # 日志目录
├── start_server.py        # 服务器启动脚本
├── start_client.py        # 客户端启动脚本
├── edit_config.py         # 配置编辑器启动脚本
└── requirements.txt       # 依赖列表
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd ChatOnline
pip install -r requirements.txt
```

### 2. 配置服务器（可选）

使用图形配置编辑器：

```bash
python edit_config.py
```

或直接编辑配置文件：

```bash
# 编辑服务器配置
config/server_config.yaml

# 编辑客户端配置
config/client_config.yaml
```

### 3. 启动服务器

```bash
python start_server.py
```

或使用参数：

```bash
python start_server.py --host 0.0.0.0 --port 30000
```

### 4. 启动客户端

```bash
python start_client.py
```

## ⚙️ 配置文件说明

### 服务器配置 (config/server_config.yaml)

```yaml
server:
  host: "0.0.0.0"          # 监听地址
  port: 30000              # 监听端口
  max_connections: 100     # 最大连接数

logging:
  level: "INFO"            # 日志级别
  log_file: "logs/server.log"
  record_chat_history: true

users:
  max_nickname_length: 20  # 最大昵称长度
  allow_duplicate_nickname: true
```

### 客户端配置 (config/client_config.yaml)

```yaml
connection:
  server_host: "127.0.0.1"  # 服务器地址
  server_port: 30000        # 服务器端口

ui:
  theme: "default"          # 主题: default, dark, light
  window_width: 1200
  window_height: 800

messages:
  enter_to_send: true       # 回车发送
```

## 🎨 主题

支持三种内置主题：

- **default** - 现代化蓝色调设计
- **dark** - 深色护眼模式
- **light** - 清新浅色调

修改 `config/client_config.yaml` 中的 `ui.theme` 来切换主题。

## 🔧 高级用法

### 私聊功能

- 双击左侧用户列表中的用户开启私聊
- 或在输入框中使用 `@用户名 消息内容` 格式

### 命令行参数

服务器：

```bash
python start_server.py --help
# -H, --host    监听地址
# -p, --port    监听端口
```

### 打包可执行文件

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包服务器
pyinstaller --onefile --name ChatOnline-Server start_server.py

# 打包客户端
pyinstaller --onefile --name ChatOnline-Client start_client.py
```

## 📝 更新日志

### v2.0.0 (2026-02)
- ✨ 全新模块化架构
- 🎨 新增主题系统
- ⚙️ 配置文件化
- 🖱️ 新增图形配置编辑器
- 💬 支持私聊功能
- 👥 实时用户列表

## 📄 许可证

MIT License
