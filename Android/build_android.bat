@echo off
chcp 65001 >nul
echo ============================================
echo    ChatOnline Android 构建脚本
echo ============================================
echo.

REM 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请确保 Python 已安装并添加到 PATH
    pause
    exit /b 1
)

REM 检查虚拟环境
if not exist "venv" (
    echo [信息] 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate

REM 安装依赖
echo [信息] 安装依赖...
pip install -q --upgrade pip
pip install -q -r requirements.txt

echo.
echo ============================================
echo    请选择操作:
echo ============================================
echo.
echo  1. 开发模式运行 (桌面测试)
echo  2. 创建 Android 项目
echo  3. 构建 Android 应用
echo  4. 运行 Android 应用 (需要设备/模拟器)
echo  5. 打包 Android 应用 (APK)
echo  6. 完整构建流程 (创建+构建+打包)
echo  0. 退出
echo.
set /p choice="请输入选项 (0-6): "

if "%choice%"=="1" goto dev
if "%choice%"=="2" goto create
if "%choice%"=="3" goto build
if "%choice%"=="4" goto run
if "%choice%"=="5" goto package
if "%choice%"=="6" goto full
if "%choice%"=="0" goto end

echo [错误] 无效选项
pause
goto end

:dev
echo.
echo [信息] 启动开发模式...
briefcase dev
goto end

:create
echo.
echo [信息] 创建 Android 项目...
briefcase create android
goto end

:build
echo.
echo [信息] 构建 Android 应用...
briefcase build android
goto end

:run
echo.
echo [信息] 运行 Android 应用...
echo [提示] 请确保 Android 设备/模拟器已连接
echo.
briefcase run android
goto end

:package
echo.
echo [信息] 打包 Android 应用...
briefcase package android --format apk
goto end

:full
echo.
echo [信息] 执行完整构建流程...
briefcase create android
if errorlevel 1 goto error
briefcase build android
if errorlevel 1 goto error
briefcase package android --format apk
if errorlevel 1 goto error
echo.
echo [成功] 构建完成！
goto end

:error
echo.
echo [错误] 构建过程中出现错误
goto end

:end
echo.
echo [信息] 操作完成
echo.
pause
