@echo off
chcp 65001 > nul
echo ============================================================
echo         PC微信小程序批量解密与解包一键脚本
echo ============================================================
echo.

REM 设置工作目录
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM 检查Python
echo [1/4] 检查Python环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: Python未安装或未配置PATH
    echo    请先安装Python 3.7+
    echo    下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ✅ Python已安装

REM 检查Node.js
echo.
echo [2/4] 检查Node.js环境...
node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: Node.js未安装或未配置PATH
    echo    请先安装Node.js
    echo    下载地址: https://nodejs.org/
    pause
    exit /b 1
)
echo ✅ Node.js已安装

REM 检查UnpackMiniApp.exe
echo.
echo [3/4] 检查解密工具...
if not exist "decrypt\UnpackMiniApp.exe" (
    echo ⚠️  警告: UnpackMiniApp.exe 未找到
    echo    请下载: https://github.com/xhiano/UnpackMiniApp
    echo    并放置到 decrypt\UnpackMiniApp.exe
    echo.
    set /p CONTINUE=是否继续？(Y/N):
    if /i not "%CONTINUE%"=="Y" exit /b 1
) else (
    echo ✅ 解密工具已就位
)

REM 创建必要目录
echo.
echo [4/4] 创建输出目录...
if not exist "wxpack" mkdir wxpack
if not exist "unpacked" mkdir unpacked
echo ✅ 目录创建完成

echo.
echo ============================================================
echo                    开始解密小程序
echo ============================================================
echo.

REM 运行解密脚本
python decrypt\auto_decrypt_gui.py

if errorlevel 1 (
    echo.
    echo ❌ 解密过程中出现错误
    pause
    exit /b 1
)

echo.
echo ============================================================
echo                    开始解包小程序
echo ============================================================
echo.

REM 运行解包脚本
python unpack\auto_unpack.py

echo.
echo ============================================================
echo                    操作完成
echo ============================================================
echo.
echo 📁 解密文件位置: %SCRIPT_DIR%wxpack\
echo 📁 源码位置: %SCRIPT_DIR%unpacked\
echo.
echo 📝 下一步:
echo    1. 使用微信开发者工具打开源码目录
echo    2. 导入 unpacked\ 下的任意小程序目录
echo.
pause
