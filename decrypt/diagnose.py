"""
PC微信小程序 - 界面访问诊断工具 v1.0
=====================================
专门用于诊断和解决"访问小程序界面"问题

功能:
1. 检测微信客户端状态
2. 检测UnpackMiniApp.exe状态
3. 诊断界面元素
4. 提供手动修复建议

使用方法:
    python diagnose.py
"""

import os
import subprocess
from pathlib import Path


def print_header(title):
    """打印标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def check_wechat_running():
    """检查微信是否运行"""
    print("\n[1/6] 检查微信客户端状态...")
    try:
        result = subprocess.run(['tasklist'], capture_output=True, text=True)
        if 'WeChat.exe' in result.stdout:
            print("  ✅ 微信正在运行")
            return True
        else:
            print("  ⚠️  微信未运行")
            print("\n  💡 解决方案: 请先启动微信并登录")
            return False
    except Exception as e:
        print(f"  ❌ 检查失败: {e}")
        return False


def check_unpack_app():
    """检查UnpackMiniApp.exe"""
    print("\n[2/6] 检查 UnpackMiniApp.exe...")

    script_dir = Path(__file__).parent
    possible_paths = [
        script_dir / "UnpackMiniApp.exe",
        script_dir.parent / "UnpackMiniApp.exe",
        Path("D:/工具箱/UnpackMiniApp.exe"),
        Path("C:/Program Files/UnpackMiniApp/UnpackMiniApp.exe"),
    ]

    for path in possible_paths:
        if path.exists():
            size = path.stat().st_size
            print(f"  ✅ 找到: {path}")
            print(f"     大小: {size:,} bytes")
            return str(path)

    print("  ❌ 未找到 UnpackMiniApp.exe")
    print("\n  💡 解决方案:")
    print("     1. 下载: https://github.com/xhiano/UnpackMiniApp")
    print("     2. 放置到脚本同目录或 decrypt 目录")
    print("     3. 确保文件名为 UnpackMiniApp.exe")
    return None


def check_applet_dir():
    """检查小程序缓存目录"""
    print("\n[3/6] 检查小程序缓存目录...")

    user_doc = os.path.expanduser("~")
    possible_dirs = [
        os.path.join(user_doc, "Documents", "WeChat Files", "Applet"),
        os.path.join(user_doc, "WeChat Files", "Applet"),
    ]

    found_dirs = []
    for d in possible_dirs:
        if os.path.exists(d):
            # 统计子目录数量
            try:
                subdirs = [x for x in os.listdir(d) if x.startswith('wx')]
                print(f"  ✅ 找到: {d}")
                print(f"     小程序数量: {len(subdirs)}")
                found_dirs.append(d)
            except Exception as e:
                print(f"  ⚠️  目录存在但无法访问: {e}")

    if not found_dirs:
        print("  ❌ 未找到小程序缓存目录")
        print("\n  💡 解决方案:")
        print("     1. 打开微信PC版")
        print("     2. 访问几个小程序")
        print("     3. 等待小程序缓存完成")

    return found_dirs


def check_pywinauto():
    """检查pywinauto安装"""
    print("\n[4/6] 检查 pywinauto...")

    try:
        import pywinauto
        print(f"  ✅ pywinauto 已安装 (版本: {pywinauto.__version__})")

        # 检查是否支持win32后端
        try:
            from pywinauto import Application
            Application(backend='win32')
            print("  ✅ win32 后端可用")
            return True
        except Exception as e:
            print(f"  ⚠️ win32 后端问题: {e}")
            return False

    except ImportError:
        print("  ❌ pywinauto 未安装")
        print("\n  💡 解决方案:")
        print("     运行: pip install pywinauto")
        return False


def diagnose_window_elements():
    """诊断窗口元素"""
    print("\n[5/6] 诊断窗口元素...")

    try:
        from pywinauto import Application

        # 尝试连接UnpackMiniApp
        try:
            app = Application(backend='win32')
            app.connect(title='PC微信小程序一键解密 By:代码果')
            print("  ✅ 已连接到 UnpackMiniApp 窗口")
        except Exception:
            print("  ⚠️  UnpackMiniApp 未运行 (这是正常的，如果还没启动)")
            print("\n  💡 请手动启动 UnpackMiniApp.exe 然后再诊断")
            return None

        # 列出窗口控件
        try:
            dlg = app.window(title='PC微信小程序一键解密 By:代码果')
            children = dlg.children()

            print(f"\n  找到 {len(children)} 个控件:")
            for i, child in enumerate(children[:10]):
                try:
                    ctrl_type = child.class_name()
                    title = child.window_text()[:30] if child.window_text() else ""
                    print(f"    {i + 1}. [{ctrl_type}] {title}")
                except Exception:
                    pass

            if len(children) > 10:
                remaining = len(children) - 10
                print(f"    ... 还有 {remaining} 个控件")

        except Exception as e:
            print(f"  ❌ 枚举控件失败: {e}")

    except ImportError:
        print("  ⚠️  pywinauto 未安装，跳过诊断")


def check_permissions():
    """检查权限"""
    print("\n[6/6] 检查权限...")

    script_dir = Path(__file__).parent

    # 检查脚本目录写权限
    try:
        test_file = script_dir / ".write_test"
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        print("  ✅ 脚本目录有写权限")
    except Exception:
        print("  ⚠️  脚本目录可能没有写权限")
        print("     考虑以管理员身份运行")

    # 检查解密工具目录
    unpack_dir = script_dir.parent
    try:
        test_file = unpack_dir / ".write_test"
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        print("  ✅ 解密目录有写权限")
    except Exception:
        print("  ⚠️  解密目录可能没有写权限")


def print_manual_fix_guide():
    """打印手动修复指南"""
    print_header("📋 常见问题修复指南")

    print("""
