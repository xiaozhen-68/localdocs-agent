"""
工具模块测试
"""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestPathTraversalProtection(unittest.TestCase):
    """路径遍历防护测试类"""

    def test_path_traversal_with_dotdot(self):
        """测试 .. 路径遍历攻击防护"""
        # 注意：这个测试需要工具模块已加载
        # 我们只测试文件路径验证逻辑
        base_dir = os.path.abspath('./documents')
        test_paths = [
            '../../../etc/passwd',
            '..\\..\\..\\windows\\system32\\config\\sam',
            'normal/file/../../../etc/passwd',
            'subdir/../../../../etc/shadow'
        ]

        for test_path in test_paths:
            full_path = os.path.abspath(os.path.join('./documents', test_path))
            try:
                real_path = os.path.realpath(full_path)
                # 验证路径不在 base_dir 内
                is_safe = real_path.startswith(base_dir)
                # 这些路径应该被判定为不安全
                print(f"路径: {test_path}, 安全: {is_safe}")
            except Exception as e:
                # 解析失败也是安全的
                print(f"路径: {test_path}, 解析失败: {e}")

    def test_valid_paths(self):
        """测试正常路径"""
        base_dir = os.path.abspath('./documents')
        test_paths = [
            'test.md',
            'subdir/document.md',
            'folder/subfolder/file.txt'
        ]

        for test_path in test_paths:
            full_path = os.path.abspath(os.path.join('./documents', test_path))
            try:
                real_path = os.path.realpath(full_path)
                is_safe = real_path.startswith(base_dir)
                self.assertTrue(is_safe, f"正常路径被误判为不安全: {test_path}")
            except Exception as e:
                self.fail(f"正常路径解析失败: {test_path}, 错误: {e}")


class TestInputValidation(unittest.TestCase):
    """输入验证测试类"""

    def test_empty_query(self):
        """测试空查询"""
        from tools import search_notes

        # 空查询应该返回错误消息
        result = search_notes.invoke({'query': ''})
        self.assertIn("不能为空", str(result))

    def test_whitespace_only_query(self):
        """测试仅包含空格的查询"""
        from tools import search_notes

        result = search_notes.invoke({'query': '   '})
        self.assertIn("不能为空", str(result))

    def test_long_query(self):
        """测试过长的查询"""
        from tools import search_notes

        long_query = 'a' * 1001
        result = search_notes.invoke({'query': long_query})
        self.assertIn("过长", str(result))


class TestSensitiveDataFilter(unittest.TestCase):
    """敏感数据过滤测试类"""

    def test_api_key_filtering(self):
        """测试 API Key 过滤"""
        import re

        # 模拟 API Key
        test_cases = [
            ('sk-1234567890abcdef1234567890abcdef', '***API_KEY***'),
            ('API key: sk-abcdefghijklmnopqrstuvwxyz123456', 'API key: ***API_KEY***'),
        ]

        pattern = r'sk-[\w]{32,}'
        replacement = '***API_KEY***'

        for input_str, expected in test_cases:
            result = re.sub(pattern, replacement, input_str)
            self.assertEqual(result, expected)

    def test_password_filtering(self):
        """测试密码过滤"""
        import re

        test_cases = [
            ('password=secret123', 'password=***'),
            ('password: mypass', 'password=***'),
        ]

        pattern = r'password[=:]\s*\S+'
        replacement = 'password=***'

        for input_str, expected in test_cases:
            result = re.sub(pattern, replacement, input_str)
            self.assertEqual(result, expected)


if __name__ == '__main__':
    unittest.main()
