#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地文档助手 Agent - 状态检查脚本

功能：
- 检查虚拟环境状态
- 检查配置文件
- 检查端口占用
- 检查依赖版本
"""
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from scripts.common import (
    check_virtual_environment,
    check_env_file,
    check_dependencies,
    check_port_in_use,
    find_process_by_port
)
from constants import DEFAULT_PORT


def main() -> bool:
    """
    主函数，检查应用状态

    Returns:
        True 如果所有检查通过，否则 False
    """
    print("=" * 50)
    print("  本地文档助手 Agent - 状态检查")
    print("=" * 50)
    print()

    results = []

    # 检查虚拟环境
    print("[1/4] 检查虚拟环境...")
    results.append(("虚拟环境", check_virtual_environment()))

    # 检查 .env 文件
    print("\n[2/4] 检查配置文件...")
    results.append(("配置文件", check_env_file()))

    # 检查端口
    print("\n[3/4] 检查端口状态...")
    port = DEFAULT_PORT
    if check_port_in_use(port):
        print(f"  [INFO] 端口 {port} 正在使用")
        pid = find_process_by_port(port)
        if pid:
            print(f"  进程 PID: {pid}")
        results.append(("端口状态", True))  # 端口被占用是正常状态
    else:
        print(f"  [OK] 端口 {port} 空闲")
        results.append(("端口状态", True))

    # 检查依赖
    print("\n[4/4] 检查依赖版本...")
    results.append(("依赖检查", check_dependencies()))

    # 汇总结果
    print("\n" + "=" * 50)
    print("  状态汇总")
    print("=" * 50)
    for name, passed in results:
        status = "通过" if passed else "失败"
        print(f"  {name}: {status}")

    all_passed = all(r[1] for r in results)
    if all_passed:
        print("\n✓ 所有检查通过！")
        # 提供操作建议
        if check_port_in_use(port):
            print(f"\n应用正在运行中，访问地址: http://localhost:{port}")
        else:
            print("\n应用未运行，可以使用 start.py 启动")
    else:
        print("\n✗ 部分检查失败，请查看上方详情。")

    return all_passed


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n检查已取消。")
        sys.exit(0)
    except Exception as e:
        print(f"\n发生错误: {e}")
        sys.exit(1)