【问题1】无法获取wxid
────────────────────
原因: 微信授权过期或网络问题

解决方案:
  1. 关闭微信PC客户端
  2. 重新打开并扫码登录
  3. 访问任意小程序完成授权
  4. 再次运行解密工具


【问题2】界面元素定位失败
────────────────────
原因: 微信版本变化导致控件ID不同

解决方案:
  1. 更新微信到最新版本
  2. 或手动修改脚本中的控件名称
  3. 使用 --debug 参数启用截图调试


【问题3】解密后无法解包
────────────────────
原因: 解密参数(key)获取失败

解决方案:
  1. 确保已访问过该小程序
  2. 检查网络连接
  3. 尝试重新访问小程序


【问题4】提示"文件格式错误"
────────────────────
原因: 微信加密算法更新

解决方案:
  1. 检查UnpackMiniApp是否为最新版本
  2. 关注 GitHub 获取更新
  3. 或手动查找新的解密key
""")


def print_next_steps():
    """打印下一步"""
    print_header("🚀 下一步操作")

    print("""
1. 运行优化版解密工具:
   cd decrypt
   python auto_decrypt_gui_v2.py --debug

2. 如果仍然失败:
   - 尝试手动操作一次 UnpackMiniApp.exe
   - 确认界面上的按钮文字是否匹配

3. 获取帮助:
   - 查看 docs/运行问题与注意事项.md
   - 查看 docs/常见问题FAQ.md
   - 提交 Issue: https://github.com/YI597/WeChatMiniAppDecrypt/issues
""")


def main():
    print("\n" + "=" * 60)
    print("  🔍 PC微信小程序解密 - 界面访问诊断工具")
    print("  =" * 60)

    # 执行诊断
    wechat_ok = check_wechat_running()
    unpack_path = check_unpack_app()
    dirs = check_applet_dir()
    pywinauto_ok = check_pywinauto()
    diagnose_window_elements()
    check_permissions()

    # 总结
    print_header("📊 诊断总结")

    all_ok = wechat_ok and unpack_path and dirs and pywinauto_ok

    if all_ok:
        print("\n  ✅ 所有检查通过! 可以运行解密工具了")
        print("     运行: python decrypt/auto_decrypt_gui_v2.py --debug")
    else:
        print("\n  ⚠️  部分检查未通过，请根据上述提示修复后再试")

    # 修复指南
    print_manual_fix_guide()
    print_next_steps()


if __name__ == '__main__':
    main()
