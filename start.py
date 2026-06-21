#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地文档助手 Agent - 一键启动脚本

功能：
- 检查虚拟环境
- 验证配置文件
- 检查端口占用
- 检查依赖
- 启动 Streamlit 应用
"""
import sys
import subprocess
import time
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from scripts.common import (
    check_virtual_environment,
    check_env_file,
    check_dependencies,
    check_port_in_use,
    find_process_by_port,
    kill_process
)
from constants import DEFAULT_PORT


def main() -> bool:
    """
    主函数，执行启动流程

    Returns:
        True 如果启动成功，否则 False
    """
    print("=" * 50)
    print("  本地文档助手 Agent - 一键启动脚本")
    print("=" * 50)
    print()

    # 检查虚拟环境
    print("[1/4] 检查虚拟环境...")
    if not check_virtual_environment():
        print("\n请先创建虚拟环境：")
        print("  python -m venv venv")
        print("  venv\\Scripts\\activate")
        print("  pip install -r requirements.txt")
        return False

    # 检查 .env 文件
    print("\n[2/4] 检查配置文件...")
    if not check_env_file():
        print("\n请创建 .env 文件并配置你的 API Key")
        return False

    # 检查端口
    print("\n[3/4] 检查端口状态...")
    port = DEFAULT_PORT
    if check_port_in_use(port):
        print(f"  [WARN] 端口 {port} 已被占用！")
        pid = find_process_by_port(port)
        if pid:
            print(f"  发现进程 PID: {pid}")
            response = input("  是否要关闭现有实例并重新启动？(y/n): ")
            if response.lower() != 'y':
                print("启动已取消。")
                return False

            print("  正在关闭现有实例...")
            if kill_process(pid):
                print(f"  [OK] 进程 {pid} 已成功终止")
                time.sleep(2)
            else:
                print(f"  [FAIL] 终止进程 {pid} 失败")
                return False
    else:
        print(f"  [OK] 端口 {port} 空闲")

    # 检查依赖
    print("\n[4/4] 检查关键依赖...")
    if not check_dependencies():
        print("\n缺少关键依赖，请运行：pip install -r requirements.txt")
        return False

    # 启动应用
    print("\n" + "=" * 50)
    print("  正在启动应用...")
    print("=" * 50)
    print()
    print(f"  访问地址: http://localhost:{port}")
    print("  按 Ctrl+C 可以停止应用")
    print()
    print("=" * 50)

    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'app.py',
            f'--server.port={port}',
            '--server.address=0.0.0.0'
        ])
    except KeyboardInterrupt:
        print("\n应用已停止。")
        return True
    except Exception as e:
        print(f"\n启动失败: {e}")
        return False

    return True


if __name__ == '__main__':
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n启动已取消。")
        sys.exit(0)
