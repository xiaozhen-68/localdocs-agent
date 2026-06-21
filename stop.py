#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地文档助手 Agent - 关闭脚本

功能：
- 查找占用默认端口的进程
- 终止进程
- 验证端口释放
"""
import sys
import time
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from scripts.common import (
    check_port_in_use,
    find_process_by_port,
    kill_process
)
from constants import DEFAULT_PORT


def main() -> bool:
    """
    主函数，执行关闭流程

    Returns:
        True 如果关闭成功或端口未被占用，否则 False
    """
    print("=" * 50)
    print("  本地文档助手 Agent - 关闭脚本")
    print("=" * 50)
    print()

    port = DEFAULT_PORT

    # 查找进程
    print(f"[1/2] 检查端口 {port} 占用情况...")

    if not check_port_in_use(port):
        print(f"  [OK] 端口 {port} 未被占用")
        return True

    print(f"  [INFO] 端口 {port} 已被占用")

    print(f"\n[2/2] 查找并终止进程...")
    pid = find_process_by_port(port)
    if not pid:
        print(f"  [FAIL] 无法找到占用端口 {port} 的进程")
        return False

    print(f"  发现进程 PID: {pid}")

    if kill_process(pid):
        print(f"  [OK] 进程 {pid} 已成功终止")
    else:
        print(f"  [FAIL] 终止进程 {pid} 失败")
        return False

    # 验证
    print("\n验证端口状态...")
    time.sleep(2)

    # 再次检查
    pid_check = find_process_by_port(port)
    if pid_check:
        print(f"  [WARN] 端口 {port} 仍然被占用 (PID: {pid_check})")
        print("  可能需要手动关闭。")
        return False
    else:
        print(f"  [OK] 端口 {port} 已释放，应用已关闭。")
        return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n操作已取消。")
        sys.exit(0)
    except Exception as e:
        print(f"\n发生错误: {e}")
        sys.exit(1)
