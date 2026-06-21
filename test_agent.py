"""
简单的测试脚本
"""
import os
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from config import validate_config, ensure_directories


def test_config():
    """测试配置"""
    print("测试配置验证...")
    errors = validate_config()
    if errors:
        print("配置错误:")
        for error in errors:
            print(f"  - {error}")
        return False
    print("✓ 配置验证通过")
    return True


def test_directories():
    """测试目录创建"""
    print("\n测试目录创建...")
    try:
        ensure_directories()
        print("✓ 目录创建成功")
        return True
    except Exception as e:
        print(f"✗ 目录创建失败: {e}")
        return False


def test_imports():
    """测试模块导入"""
    print("\n测试模块导入...")
    modules = [
        "langchain",
        "chromadb",
        "sentence_transformers",
        "streamlit",
        "dotenv"
    ]

    all_ok = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}")
        except ImportError:
            print(f"  ✗ {module} (未安装)")
            all_ok = False

    return all_ok


def main():
    """运行所有测试"""
    print("=" * 50)
    print("本地文档助手 Agent - 环境测试")
    print("=" * 50)

    results = []
    results.append(("配置验证", test_config()))
    results.append(("目录创建", test_directories()))
    results.append(("模块导入", test_imports()))

    print("\n" + "=" * 50)
    print("测试结果汇总:")
    for name, passed in results:
        status = "通过" if passed else "失败"
        print(f"  {name}: {status}")

    all_passed = all(r[1] for r in results)
    if all_passed:
        print("\n✓ 所有测试通过！可以启动应用了。")
    else:
        print("\n✗ 部分测试失败，请检查配置。")
        sys.exit(1)


if __name__ == "__main__":
    main()
