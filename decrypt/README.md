# PC微信小程序解密工具使用说明

> ⚠️ **推荐使用 v2.0 优化版**: `auto_decrypt_gui_v2.py` - 解决"访问小程序界面"问题

## 目录

- [简介](#简介)
- [版本对比](#版本对比)
- [工作原理](#工作原理)
- [前置要求](#前置要求)
- [安装步骤](#安装步骤)
- [使用方法](#使用方法)
- [常见问题](#常见问题)
- [故障排除](#故障排除)

## 简介

PC 微信小程序批量解密工具，通过 GUI 自动化方式绕过微信小程序的 wxid 加密限制。

### 核心特性

- 🔄 **全自动化** - 无需手动操作，一键批量解密
- 🔓 **绕过wxid限制** - 使用 GUI 工具自动处理 wxid 问题
- 📊 **详细日志** - 实时显示解密进度和结果
- ✅ **结果验证** - 自动验证解密后的文件格式

## 版本对比

| 特性 | v1.0 (标准版) | v2.0 (优化版) |
|------|---------------|---------------|
| 文件 | `auto_decrypt_gui.py` | `auto_decrypt_gui_v2.py` |
| 重试机制 | ❌ | ✅ 3次 |
| 智能延迟 | ❌ | ✅ |
| 截图调试 | ❌ | ✅ `--debug` |
| 详细日志 | ❌ | ✅ |
| 错误恢复 | ❌ | ✅ |
| 跳过已解密 | ❌ | ✅ |
| 诊断工具 | ❌ | ✅ `diagnose.py` |

**推荐使用 v2.0**，特别是遇到"访问小程序界面"问题时。

## 工作原理

### PC微信小程序加密机制

PC版微信小程序使用 AES-CBC + XOR 双重加密：

```
┌─────────────────────────────────────────────────┐
│              PC微信小程序加密                      │
├─────────────────────────────────────────────────┤
│                                                 │
│   原始wxapkg ──► AES-CBC解密 ──► XOR转换 ──► 加密wxapkg
│                                                 │
│   加密wxapkg ──► XOR转换 ──► AES-CBC解密 ──► 原始wxapkg
│                                                 │
└─────────────────────────────────────────────────┘
```

### 传统方法的局限性

命令行解密工具需要输入正确的 `wxid`（微信用户ID），但：

1. 用户通常不知道自己的 wxid
2. wxid 难以通过常规手段获取
3. 错误的 wxid 会导致解密失败

### GUI自动化方案

本工具采用 GUI 自动化方案：

1. 启动 `UnpackMiniApp.exe` GUI工具
2. 使用 `pywinauto` 模拟用户操作
3. GUI工具内部自动处理 wxid 问题
4. 自动保存解密后的文件

```
┌──────────────────────────────────────────────────────────────┐
│                    GUI自动化解密流程                           │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│   Python脚本 ──► pywinauto ──► UnpackMiniApp.exe ──► 输出文件  │
│       │              │              │                        │
│       │              │              ├── 选择文件按钮           │
│       │              │              ├── 自动识别wxid           │
│       │              │              └── 保存解密文件           │
│       │              │                                          │
│       └── 控制流程   └── 模拟GUI操作                             │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

## 前置要求

### 必需环境

- **操作系统**: Windows 10/11 (必需GUI环境)
- **Python**: 3.7 或更高版本
- **Node.js**: 14 或更高版本 (用于后续解包)
- **PC微信**: 已安装并使用过小程序

### Python依赖

```bash
pip install pywinauto
```

### 外部工具

**UnpackMiniApp.exe** - PC微信小程序解密GUI工具

下载链接: https://github.com/xhiano/UnpackMiniApp

## 安装步骤

### 第一步：克隆或下载本仓库

```bash
git clone https://github.com/error818/WeChatMiniAppDecrypt.git
cd WeChatMiniAppDecrypt
```

### 第二步：安装Python依赖

```bash
pip install pywinauto
```

### 第三步：下载解密工具

1. 访问 https://github.com/xhiano/UnpackMiniApp
2. 下载最新版本的 `UnpackMiniApp.exe`
3. 将其放置在项目目录 `decrypt/UnpackMiniApp.exe`

### 第四步：验证安装

```bash
python decrypt/auto_decrypt_gui.py --help
```

如果显示帮助信息，说明安装成功。

## 使用方法

### 推荐用法 (v2.0)

```bash
# 1. 先诊断问题
cd decrypt
python diagnose.py

# 2. 使用优化版解密
python auto_decrypt_gui_v2.py --debug
```

### v2.0 高级用法

```bash
# 启用调试截图
python auto_decrypt_gui_v2.py --debug

# 自定义重试次数
python auto_decrypt_gui_v2.py --retries 5

# 指定参数
python auto_decrypt_gui_v2.py -a "C:\路径" -o "D:\输出" -u "D:\工具.exe"

# 组合使用
python auto_decrypt_gui_v2.py --debug --retries 5 -o "D:\output"
```

### 标准版用法 (v1.0)

```bash
# 基本用法
python decrypt/auto_decrypt_gui.py

# 高级用法
python decrypt/auto_decrypt_gui.py -a "C:\路径" -o "D:\输出" -u "D:\工具.exe"
```

### 执行流程

1. **初始化阶段**
   ```
   🔓 PC微信小程序批量解密工具
   ─────────────────────────────────────────
   ✅ 创建输出目录
   🔍 扫描小程序缓存目录
   📦 找到 N 个小程序包
   ```

2. **解密阶段**
   ```
   🚀 启动 UnpackMiniApp.exe...
   ✅ GUI工具已启动

   #   AppID                版本      大小         状态      输出大小
   ─────────────────────────────────────────────────────────────────────
   1   wx5b97b0686831c076  v8        3,665,040   ✅ 成功   3,665,040
   2   wx106b6b04278acec4  v12       1,852,963   ✅ 成功   1,852,963
   ...
   ```

3. **汇总阶段**
   ```
   📊 解密结果汇总
   ─────────────────────────────────────────
   成功: 13/13
   ✅ 成功解密的小程序:
      • wx5b97b0686831c076 (3,665,040 bytes)
      • wx106b6b04278acec4 (1,852,963 bytes)
      ...
   ```

## 常见问题

### Q0: 遇到"访问小程序界面"问题？

**A**: 这是最常见的问题，使用 v2.0 优化版解决：

```bash
# 步骤1: 诊断
cd decrypt
python diagnose.py

# 步骤2: 使用优化版
python auto_decrypt_gui_v2.py --debug
```

如果仍有问题，查看 [运行问题与注意事项](../docs/运行问题与注意事项.md)

### Q1: 解密工具无法启动？

**A**: 检查以下几项：

1. `UnpackMiniApp.exe` 是否存在
2. 路径是否正确
3. 是否为可执行文件（不是快捷方式）

```bash
# 验证文件存在
dir decrypt\UnpackMiniApp.exe
```

### Q2: 提示"找不到小程序包"？

**A**: 确保：

1. PC微信已登录并打开过小程序
2. 小程序缓存目录存在
3. 目录路径正确

```bash
# 默认缓存目录
C:\Users\<用户名>\Documents\WeChat Files\Applet\
```

### Q3: 解密成功但输出文件无效？

**A**: 可能原因：

1. 网络问题导致解密中断
2. GUI工具响应超时
3. 等待时间不足

**解决方案**：增加等待时间或重试

### Q4: pywinauto 导入失败？

**A**: 安装 pywinauto：

```bash
pip install pywinauto
```

如果安装失败，尝试更新 pip：

```bash
python -m pip install --upgrade pip
pip install pywinauto
```

## 故障排除

### 问题诊断清单

```
□ 1. 检查 Python 版本 (需要 3.7+)
   python --version

□ 2. 检查 pywinauto 安装
   python -c "import pywinauto; print('OK')"

□ 3. 检查 UnpackMiniApp.exe 存在
   dir decrypt\UnpackMiniApp.exe

□ 4. 检查小程序缓存目录
   dir "C:\Users\<用户名>\Documents\WeChat Files\Applet\"

□ 5. 检查输出目录权限
   mkdir test_dir
```

### 手动解密

如果自动化脚本失败，可以手动操作：

1. 打开 `UnpackMiniApp.exe`
2. 点击"选择加密小程序包"
3. 浏览到 `__APP__.wxapkg` 文件
4. 选择输出目录
5. 点击解密

### 获取帮助

如果仍有问题，请提交 Issue：

1. 操作系统版本
2. Python 版本
3. 完整的错误信息
4. 操作步骤描述

## 相关链接

- [UnpackMiniApp 项目](https://github.com/xhiano/UnpackMiniApp)
- [wxappUnpacker 项目](https://github.com/qwerty472123/wxappUnpacker)
- [pywinauto 文档](https://pywinauto.readthedocs.io/)

## 下一步

解密完成后，使用 `auto_unpack.py` 进行解包：

```bash
python unpack/auto_unpack.py
```
