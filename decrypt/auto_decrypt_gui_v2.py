"""
PC微信小程序批量解密工具 - 优化版 v2.0
==========================================
解决"访问小程序界面"问题，增强稳定性

优化内容:
1. 增加重试机制 (3次重试)
2. 智能延迟等待 (界面加载检测)
3. 截图调试功能
4. 详细的日志输出
5. 错误恢复机制

使用方法:
    python auto_decrypt_gui_v2.py

前置要求:
    1. 安装 pywinauto: pip install pywinauto
    2. 下载 UnpackMiniApp.exe 并放在脚本同目录
    3. 确保 PC 微信小程序缓存目录存在
"""

import os
import sys
import glob
import time
import argparse
import logging
from pathlib import Path
from datetime import datetime

try:
    from pywinauto import Application
    from pywinauto.win32defines import WM_CLOSE
except ImportError:
    print("\n" + "=" * 60)
    print("❌ 错误: 请先安装 pywinauto")
    print("   运行: pip install pywinauto")
    print("=" * 60)
    sys.exit(1)


# 配置日志
def setup_logging(log_dir=None):
    """设置日志系统"""
    if log_dir is None:
        log_dir = os.path.join(os.path.dirname(__file__), "logs")
    os.makedirs(log_dir, exist_ok=True)

    log_file = os.path.join(log_dir, f"decrypt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s [%(levelname)s] %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return log_file


class WeChatDecryptorV2:
    """PC微信小程序批量解密器 - 优化版"""

    # 可配置的延迟时间（秒）
    DELAYS = {
        'app_start': 3,        # 启动应用后等待
        'button_click': 1.5,   # 点击按钮后等待
        'file_dialog': 1,     # 文件对话框响应
        'enter_key': 0.5,     # 按Enter后等待
        'process': 8,         # 处理一个包的时间
        'retry_wait': 2,       # 重试前等待
        'window_check': 1,    # 检查窗口存在
    }

    def __init__(self, unpack_app=None, applet_dir=None, output_dir=None,
                 max_retries=3, debug_screenshots=False):
        """
        初始化解密器 v2

        Args:
            unpack_app: UnpackMiniApp.exe 路径
            applet_dir: 微信小程序缓存目录
            output_dir: 解密输出目录
            max_retries: 最大重试次数
            debug_screenshots: 是否保存调试截图
        """
        self.script_dir = Path(__file__).parent.absolute()
        self.debug_dir = self.script_dir / "debug"
        self.debug_screenshots = debug_screenshots

        if self.debug_screenshots:
            os.makedirs(self.debug_dir, exist_ok=True)

        self.unpack_app = unpack_app or str(self.script_dir / "UnpackMiniApp.exe")
        self.applet_dir = applet_dir or self._get_default_applet_dir()
        self.output_dir = output_dir or str(self.script_dir.parent.parent / "wxpack")

        self.max_retries = max_retries
        self.success = []
        self.failed = []
        self.skipped = []

        logging.info("解密器初始化完成")
        logging.info(f"  - 解密工具: {self.unpack_app}")
        logging.info(f"  - 小程序目录: {self.applet_dir}")
        logging.info(f"  - 输出目录: {self.output_dir}")
        logging.info(f"  - 最大重试: {max_retries}")

    def _get_default_applet_dir(self):
        """获取默认的小程序缓存目录"""
        user_doc = os.path.expanduser("~")
        paths_to_try = [
            os.path.join(user_doc, "Documents", "WeChat Files", "Applet"),
            os.path.join(user_doc, "WeChat Files", "Applet"),
        ]
        for path in paths_to_try:
            if os.path.exists(path):
                logging.info(f"找到小程序目录: {path}")
                return path
        logging.warning(f"未找到小程序目录，使用默认: {paths_to_try[0]}")
        return paths_to_try[0]

    def _save_debug_screenshot(self, name):
        """保存调试截图"""
        if not self.debug_screenshots:
            return
        try:
            from PIL import ImageGrab
            screenshot = ImageGrab.grab()
            filename = os.path.join(self.debug_dir, f"{name}_{int(time.time())}.png")
            screenshot.save(filename)
            logging.debug(f"保存截图: {filename}")
        except ImportError:
            logging.debug("需要PIL来保存截图: pip install pillow")
        except Exception as e:
            logging.debug(f"截图保存失败: {e}")

    def _wait_for_window(self, app, title, timeout=10, check_interval=0.5):
        """
        等待窗口出现

        Args:
            app: Application对象
            title: 窗口标题
            timeout: 超时时间(秒)
            check_interval: 检查间隔

        Returns:
            bool: 窗口是否出现
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                windows = app.windows(title=title, visible_only=True)
                if windows:
                    logging.debug(f"窗口 '{title}' 已出现")
                    return True
            except Exception as e:
                logging.debug(f"检查窗口时出错: {e}")
            time.sleep(check_interval)
        logging.warning(f"窗口 '{title}' 在 {timeout} 秒内未出现")
        return False

    def close_existing_instances(self):
        """关闭已存在的UnpackMiniApp实例"""
        try:
            logging.info("检查已存在的实例...")
            app = Application(backend='win32')
            app.connect(title='PC微信小程序一键解密 By:代码果')
            for w in app.windows():
                try:
                    w.send_message(WM_CLOSE)
                    logging.info("已关闭之前的实例")
                except Exception:
                    pass
            time.sleep(1)
        except Exception:
            logging.debug("没有发现已存在的实例")

    def ensure_output_dir(self):
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logging.info(f"创建输出目录: {self.output_dir}")

    def get_all_packages(self):
        """获取所有 __APP__.wxapkg 文件列表"""
        packages = []
        search_pattern = os.path.join(self.applet_dir, "wx*", "*", "__APP__.wxapkg")

        logging.info(f"搜索小程序包: {search_pattern}")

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

        packages.sort(key=lambda x: x['size'], reverse=True)
        logging.info(f"找到 {len(packages)} 个小程序包")
        return packages

    def _decrypt_single_attempt(self, app, pkg_path):
        """
        单次解密尝试

        Returns:
            tuple: (是否成功, 错误信息)
        """
        try:
            # 保存操作前截图
            self._save_debug_screenshot("before_decrypt")

            # 连接到主窗口
            windows = app.windows(title='PC微信小程序一键解密 By:代码果', visible_only=True)
            if not windows:
                return False, "主窗口未找到"

            hwnd = windows[0].handle
            app_conn = Application(backend='win32').connect(handle=hwnd)
            dlg = app_conn.window(handle=hwnd)

            logging.debug(f"找到主窗口，开始解密: {pkg_path}")

            # 点击选择按钮
            select_btn = dlg.child_window(title='选择加密小程序包')
            if not select_btn.exists():
                return False, "选择按钮未找到"
            select_btn.click()
            time.sleep(self.DELAYS['button_click'])

            logging.debug("已点击选择按钮")

            # 等待文件对话框
            self._save_debug_screenshot("file_dialog")
            time.sleep(self.DELAYS['file_dialog'])

            # 获取文件对话框
            try:
                open_dlg = app_conn['打开']
            except Exception as e:
                return False, f"文件对话框未出现: {e}"

            # 输入路径
            edit = open_dlg['Edit']
            edit.set_edit_text(pkg_path)
            time.sleep(self.DELAYS['enter_key'])

            # 按Enter确认
            edit.type_keys('{ENTER}')
            logging.debug("已提交文件路径")

            # 等待处理
            time.sleep(self.DELAYS['process'])

            self._save_debug_screenshot("after_decrypt")

            return True, ""

        except Exception as e:
            logging.error(f"解密过程出错: {e}")
            self._save_debug_screenshot("error")
            return False, str(e)

    def decrypt_package(self, app, pkg_path, appid):
        """
        解密单个小程序包 (带重试机制)

        Args:
            app: pywinauto Application对象
            pkg_path: 小程序包路径
            appid: 小程序ID

        Returns:
            bool: 解密是否成功
        """
        for attempt in range(1, self.max_retries + 1):
            logging.info(f"[{appid}] 第 {attempt}/{self.max_retries} 次尝试")

            success, error = self._decrypt_single_attempt(app, pkg_path)

            if success:
                logging.info(f"[{appid}] 解密尝试成功")
                return True

            logging.warning(f"[{appid}] 尝试 {attempt} 失败: {error}")

            if attempt < self.max_retries:
                wait_time = self.DELAYS['retry_wait'] * attempt
                logging.info(f"[{appid}] 等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)

        logging.error(f"[{appid}] 全部 {self.max_retries} 次尝试均失败")
        return False

    def check_output(self, appid):
        """检查解密输出"""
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
        """批量解密所有小程序"""
        print("\n" + "=" * 70)
        print("🔓 PC微信小程序批量解密工具 v2.0 (优化版)")
        print("   解决访问小程序界面问题")
        print("=" * 70)

        # 检查解密工具
        if not os.path.exists(self.unpack_app):
            print(f"\n❌ 错误: 解密工具不存在: {self.unpack_app}")
            print("   请下载 UnpackMiniApp.exe")
            print("   地址: https://github.com/xhiano/UnpackMiniApp")
            return [], []

        # 检查缓存目录
        if not os.path.exists(self.applet_dir):
            print(f"\n❌ 错误: 小程序缓存目录不存在: {self.applet_dir}")
            return [], []

        # 准备工作
        self.close_existing_instances()
        self.ensure_output_dir()

        # 获取所有包
        packages = self.get_all_packages()

        if not packages:
            print("\n❌ 未找到任何小程序包")
            print("   请确保已在PC微信中打开过小程序")
            print(f"   缓存目录: {self.applet_dir}")
            return [], []

        print(f"\n📦 找到 {len(packages)} 个小程序包\n")
        print(f"   🔧 解密工具: {self.unpack_app}")
        print(f"   📁 缓存目录: {self.applet_dir}")
        print(f"   📤 输出目录: {self.output_dir}")
        print(f"   🔄 最大重试: {self.max_retries}")

        if self.debug_screenshots:
            print(f"   📷 调试截图: {self.debug_dir}")

        # 启动GUI工具
        print("\n🚀 启动 UnpackMiniApp.exe...")
        try:
            app = Application(backend='win32')
            app.start(self.unpack_app)
            time.sleep(self.DELAYS['app_start'])

            # 等待主窗口
            if not self._wait_for_window(app, 'PC微信小程序一键解密 By:代码果'):
                print("❌ 无法找到主窗口，请检查程序是否正常启动")
                return [], []

            self._save_debug_screenshot("app_started")
            print("✅ GUI工具已启动\n")
        except Exception as e:
            print(f"❌ 启动GUI工具失败: {e}")
            logging.error(f"启动失败: {e}")
            return [], []

        # 解密统计
        self.success = []
        self.failed = []

        print(f"{'#':<4} {'AppID':<22} {'版本':<6} {'大小':>10} {'状态':<12} {'详情'}")
        print("-" * 85)

        for i, pkg in enumerate(packages, 1):
            appid = pkg['appid']
            version = pkg['version']
            path = pkg['path']
            size = pkg['size']

            print(f"{i:<4} {appid:<22} v{version:<5} {size:>10,}", end=" ")

            # 检查是否已解密过
            if self._is_already_decrypted(appid, size):
                print(f"{'⏭️ 跳过':<12} 已存在相同文件")
                self.skipped.append(appid)
                continue

            # 执行解密
            result = self.decrypt_package(app, path, appid)

            if result:
                # 检查输出
                found, out_size, header, valid = self.check_output(appid)
                if found and valid:
                    print(f"{'✅ 成功':<12} {out_size:>10,} 头:{header[:4]}")
                    self.success.append((appid, out_size))
                elif found:
                    print(f"{'⚠️ 完成':<12} {out_size:>10,} 头:{header[:4]}")
                    self.success.append((appid, out_size))
                else:
                    print(f"{'❌ 无输出':<12}")
                    self.failed.append(appid)
            else:
                print(f"{'❌ 失败':<12} 已重试{self.max_retries}次")
                self.failed.append(appid)

            # 每个包之间稍作等待
            time.sleep(0.5)

        # 关闭GUI工具
        self._close_app(app)

        # 汇总
        self._print_summary()

        return self.success, self.failed

    def _is_already_decrypted(self, appid, original_size):
        """检查是否已经解密过"""
        expected_file = os.path.join(self.output_dir, f"{appid}.wxapkg")
        if os.path.exists(expected_file):
            output_size = os.path.getsize(expected_file)
            # 如果输出文件比原始大很多，说明已解密
            if output_size > original_size * 1.5:
                return True
        return False

    def _close_app(self, app):
        """关闭应用程序"""
        try:
            logging.info("关闭GUI工具...")
            for w in app.windows():
                try:
                    w.send_message(WM_CLOSE)
                except Exception:
                    pass
        except Exception as e:
            logging.debug(f"关闭时出错: {e}")

    def _print_summary(self):
        """打印汇总信息"""
        total = len(self.success) + len(self.failed)
        skipped = len(self.skipped)

        print("\n" + "=" * 70)
        print("📊 解密结果汇总")
        print("=" * 70)
        print(f"✅ 成功: {len(self.success)}/{total}")
        print(f"❌ 失败: {len(self.failed)}/{total}")
        if skipped > 0:
            print(f"⏭️ 跳过: {skipped} (已解密)")

        if self.success:
            print(f"\n✅ 成功解密的小程序 ({len(self.success)} 个):")
            for appid, size in self.success[:10]:  # 只显示前10个
                print(f"   • {appid} ({size:,} bytes)")
            if len(self.success) > 10:
                print(f"   ... 还有 {len(self.success) - 10} 个")

        if self.failed:
            print(f"\n❌ 解密失败的小程序 ({len(self.failed)} 个):")
            for appid in self.failed:
                print(f"   • {appid}")
            print("\n💡 提示: 失败可能原因:")
            print("   1. 微信版本不兼容")
            print("   2. 小程序未在微信中访问过")
            print("   3. 需要管理员权限运行")

        print(f"\n📁 输出目录: {self.output_dir}")
        print(f"📁 调试截图: {self.debug_dir}" if self.debug_screenshots else "")
        print("=" * 70)

        # 保存失败列表
        if self.failed:
            failed_file = os.path.join(self.output_dir, "failed_list.txt")
            with open(failed_file, 'w') as f:
                f.write(f"# 解密失败列表 - {datetime.now()}\n")
                for appid in self.failed:
                    f.write(f"{appid}\n")
            print(f"\n💾 失败列表已保存: {failed_file}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='PC微信小程序批量解密工具 v2.0 (优化版)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python auto_decrypt_gui_v2.py
  python auto_decrypt_gui_v2.py -o D:\\output
  python auto_decrypt_gui_v2.py --debug  # 启用截图调试
  python auto_decrypt_gui_v2.py --retries 5  # 增加重试次数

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
    parser.add_argument('-r', '--retries', dest='max_retries', type=int, default=3,
                        help='最大重试次数 (默认: 3)')
    parser.add_argument('--debug', action='store_true',
                        help='启用调试截图')
    parser.add_argument('-v', '--version', action='version', version='v2.0.0')

    args = parser.parse_args()

    # 设置日志
    log_file = setup_logging()
    logging.info("=" * 60)
    logging.info("解密工具 v2.0 启动")
    logging.info("=" * 60)

    # 创建解密器
    decryptor = WeChatDecryptorV2(
        unpack_app=args.unpack_app,
        applet_dir=args.applet_dir,
        output_dir=args.output_dir,
        max_retries=args.max_retries,
        debug_screenshots=args.debug
    )

    # 执行解密
    success, failed = decryptor.batch_decrypt()

    # 保存结果到日志
    logging.info(f"解密完成: 成功={len(success)}, 失败={len(failed)}")
    logging.info(f"日志文件: {log_file}")

    # 提示下一步
    if success:
        print("\n📝 下一步:")
        print("   1. 使用 wxappUnpacker 解包:")
        print("      cd unpack/wxappUnpacker-master")
        print("      node wuWxapkg.js <文件路径>")
        print("\n   2. 或使用自动化解包:")
        print("      python unpack/auto_unpack.py")


if __name__ == '__main__':
    main()
