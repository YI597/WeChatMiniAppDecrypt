"""
PC微信小程序批量解密自动化脚本
使用GUI工具 UnpackMiniApp.exe 自动解密所有小程序

使用方法:
    python auto_decrypt_gui.py

前置要求:
    1. 安装 pywinauto: pip install pywinauto
    2. 下载 UnpackMiniApp.exe 并放在脚本同目录或修改 UNPACK_APP 路径
    3. 确保 PC 微信小程序缓存目录存在

工作原理:
    1. 自动扫描 PC 微信小程序缓存目录
    2. 启动 UnpackMiniApp.exe GUI工具
    3. 通过 pywinauto 自动化操作界面
    4. 逐个解密所有小程序包
    5. 输出到指定目录并验证结果
"""

import os
import sys
import glob
import time
import argparse
from pathlib import Path

try:
    from pywinauto import Application
    from pywinauto.win32defines import WM_CLOSE
except ImportError:
    print("❌ 错误: 请先安装 pywinauto")
    print("   运行: pip install pywinauto")
    sys.exit(1)


class WeChatDecryptor:
    """PC微信小程序批量解密器"""

    def __init__(self, unpack_app=None, applet_dir=None, output_dir=None):
        """
        初始化解密器

        Args:
            unpack_app: UnpackMiniApp.exe 路径
            applet_dir: 微信小程序缓存目录
            output_dir: 解密输出目录
        """
        # 默认路径配置
        self.script_dir = Path(__file__).parent.absolute()

        self.unpack_app = unpack_app or str(self.script_dir / "UnpackMiniApp.exe")
        self.applet_dir = applet_dir or self._get_default_applet_dir()
        self.output_dir = output_dir or str(self.script_dir.parent.parent / "wxpack")

        self.success = []
        self.failed = []

    def _get_default_applet_dir(self):
        """获取默认的小程序缓存目录"""
        user_doc = os.path.expanduser("~")
        default_dir = os.path.join(user_doc, "Documents", "WeChat Files", "Applet")
        if os.path.exists(default_dir):
            return default_dir
        # 备选路径
        alt_dir = os.path.join(user_doc, "WeChat Files", "Applet")
        if os.path.exists(alt_dir):
            return alt_dir
        return default_dir

    def close_existing_instances(self):
        """关闭已存在的UnpackMiniApp实例"""
        try:
            app = Application(backend='win32')
            app.connect(title='PC微信小程序一键解密 By:代码果')
            for w in app.windows():
                try:
                    w.send_message(WM_CLOSE)
                except Exception:
                    pass
            time.sleep(1)
            print("已关闭之前的实例")
        except Exception:
            pass

    def ensure_output_dir(self):
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            print(f"✅ 创建输出目录: {self.output_dir}")

    def get_all_packages(self):
        """
        获取所有 __APP__.wxapkg 文件列表

        Returns:
            list: 小程序包信息列表
        """
        packages = []
        search_pattern = os.path.join(self.applet_dir, "wx*", "*", "__APP__.wxapkg")

        for pkg_path in glob.glob(search_pattern):
            parts = pkg_path.split(os.sep)
            if len(parts) >= 3:
                appid = parts[-3]
                version = parts[-2]
                size = os.path.getsize(pkg_path)
                packages.append({
                    'appid': appid,
                    'version': version,
                    'path': pkg_path,
                    'size': size
                })

        # 按大小排序，大的先处理
        packages.sort(key=lambda x: x['size'], reverse=True)
        return packages

    def decrypt_package(self, app, pkg_path):
        """
        使用GUI工具解密单个小程序包

        Args:
            app: pywinauto Application对象
            pkg_path: 小程序包路径

        Returns:
            bool: 解密是否成功
        """
        try:
            # 连接到主窗口
            windows = app.windows(title='PC微信小程序一键解密 By:代码果', visible_only=True)
            if not windows:
                print("  ❌ 主窗口未找到")
                return False

            hwnd = windows[0].handle
            app = Application(backend='win32').connect(handle=hwnd)
            dlg = app.window(handle=hwnd)

            # 点击选择按钮
            select_btn = dlg.child_window(title='选择加密小程序包')
            select_btn.click()
            time.sleep(1.5)

            # 获取文件对话框
            open_dlg = app['打开']

            # 输入路径
            edit = open_dlg['Edit']
            edit.set_edit_text(pkg_path)
            time.sleep(0.3)

            # 按Enter确认
            edit.type_keys('{ENTER}')

            # 等待处理完成
            time.sleep(6)

            return True

        except Exception as e:
            print(f"  ❌ 解密出错: {e}")
            return False

    def check_output(self, appid):
        """
        检查解密输出

        Args:
            appid: 小程序AppID

        Returns:
            tuple: (是否成功, 文件大小, 文件头, 是否有效)
        """
        expected_file = os.path.join(self.output_dir, f"{appid}.wxapkg")
        if os.path.exists(expected_file):
            size = os.path.getsize(expected_file)
            with open(expected_file, 'rb') as f:
                header = f.read(4)
            # 有效的wxapkg文件头为 0xBE
            is_valid = header[0] == 0xBE
            return True, size, header.hex(), is_valid
        return False, 0, "", False

    def batch_decrypt(self):
        """
        批量解密所有小程序

        Returns:
            tuple: (成功列表, 失败列表)
        """
        print("=" * 70)
        print("🔓 PC微信小程序批量解密工具")
        print("=" * 70)

        # 检查解密工具
        if not os.path.exists(self.unpack_app):
            print(f"❌ 错误: 解密工具不存在: {self.unpack_app}")
            print("   请下载 UnpackMiniApp.exe 并放置在正确位置")
            print("   下载地址: https://github.com/xhiano/UnpackMiniApp")
            return [], []

        # 检查缓存目录
        if not os.path.exists(self.applet_dir):
            print(f"❌ 错误: 小程序缓存目录不存在: {self.applet_dir}")
            return [], []

        # 准备工作
        self.close_existing_instances()
        self.ensure_output_dir()

        # 获取所有包
        packages = self.get_all_packages()

        if not packages:
            print("❌ 未找到任何小程序包")
            print("   请确保已在PC微信中打开过小程序")
            print(f"   缓存目录: {self.applet_dir}")
            return [], []

        print(f"\n📦 找到 {len(packages)} 个小程序包\n")
        print(f"   解密工具: {self.unpack_app}")
        print(f"   缓存目录: {self.applet_dir}")
        print(f"   输出目录: {self.output_dir}")

        # 启动GUI工具
        print("\n🚀 启动 UnpackMiniApp.exe...")
        try:
            app = Application(backend='win32')
            app.start(self.unpack_app)
            time.sleep(2)
            print("✅ GUI工具已启动\n")
        except Exception as e:
            print(f"❌ 启动GUI工具失败: {e}")
            return [], []

        # 解密统计
        self.success = []
        self.failed = []

        print(f"{'#':<4} {'AppID':<22} {'版本':<6} {'大小':>10} {'状态':<10} {'输出大小':>10}")
        print("-" * 70)

        for i, pkg in enumerate(packages, 1):
            appid = pkg['appid']
            version = pkg['version']
            path = pkg['path']
            size = pkg['size']

            print(f"{i:<4} {appid:<22} v{version:<5} {size:>10,}", end=" ")

            # 执行解密
            result = self.decrypt_package(app, path)

            if result:
                # 检查输出
                found, out_size, header, valid = self.check_output(appid)
                if found and valid:
                    print(f"{'✅ 成功':<10} {out_size:>10,}  魔术头:{header[:4]}")
                    self.success.append((appid, out_size))
                elif found:
                    print(f"{'⚠️ 完成':<10} {out_size:>10,}  魔术头:{header[:4]}")
                    self.success.append((appid, out_size))
                else:
                    print(f"{'❌ 无输出':<10}")
                    self.failed.append(appid)
            else:
                print(f"{'❌ 失败':<10}")
                self.failed.append(appid)

        # 关闭GUI工具
        self._close_app(app)

        # 汇总
        self._print_summary()

        return self.success, self.failed

    def _close_app(self, app):
        """关闭应用程序"""
        try:
            for w in app.windows():
                try:
                    w.send_message(WM_CLOSE)
                except Exception:
                    pass
        except Exception:
            pass

    def _print_summary(self):
        """打印汇总信息"""
        total = len(self.success) + len(self.failed)
        print("\n" + "=" * 70)
        print("📊 解密结果汇总")
        print("=" * 70)
        print(f"成功: {len(self.success)}/{total}")
        print(f"失败: {len(self.failed)}/{total}")

        if self.success:
            print("\n✅ 成功解密的小程序:")
            for appid, size in self.success:
                print(f"   • {appid} ({size:,} bytes)")

        if self.failed:
            print("\n❌ 解密失败的小程序:")
            for appid in self.failed:
                print(f"   • {appid}")

        print(f"\n📁 输出目录: {self.output_dir}")
        print("=" * 70)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='PC微信小程序批量解密工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python auto_decrypt_gui.py
  python auto_decrypt_gui.py -o D:\\output
  python auto_decrypt_gui.py --applet "C:\\Users\\xxx\\Documents\\WeChat Files\\Applet"

