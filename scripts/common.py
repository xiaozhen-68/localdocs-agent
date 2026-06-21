"""
管理脚本公共函数
提取重复代码，提高可维护性
"""
import os
import sys
import subprocess
import time
import socket
from pathlib import Path
from typing import Optional


def check_port_in_use(port: int) -> bool:
    """
    检查端口是否被占用

    Args:
        port: 端口号

    Returns:
        True 如果端口被占用，否则 False
    """
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0


def find_process_by_port(port: int) -> Optional[str]:
    """
    通过端口查找进程 ID

    Args:
        port: 端口号

    Returns:
        进程 ID 字符串，如果未找到返回 None
    """
    try:
        if sys.platform == 'win32':
            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True
            )
            for line in result.stdout.splitlines():
                if f':{port}' in line and 'LISTENING' in line:
                    return line.strip().split()[-1]
    except Exception:
        pass
    return None


def kill_process(pid: str) -> bool:
    """
    终止指定进程

    Args:
        pid: 进程 ID

    Returns:
        True 如果成功终止，否则 False
    """
    try:
        if sys.platform == 'win32':
            subprocess.run(['taskkill', '/PID', str(pid), '/F'],
                         capture_output=True)
        else:
            os.kill(int(pid), 9)
        return True
    except Exception:
        return False


def check_virtual_environment() -> bool:
    """
    检查虚拟环境是否存在

    Returns:
        True 如果虚拟环境存在，否则 False
    """
    venv_path = Path('venv') / 'Scripts' / 'python.exe'
    if sys.platform != 'win32':
        venv_path = Path('venv') / 'bin' / 'python'

    if venv_path.exists():
        print(f"  [OK] 虚拟环境存在: {venv_path}")
        return True
    else:
        print("  [FAIL] 虚拟环境不存在！")
        return False


def check_env_file() -> bool:
    """
    检查 .env 文件是否存在且配置正确

    Returns:
        True 如果配置文件存在，否则 False
    """
    env_path = Path('.env')
    if env_path.exists():
        print("  [OK] .env 配置文件存在")
        # 检查关键配置
        with open(env_path, 'r', encoding='utf-8') as f:
            content = f.read()
            if 'OPENAI_API_KEY' in content:
                # 检查是否有实际的 API Key
                for line in content.splitlines():
                    if line.startswith('OPENAI_API_KEY=') and len(line) > 20:
                        print("  [OK] API Key 已配置")
                        return True
                print("  [FAIL] API Key 未配置")
            else:
                print("  [FAIL] API Key 配置缺失")
        return True
    else:
        print("  [FAIL] .env 文件不存在！")
        return False


def check_dependencies() -> bool:
    """
    检查关键依赖是否已安装

    Returns:
        True 如果所有依赖都已安装，否则 False
    """
    deps = ['streamlit', 'langchain_core', 'chromadb']
    all_ok = True

    for dep in deps:
        try:
            result = subprocess.run(
                [sys.executable, '-c', f'import {dep}; print({dep}.__version__)'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                version = result.stdout.strip()
                print(f"  [OK] {dep}: {version}")
            else:
                print(f"  [FAIL] {dep}: 未安装")
                all_ok = False
        except Exception:
            print(f"  [FAIL] {dep}: 检查失败")
            all_ok = False

    return all_ok
