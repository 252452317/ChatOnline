#!/bin/bash
# ChatOnline Android 构建脚本
# 用于在 Linux/macOS 上构建 Android 应用

set -e

echo "============================================"
echo "   ChatOnline Android 构建脚本"
echo "============================================"
echo ""

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "[错误] 未找到 Python3，请确保 Python3 已安装"
    exit 1
fi

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "[信息] 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
echo "[信息] 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "[信息] 安装依赖..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo ""
echo "============================================"
echo "   请选择操作:"
echo "============================================"
echo ""
echo "  1. 开发模式运行 (桌面测试)"
echo "  2. 创建 Android 项目"
echo "  3. 构建 Android 应用"
echo "  4. 运行 Android 应用 (需要设备/模拟器)"
echo "  5. 打包 Android 应用 (APK)"
echo "  6. 完整构建流程 (创建+构建+打包)"
echo "  0. 退出"
echo ""

read -p "请输入选项 (0-6): " choice

case $choice in
    1)
        echo ""
        echo "[信息] 启动开发模式..."
        briefcase dev
        ;;
    2)
        echo ""
        echo "[信息] 创建 Android 项目..."
        briefcase create android
        ;;
    3)
        echo ""
        echo "[信息] 构建 Android 应用..."
        briefcase build android
        ;;
    4)
        echo ""
        echo "[信息] 运行 Android 应用..."
        echo "[提示] 请确保 Android 设备/模拟器已连接"
        echo ""
        briefcase run android
        ;;
    5)
        echo ""
        echo "[信息] 打包 Android 应用..."
        briefcase package android --format apk
        ;;
    6)
        echo ""
        echo "[信息] 执行完整构建流程..."
        briefcase create android
        briefcase build android
        briefcase package android --format apk
        echo ""
        echo "[成功] 构建完成！"
        ;;
    0)
        echo "退出"
        exit 0
        ;;
    *)
        echo "[错误] 无效选项"
        exit 1
        ;;
esac

echo ""
echo "[信息] 操作完成"
echo ""