前置要求:
  1. 安装 pywinauto: pip install pywinauto
  2. 下载 UnpackMiniApp.exe 并放在脚本同目录
  3. 确保 PC 微信小程序缓存目录存在
        """
    )

    parser.add_argument('-a', '--applet', dest='applet_dir',
                        help='小程序缓存目录路径')
    parser.add_argument('-o', '--output', dest='output_dir',
                        help='解密输出目录路径')
    parser.add_argument('-u', '--unpack', dest='unpack_app',
                        help='UnpackMiniApp.exe 路径')
    parser.add_argument('-v', '--version', action='version', version='v1.0.0')

    args = parser.parse_args()

    # 创建解密器
    decryptor = WeChatDecryptor(
        unpack_app=args.unpack_app,
        applet_dir=args.applet_dir,
        output_dir=args.output_dir
    )

    # 执行解密
    success, failed = decryptor.batch_decrypt()

    # 提示下一步
    if success:
        print("\n📝 下一步:")
        print("   1. 使用 wxappUnpacker 解包解密后的文件:")
        print("      cd unpack/wxappUnpacker-master")
        print("      node wuWxapkg.js <解密后的文件路径>")
        print("\n   2. 或使用自动化解包脚本:")
        print("      python unpack/auto_unpack.py")


if __name__ == '__main__':
    main()
