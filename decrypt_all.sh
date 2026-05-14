#!/bin/bash

# ============================================================
# PC微信小程序批量解包脚本 (Linux/macOS)
# ============================================================
# 注意: Linux/macOS 无法使用GUI自动化解密
#       请使用Windows进行解密，或手动解密后再使用此脚本
# ============================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "============================================================"
echo "         PC微信小程序批量解包脚本"
echo "============================================================"
echo ""

# 检查Node.js
echo "[1/3] 检查Node.js环境..."
if ! command -v node &> /dev/null; then
    echo "❌ 错误: Node.js未安装"
    echo "   请先安装Node.js"
    echo "   下载地址: https://nodejs.org/"
    exit 1
fi
NODE_VERSION=$(node --version)
echo "✅ Node.js版本: $NODE_VERSION"

# 检查依赖
echo ""
echo "[2/3] 检查解包器依赖..."
if [ ! -d "unpack/wxappUnpacker-master/node_modules" ]; then
    echo "   正在安装依赖..."
    cd unpack/wxappUnpacker-master
    npm install
    cd "$SCRIPT_DIR"
fi
echo "✅ 依赖检查完成"

# 创建目录
echo ""
echo "[3/3] 准备输出目录..."
mkdir -p wxpack
mkdir -p unpacked
echo "✅ 目录准备完成"

echo ""
echo "============================================================"
echo "                    开始解包小程序"
echo "============================================================"
echo ""

# 运行解包脚本
python3 unpack/auto_unpack.py

echo ""
echo "============================================================"
echo "                    操作完成"
echo "============================================================"
echo ""
echo "📁 解包文件位置: $SCRIPT_DIR/unpacked/"
echo ""
echo "📝 下一步:"
echo "   1. 使用微信开发者工具打开源码目录"
echo "   2. 导入 unpacked/ 下的任意小程序目录"
echo ""
