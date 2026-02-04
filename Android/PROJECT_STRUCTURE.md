# 📂 ChatOnline Android 项目结构

## 目录树

```
Android/
├── src/
│   └── chatonline_android/
│       ├── __init__.py              # 包初始化，版本信息
│       ├── __main__.py              # 命令行入口点
│       ├── app.py                   # 主应用类，Toga GUI
│       ├── core/                    # 核心模块
│       │   ├── __init__.py
│       │   ├── protocol.py          # 通信协议 (与桌面版兼容)
│       │   ├── config.py            # 配置管理器 (JSON格式)
│       │   └── utils.py             # 工具函数
│       └── client/                  # 客户端模块
│           ├── __init__.py
│           └── socket_client.py     # Socket客户端 (线程+回调)
├── resources/                       # 应用资源目录
├── pyproject.toml                   # BeeWare/Briefcase 项目配置
├── requirements.txt                 # Python 依赖
├── run_dev.py                       # 开发模式启动脚本
├── build_android.bat                # Windows 构建脚本
├── build_android.sh                 # Linux/macOS 构建脚本
├── LICENSE                          # MIT 许可证
├── .gitignore                       # Git 忽略规则
└── README.md                        # 项目说明文档
```

## 核心模块说明

### app.py
主应用类 `ChatOnlineApp`，包含：
- `startup()`: 应用启动
- `build_main_window()`: 构建主界面
- `show_login_dialog()`: 登录对话框
- `connect_to_server()`: 连接服务器
- `send_message()`: 发送消息
- 消息显示和会话管理

### core/protocol.py
通信协议定义，与桌面版完全兼容：
- `MessageType`: 消息类型枚举
- `Protocol`: 编解码静态方法
- `ChatMessage`: 消息数据类

### core/config.py
配置管理：
- `ConfigManager`: 配置管理器类
- JSON 格式存储
- 默认配置模板

### core/utils.py
工具函数：
- `validate_nickname()`: 昵称验证
- `parse_private_message()`: 私聊消息解析
- `escape_html()`: HTML转义

### client/socket_client.py
Socket 通信：
- `SocketClient`: 客户端类
- 后台线程接收消息
- 回调函数处理事件

## 与桌面版的协议兼容性

Android 版本使用与桌面版完全相同的通信协议：

```python
# 消息格式
{
    "type": "chat|private|system|user_list|error",
    "sender": "用户名",
    "content": "消息内容",
    "timestamp": "2026-02-03 21:35:00",
    "data": {}
}
```

这意味着 Android 客户端可以：
- 连接同一个服务器
- 与桌面客户端互通消息
- 参与群聊和私聊
- 接收相同的系统通知

## 技术栈

- **GUI 框架**: Toga (BeeWare)
- **构建工具**: Briefcase
- **目标平台**: Android
- **Python 版本**: 3.8+
- **网络协议**: TCP Socket + JSON

## 构建流程

```
1. briefcase create android    # 创建项目
2. briefcase build android     # 构建应用
3. briefcase package android   # 打包 APK
4. briefcase run android       # 运行测试
```
