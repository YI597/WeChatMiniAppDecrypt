# 上传到 GitHub 指南

## 方法一：使用 GitHub 网页上传

如果不想使用命令行，可以手动上传：

1. 访问 https://github.com/new
2. 创建新仓库，名称为 `WeChatMiniAppDecrypt`
3. 选择 "Public" 或 "Private"
4. 不要勾选 "Initialize this repository with a README"
5. 点击 "Create repository"
6. 在 "push an existing repository from the command line" 部分复制命令
7. 在项目目录执行这些命令

## 方法二：使用命令行上传

### 前提条件

安装 GitHub CLI：
```bash
# Windows (使用 winget)
winget install GitHub.cli

# 或者下载安装包
# https://github.com/cli/cli/releases
```

### 步骤

```bash
# 1. 认证
gh auth login

# 2. 创建仓库
cd D:\github\WeChatMiniAppDecrypt
gh repo create WeChatMiniAppDecrypt --public --source=. --push
```

## 方法三：手动推送（已有仓库）

如果你已经有远程仓库设置：

```bash
cd D:\github\WeChatMiniAppDecrypt

# 添加远程仓库
git remote add origin https://github.com/error818/WeChatMiniAppDecrypt.git

# 推送
git branch -M main
git push -u origin main
```

## 验证上传成功

访问 https://github.com/error818/WeChatMiniAppDecrypt 查看仓库。
