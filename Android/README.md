# 📱 ChatOnline Android 客户端

使用 BeeWare (Toga) 框架开发的 ChatOnline Android 移动版本。

## ✨ 特性

- 📱 **原生 Android 体验** - 使用 BeeWare 框架构建原生 Android 应用
- 💬 **群聊和私聊** - 支持大厅群聊和点对点私聊
- 👥 **在线用户列表** - 实时显示在线用户，点击查看详情
- 🔔 **消息提醒** - 未读消息提示
- 🔌 **与桌面版兼容** - 使用相同的通信协议，可与桌面客户端互通
- 🌐 **网络配置** - 支持自定义服务器地址和端口

## 📂 项目结构

```
Android/
├── src/
│   └── chatonline_android/
│       ├── __init__.py          # 包初始化
│       ├── __main__.py          # 入口点
│       ├── app.py               # 主应用类
│       ├── core/                # 核心模块
│       │   ├── __init__.py
│       │   ├── protocol.py      # 通信协议
│       │   ├── config.py        # 配置管理
│       │   └── utils.py         # 工具函数
│       └── client/              # 客户端模块
│           ├── __init__.py
│           └── socket_client.py # Socket 客户端
├── resources/                    # 应用资源（图标等）
├── pyproject.toml               # 项目配置
├── requirements.txt             # 依赖列表
└── README.md                    # 本文件
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd Android

# 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 开发模式运行

```bash
# 桌面模式（用于开发调试）
briefcase dev
```

### 3. 构建 Android 应用

#### 3.1 创建 Android 项目

```bash
# 首次需要创建 Android 项目结构
briefcase create android
```

#### 3.2 构建应用

```bash
# 构建 APK
briefcase build android
```

#### 3.3 运行应用

```bash
# 在连接的 Android 设备/模拟器上运行
briefcase run android
```

#### 3.4 打包发布

```bash
# 生成发布版本
briefcase package android
```

## ⚙️ 配置说明

### 服务器连接

首次启动时，需要配置服务器地址：

- **服务器地址**: 聊天服务器的 IP 地址
  - 使用模拟器时: `10.0.2.2` (访问主机)
  - 使用真机时: 服务器的实际 IP 地址
- **端口**: 服务器端口（默认 30000）

### 配置文件位置

Android 版本的配置存储在应用的私有数据目录中：
- 路径: `/data/data/com.chatonline.android/files/config/client_config.json`

## 📝 使用说明

### 登录

1. 启动应用
2. 输入昵称（最多20个字符）
3. 输入服务器地址和端口
4. 点击"登录"按钮

### 发送消息

- **大厅消息**: 直接输入内容发送
- **私聊消息**: 
  - 方式1: 点击"用户"按钮，选择用户点击"私聊"
  - 方式2: 在输入框中使用 `@用户名 消息内容` 格式

### 切换会话

- 点击顶部"大厅"按钮返回群聊
- 私聊会话会自动创建，切换后显示历史消息

## 🔧 开发说明

### 与桌面版的区别

| 特性 | 桌面版 (PyQt6) | Android 版 (Toga) |
|------|---------------|-------------------|
| GUI 框架 | PyQt6 | Toga (BeeWare) |
| 用户列表 | 侧边栏 | 对话框 |
| 多窗口 | 支持 | 单窗口 + 对话框 |
| 消息显示 | QTextBrowser | ScrollContainer + Label |
| 配置文件 | YAML | JSON |

### 通信协议

Android 版本使用与桌面版完全相同的通信协议，可以实现互通：
- 消息格式: JSON
- 编码: UTF-8
- 支持消息类型: chat, private, system, user_list, error

## 🐛 常见问题

### 无法连接到服务器

1. 检查服务器是否运行
2. 确认服务器地址和端口正确
3. 如果使用模拟器，使用 `10.0.2.2` 访问主机
4. 如果使用真机，确保手机和服务器在同一网络

### 应用崩溃

1. 检查日志: `adb logcat | grep chatonline`
2. 确认所有依赖已正确安装
3. 尝试清除应用数据并重新登录

## 📦 发布

### 生成 APK

```bash
briefcase package android --format apk
```

### 生成 AAB (Google Play)

```bash
briefcase package android --format aab
```

## 📄 许可证

MIT License
