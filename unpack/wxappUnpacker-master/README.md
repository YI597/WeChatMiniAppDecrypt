# wxappUnpacker 说明

本目录中的 `wxappUnpacker-master` 目录包含 [wxappUnpacker](https://github.com/qwerty472123/wxappUnpacker) 项目的核心文件。

## 来源

wxappUnpacker 是一个开源的微信小程序解包工具，由 [@qwerty472123](https://github.com/qwerty472123) 开发。

- **原始项目**: https://github.com/qwerty472123/wxappUnpacker
- **许可证**: GPL-3.0

## 本项目中的修改

我们添加了以下修复：

### wuConfig.js 修复

**问题**: 在处理分包时可能出现 `TypeError: subPackage.pages is not iterable` 错误

**修复**:
```javascript
// 原始代码 (第49行)
for (let page of subPackage.pages) {

// 修复后
if (!subPackage.pages) subPackage.pages = [];
for (let page of subPackage.pages) {
```

## 安装

首次使用需要安装依赖：

```bash
cd unpack/wxappUnpacker-master
npm install
```

## 使用

### 通过自动化脚本 (推荐)

```bash
python unpack/auto_unpack.py
```

### 手动使用

```bash
# 解包单个文件
node wuWxapkg.js /path/to/decrypted.wxapkg

# 解包分包
node wuWxapkg.js sub-package.wxapkg -s=/path/to/main-package

# 查看帮助
node wuWxapkg.js --help
```

## 参数说明

| 参数 | 说明 |
|-----|------|
| `-o` | 只解包，不执行后续处理 |
| `-d` | 不删除中间文件 |
| `-s=<目录>` | 指定主包目录（用于分包） |

## 相关链接

- [wxappUnpacker GitHub](https://github.com/qwerty472123/wxappUnpacker)
- [作者博客](https://blog.csdn.net/qq_41650666)
- [详细使用教程](https://blog.csdn.net/qq_41650666/article/details/106560737)
