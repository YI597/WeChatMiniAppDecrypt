# 常见问题 FAQ

## 目录

- [基础问题](#基础问题)
- [解密问题](#解密问题)
- [解包问题](#解包问题)
- [使用问题](#使用问题)
- [技术问题](#技术问题)

---

## 基础问题

### Q: 这个工具是干什么用的？

**A:** 本工具用于解密和解包 PC 版微信小程序。通过它可以将微信小程序的反编译包还原为可读的源代码，方便学习和小程序分析。

### Q: 支持 Mac 或 Linux 吗？

**A:**
- **解密脚本**: 仅支持 Windows，因为使用了 Windows GUI 自动化 (pywinauto)
- **解包脚本**: 支持 Windows/Mac/Linux，需要 Node.js 环境

### Q: 可以解密任何小程序吗？

**A:** 理论上可以解密所有使用相同加密方式的 PC 微信小程序。但需要注意：
- 仅适用于 PC 版微信小程序
- 需要是小程序首次在当前设备打开过
- 不支持手机版微信小程序

### Q: 解密后的源码完整吗？

**A:** 大部分情况下是完整的，但可能有以下限制：
- 某些混淆的代码可能无法完全还原
- 部分第三方组件可能被压缩
- 云开发相关的代码可能需要额外处理

---

## 解密问题

### Q: 提示 "找不到 UnpackMiniApp.exe"？

**A:** 请确保：
1. 已下载 [UnpackMiniApp](https://github.com/xhiano/UnpackMiniApp)
2. 将 `UnpackMiniApp.exe` 放在 `decrypt/` 目录下
3. 文件名正确（不是快捷方式）

**解决方案:**
```bash
# 验证文件存在
dir decrypt\UnpackMiniApp.exe

# 如果不存在，下载并放置
git clone https://github.com/xhiano/UnpackMiniApp.git temp
copy temp\UnpackMiniApp.exe decrypt\
rmdir temp /s /q
```

### Q: 提示 "pywinauto 导入失败"？

**A:** 需要安装 pywinauto：

```bash
pip install pywinauto
```

如果安装失败，尝试：
```bash
# 更新 pip
python -m pip install --upgrade pip

# 再次安装
pip install pywinauto
```

### Q: GUI 自动化失败，提示 "找不到窗口"？

**A:** 可能原因：
1. UnpackMiniApp.exe 窗口未正确打开
2. 窗口标题不匹配
3. 需要管理员权限

**解决方案:**
1. 手动打开 UnpackMiniApp.exe 测试是否正常
2. 关闭杀毒软件或将其加入白名单
3. 尝试以管理员身份运行

### Q: 解密成功但文件无效？

**A:** 检查：
1. 输出文件大小是否合理
2. 文件头是否为 0xBE (可用十六进制编辑器查看)
3. 是否有文件写入权限

### Q: 如何只解密单个包？

**A:** 可以修改脚本中的 `get_all_packages()` 函数，或手动使用 UnpackMiniApp.exe：

1. 打开 UnpackMiniApp.exe
2. 点击"选择加密小程序包"
3. 选择单个 `__APP__.wxapkg` 文件
4. 选择输出目录
5. 点击解密

---

## 解包问题

### Q: 提示 "Node.js 未安装"？

**A:** 需要安装 Node.js：

1. 访问 https://nodejs.org/
2. 下载 LTS 版本（推荐 v18+）
3. 安装并重启终端

验证安装：
```bash
node --version
npm --version
```

### Q: npm install 失败？

**A:** 尝试以下解决方案：

**方案1: 清理缓存后重装**
```bash
cd unpack/wxappUnpacker-master
npm cache clean --force
rmdir /s /q node_modules
npm install
```

**方案2: 使用淘宝镜像**
```bash
npm config set registry https://registry.npmmirror.com
npm install
```

**方案3: 单独安装依赖**
```bash
cd unpack/wxappUnpacker-master
npm install cheerio css-tree cssbeautify escodegen esprima js-beautify uglify-es vm2
```

### Q: 解包报错 "分包检测"？

**A:** 这是正常的，说明该小程序使用了分包。

**解决方案:**
```bash
# 使用 -s 参数指定主包目录
node wuWxapkg.js sub-package.wxapkg -s=D:\path\to\main-package
```

### Q: 解包后文件是空的？

**A:** 可能原因：
1. 未正确解密（请先解密再解包）
2. 文件损坏
3. wxappUnpacker 版本过旧

**验证解密是否正确:**
```bash
# 检查文件头，应为 0xBE
xxd -l 4 your-file.wxapkg
```

### Q: 解包超时？

**A:** 大型小程序解包可能需要较长时间。

**解决方案:**
1. 增加超时时间（修改脚本中的 timeout 参数）
2. 单独解包大文件
3. 使用命令行直接运行 wxappUnpacker

---

## 使用问题

### Q: 微信开发者工具无法导入？

**A:** 尝试以下步骤：

1. **检查目录结构**: 确保包含 `app.js` 或 `app.json`
2. **使用AppID**: 填写正确的 AppID (如 wx5b97b0686831c076)
3. **修改配置**: 删除或修改 `project.config.json` 中的冲突配置

**手动创建配置文件:**
```json
// project.config.json
{
  "description": "项目配置文件",
  "packOptions": {
    "ignore": []
  },
  "setting": {
    "bundle": false,
    "userConfirmedBundleSwitch": false,
    "urlCheck": true,
    "scopeDataCheck": false,
    "coverView": true,
    "es6": true,
    "postcss": true,
    "compileHotReLoad": false,
    "lazyloadPlaceholderEnable": false,
    "preloadBackgroundData": false,
    "minified": true,
    "autoAudits": false,
    "newFeature": false,
    "uglifyFileName": false,
    "uploadWithSourceMap": true,
    "useIsolateContext": true,
    "nodeModules": false,
    "enhance": true,
    "useMultiFrameRuntime": true,
    "useApiHook": true,
    "useApiHostProcess": true,
    "showShadowRootInWxmlPanel": true,
    "packNpmManually": false,
    "enableEngineNative": false,
    "packNpmRelationList": [],
    "minifyWXSS": true
  },
  "compileType": "miniprogram",
  "libVersion": "2.25.0",
  "appid": "",
  "projectname": "decrypted-miniapp",
  "condition": {}
}
```

### Q: 解包后样式文件 .wxss 为空？

**A:** 这可能是因为：
1. 样式被压缩到 `app-wxss.js` 中
2. 微信开发者工具可以自动处理

**解决方案:**
1. 直接用微信开发者工具打开
2. 工具会自动还原样式
3. 或检查 `app-wxss.js` 文件

### Q: 如何找到特定的小程序？

**A:** 小程序缓存目录结构：
```
C:\Users\<用户名>\Documents\WeChat Files\Applet\
├── wx<随机ID>/           # AppID
│   ├── <版本号>/
│   │   └── __APP__.wxapkg
```

可以通过查看以下方式确认：
1. 在微信中打开小程序，查看"关于"页面
2. 使用微信小程序助手类工具
3. 根据目录大小判断（通常越大的越重要）

---

## 技术问题

### Q: PC微信小程序用什么加密？

**A:** PC版微信小程序使用 AES-CBC + XOR 双重加密：

```
原始数据 → AES-CBC解密 → XOR转换 → 解密后数据
```

密钥和IV是固定的，但需要正确的wxid进行初始化。

### Q: 为什么需要GUI自动化？

**A:** 因为解密需要正确的 wxid，而：
1. wxid 不容易获取
2. 命令行工具需要手动输入
3. UnpackMiniApp.exe 可以自动处理 wxid

GUI 自动化让这个过程完全自动化。

### Q: 解包原理是什么？

**A:** wxappUnpacker 的解包原理：

1. **解析Header**: 读取14字节文件头，获取文件列表位置
2. **解析文件列表**: 获取所有文件名、偏移量、大小
3. **提取文件**: 从数据段提取所有文件内容
4. **还原结构**: 还原为标准的微信小程序项目结构
5. **反混淆**: 处理被混淆的JS、CSS、WXML代码

### Q: 安全问题？

**A:** 本工具仅用于学习研究，请注意：

1. 🔒 不要用于商业目的
2. 🔒 尊重开发者版权
3. 🔒 不要传播解密的源码
4. 🔒 仅在本地环境中使用

---

## 获取帮助

如果遇到其他问题：

1. 查看 [完整使用指南](完整使用指南.md)
2. 查看 [技术原理说明](技术原理说明.md)
3. 提交 [GitHub Issue](https://github.com/error818/WeChatMiniAppDecrypt/issues)
4. 提供以下信息：
   - 操作系统版本
   - Python/Node.js 版本
   - 完整的错误信息
   - 复现步骤
