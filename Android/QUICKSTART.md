# 🚀 ChatOnline Android 快速开始指南

## 环境准备

### 1. 安装 Python 3.8+
```bash
python --version
```

### 2. 安装 Android Studio (可选，用于模拟器)
下载地址: https://developer.android.com/studio

### 3. 配置 Android 模拟器或准备真机

## 开发环境搭建

### 步骤 1: 进入项目目录
```bash
cd Android
```

### 步骤 2: 创建虚拟环境
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 步骤 3: 安装依赖
```bash
pip install -r requirements.txt
```

## 开发测试 (桌面模式)

```bash
briefcase dev
```

或使用脚本:
```bash
python run_dev.py
```

## 构建 Android APK

### 方法一: 使用构建脚本

Windows:
```bash
build_android.bat
```

Linux/macOS:
```bash
chmod +x build_android.sh
./build_android.sh
```

### 方法二: 手动执行

```bash
# 1. 创建 Android 项目
briefcase create android

# 2. 构建应用
briefcase build android

# 3. 打包 APK
briefcase package android --format apk

# 4. 运行测试 (需要连接设备/模拟器)
briefcase run android
```

## 连接到服务器

### 使用 Android 模拟器
- 服务器地址: `10.0.2.2` (访问主机的特殊地址)
- 端口: `30000` (或你配置的服务器端口)

### 使用真机
- 确保手机和电脑在同一 WiFi 网络
- 使用电脑的局域网 IP 地址
- 端口: `30000`

### 查找电脑 IP
Windows:
```bash
ipconfig
```

Linux/macOS:
```bash
ifconfig
# 或
ip addr
```

## 使用指南

### 登录
1. 打开应用
2. 输入昵称 (1-20个字符)
3. 输入服务器地址和端口
4. 点击"登录"

### 发送消息
- **大厅消息**: 直接输入发送
- **私聊**: 
  - 点击"用户"按钮选择用户
  - 或使用 `@用户名 消息内容` 格式

### 切换会话
- 点击"大厅"返回群聊
- 私聊会话自动创建

## 故障排除

### 无法连接服务器
1. 确认服务器已启动
2. 检查 IP 地址和端口
3. 确认防火墙设置
4. 检查手机和服务器是否在同一网络

### 应用闪退
```bash
# 查看日志
adb logcat | grep chatonline
```

### 构建失败
```bash
# 清理并重新构建
briefcase clean
briefcase create android --clean
briefcase build android
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `pyproject.toml` | 项目配置文件 |
| `requirements.txt` | Python 依赖 |
| `run_dev.py` | 开发模式启动 |
| `build_android.bat` | Windows 构建脚本 |
| `build_android.sh` | Linux/macOS 构建脚本 |

## 相关链接

- BeeWare 官网: https://beeware.org/
- Toga 文档: https://toga.readthedocs.io/
- Briefcase 文档: https://briefcase.readthedocs.io/
