"""
PC微信小程序批量解包脚本
使用 wxappUnpacker 解包所有已解密的小程序

使用方法:
    python auto_unpack.py

前置要求:
    1. 确保已安装 Node.js
    2. 已安装 npm 依赖: cd unpack/wxappUnpacker-master && npm install
    3. 已解密的小程序包放在同一目录下

工作流程:
    1. 扫描解密后的所有.wxapkg文件
    2. 调用wxappUnpacker进行解包
    3. 自动创建AppID目录
    4. 生成解包报告
"""

import os
import glob
import argparse
from pathlib import Path
import subprocess
import json


class WeChatUnpacker:
    """PC微信小程序批量解包器"""

    def __init__(self, unpacker_dir=None, input_dir=None, output_dir=None):
        """
        初始化解包器

        Args:
            unpacker_dir: wxappUnpacker 目录
            input_dir: 已解密的小程序包目录
            output_dir: 解包输出目录
        """
        # 默认路径配置
        self.script_dir = Path(__file__).parent.absolute()
        project_dir = self.script_dir.parent.parent

        self.unpacker_dir = unpacker_dir or str(project_dir / "wxappUnpacker-master")
        self.input_dir = input_dir or str(project_dir / "wxpack")
        self.output_dir = output_dir or str(project_dir / "unpacked")

        self.success = []
        self.failed = []

    def check_nodejs(self):
        """检查Node.js是否安装"""
        try:
            result = subprocess.run(
                ['node', '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                return True, result.stdout.strip()
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        return False, None

    def check_dependencies(self):
        """检查依赖是否安装"""
        pkg_json = os.path.join(self.unpacker_dir, 'package.json')
        node_modules = os.path.join(self.unpacker_dir, 'node_modules')

        if not os.path.exists(pkg_json):
            return False, "package.json 不存在"

        if not os.path.exists(node_modules):
            return False, "node_modules 不存在，请运行 npm install"

        return True, "OK"

    def ensure_dir(self, path):
        """确保目录存在"""
        if not os.path.exists(path):
            os.makedirs(path)

    def get_decrypted_packages(self):
        """
        获取所有已解密的小程序包

        Returns:
            list: 小程序包信息列表
        """
        packages = []
        search_pattern = os.path.join(self.input_dir, "*.wxapkg")

        for pkg_path in glob.glob(search_pattern):
            appid = os.path.basename(pkg_path).replace('.wxapkg', '')
            size = os.path.getsize(pkg_path)

            # 检查是否已解包
            pkg_output = os.path.join(self.output_dir, appid)
            already_unpacked = os.path.exists(os.path.join(pkg_output, 'app.js'))

            packages.append({
                'appid': appid,
                'path': pkg_path,
                'size': size,
                'already_unpacked': already_unpacked
            })

        # 按大小排序
        packages.sort(key=lambda x: x['size'], reverse=True)
        return packages

    def unpack_package(self, pkg_path, output_dir):
        """
        使用wxappUnpacker解包单个小程序

        Args:
            pkg_path: 小程序包路径
            output_dir: 输出目录

        Returns:
            tuple: (是否成功, 输出信息)
        """
        try:
            # 构建命令
            cmd = [
                'node',
                os.path.join(self.unpacker_dir, 'wuWxapkg.js'),
                pkg_path,
                '-o', output_dir
            ]

            # 运行解包
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=self.unpacker_dir
            )

            # 检查输出
            if result.returncode == 0:
                return True, result.stdout
            elif 'unpack done' in result.stdout.lower():
                return True, result.stdout
            elif 'Error' in result.stdout or 'Error' in result.stderr:
                return False, result.stderr or result.stdout
            else:
                return True, result.stdout  # 某些情况下returncode非0但实际成功

        except subprocess.TimeoutExpired:
            return False, "解包超时 (120秒)"
        except FileNotFoundError:
            return False, "Node.js未安装"
        except Exception as e:
            return False, str(e)

    def count_files(self, directory):
        """统计目录中的文件数量"""
        try:
            count = sum(1 for _ in os.walk(directory) for _ in _)
            return count
        except Exception:
            return 0

    def get_app_info(self, app_dir):
        """尝试获取小程序的基本信息"""
        info = {}

        # 尝试读取 app.json
        app_json = os.path.join(app_dir, 'app.json')
        if os.path.exists(app_json):
            try:
                with open(app_json, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    info['name'] = data.get('appname', data.get('projectname', '未知'))
                    info['pages'] = len(data.get('pages', []))
                    info['subpackages'] = len(data.get('subpackages', []))
            except Exception:
                pass

        # 尝试读取 app.js 获取更多信息
        app_js = os.path.join(app_dir, 'app.js')
        if os.path.exists(app_js):
            try:
                with open(app_js, 'r', encoding='utf-8') as f:
                    content = f.read()
                    info['hasApp'] = 'App({' in content
                    info['size'] = len(content)
            except Exception:
                pass

        return info

    def batch_unpack(self, skip_existing=True):
        """
        批量解包所有已解密的小程序

        Args:
            skip_existing: 是否跳过已解包的

        Returns:
            tuple: (成功列表, 失败列表)
        """
        print("=" * 70)
        print("📦 PC微信小程序批量解包工具")
        print("=" * 70)

        # 检查Node.js
        node_ok, node_version = self.check_nodejs()
        if not node_ok:
            print("❌ 错误: Node.js未安装或未正确配置")
            print("   请先安装 Node.js: https://nodejs.org/")
            return [], []

        print(f"\n✅ Node.js 版本: {node_version}")

        # 检查依赖
        deps_ok, deps_msg = self.check_dependencies()
        if not deps_ok:
            print(f"❌ 依赖检查失败: {deps_msg}")
            print(f"   请在 {self.unpacker_dir} 目录运行: npm install")
            return [], []

        print("✅ 依赖检查通过")

        # 准备工作
        self.ensure_dir(self.output_dir)

        # 获取所有已解密的包
        packages = self.get_decrypted_packages()

        if not packages:
            print("\n❌ 未找到已解密的小程序包")
            print("   请先运行解密脚本: python decrypt/auto_decrypt_gui.py")
            print(f"   搜索目录: {self.input_dir}")
            return [], []

        # 统计
        to_process = [p for p in packages if not (skip_existing and p['already_unpacked'])]
        skipped = [p for p in packages if skip_existing and p['already_unpacked']]

        print(f"\n📦 找到 {len(packages)} 个小程序包")
        if skipped:
            print(f"   (其中 {len(skipped)} 个已解包，将跳过)")

        print(f"\n   解包器: {self.unpacker_dir}")
        print(f"   输入目录: {self.input_dir}")
        print(f"   输出目录: {self.output_dir}")

        if not to_process:
            print("\n✅ 所有小程序都已解包完成！")
            return [], []

        print(f"\n🚀 开始解包 {len(to_process)} 个小程序...\n")

        # 解包统计
        self.success = []
        self.failed = []

        print(f"{'#':<4} {'AppID':<22} {'大小':>10} {'状态':<10} {'文件数':>8} {'名称':<15}")
        print("-" * 90)

        for i, pkg in enumerate(to_process, 1):
            appid = pkg['appid']
            path = pkg['path']
            size = pkg['size']

            # 为每个小程序创建单独的输出目录
            pkg_output_dir = os.path.join(self.output_dir, appid)
            self.ensure_dir(pkg_output_dir)

            print(f"{i:<4} {appid:<22} {size:>10,}", end=" ")

            # 执行解包
            result, message = self.unpack_package(path, pkg_output_dir)

            if result:
                # 统计输出文件数
                file_count = self.count_files(pkg_output_dir)

                # 获取小程序信息
                app_info = self.get_app_info(pkg_output_dir)
                app_name = app_info.get('name', '')[:15]

                print(f"{'✅ 成功':<10} {file_count:>8} {app_name:<15}")
                self.success.append((appid, file_count, app_info))
            else:
                print(f"{'❌ 失败':<10} {'':>8} {'':>15}")
                self.failed.append((appid, message))

        # 汇总
        self._print_summary()

        return self.success, self.failed

    def _print_summary(self):
        """打印汇总信息"""
        total = len(self.success) + len(self.failed)
        print("\n" + "=" * 70)
        print("📊 解包结果汇总")
        print("=" * 70)
        print(f"成功: {len(self.success)}/{total}")
        print(f"失败: {len(self.failed)}/{total}")

        if self.success:
            print("\n✅ 成功解包的小程序:")
            for appid, count, info in self.success:
                name = info.get('name', '未知')
                pages = info.get('pages', 0)
                print(f"   • {appid}")
                print(f"     名称: {name}, 页面数: {pages}, 文件数: {count}")

        if self.failed:
            print("\n❌ 解包失败的小程序:")
            for appid, error in self.failed:
                print(f"   • {appid}: {error[:60]}")

        print(f"\n📁 输出目录: {self.output_dir}")
        print("=" * 70)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='PC微信小程序批量解包工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python auto_unpack.py
  python auto_unpack.py -i D:\\decrypted -o D:\\unpacked
  python auto_unpack.py --no-skip  # 不跳过已解包的

前置要求:
  1. 安装 Node.js: https://nodejs.org/
  2. 安装依赖: cd unpack/wxappUnpacker-master && npm install
  3. 已解密的小程序包放在同一目录下
        """
    )

    parser.add_argument('-i', '--input', dest='input_dir',
                        help='已解密的小程序包目录')
    parser.add_argument('-o', '--output', dest='output_dir',
                        help='解包输出目录')
    parser.add_argument('-u', '--unpacker', dest='unpacker_dir',
                        help='wxappUnpacker 目录')
    parser.add_argument('--no-skip', dest='skip_existing', action='store_false',
                        help='不跳过已解包的')
    parser.add_argument('-v', '--version', action='version', version='v1.0.0')

    args = parser.parse_args()

    # 创建解包器
    unpacker = WeChatUnpacker(
        unpacker_dir=args.unpacker_dir,
        input_dir=args.input_dir,
        output_dir=args.output_dir
    )

    # 执行解包
    success, failed = unpacker.batch_unpack(skip_existing=args.skip_existing)

    # 提示下一步
    if success:
        print("\n📝 下一步:")
        print("   1. 使用微信开发者工具打开解包后的目录:")
        print(f"      目录: {unpacker.output_dir}")
        print("   2. 选择要查看的小程序目录导入即可")


if __name__ == '__main__':
    main()
