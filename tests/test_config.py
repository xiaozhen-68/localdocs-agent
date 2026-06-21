"""
配置模块测试
"""
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestConfig(unittest.TestCase):
    """配置模块测试类"""

    def test_constants_defined(self):
        """测试常量是否正确定义"""
        from constants import (
            DEFAULT_PORT,
            DEFAULT_MAX_ITERATIONS,
            DEFAULT_CONTENT_TRUNCATE_LENGTH,
            DEFAULT_FILE_LINES,
            DEFAULT_SESSION_HISTORY_LIMIT
        )

        self.assertEqual(DEFAULT_PORT, 8501)
        self.assertEqual(DEFAULT_MAX_ITERATIONS, 6)
        self.assertEqual(DEFAULT_CONTENT_TRUNCATE_LENGTH, 200)
        self.assertEqual(DEFAULT_FILE_LINES, 50)
        self.assertEqual(DEFAULT_SESSION_HISTORY_LIMIT, 100)

    def test_validate_config_with_missing_api_key(self):
        """测试缺少 API Key 时的配置验证"""
        from config import validate_config

        with patch('config.OPENAI_API_KEY', ''):
            errors = validate_config()
            self.assertIn("OPENAI_API_KEY 未设置", errors)

    def test_validate_config_with_valid_config(self):
        """测试有效配置"""
        from config import validate_config

        with patch('config.OPENAI_API_KEY', 'test_key'), \
             patch('config.OPENAI_BASE_URL', 'https://api.test.com'), \
             patch('config.EMBEDDING_MODEL', 'test-model'):
            errors = validate_config()
            self.assertEqual(len(errors), 0)

    def test_validate_config_with_invalid_chunk_size(self):
        """测试无效的 CHUNK_SIZE"""
        from config import validate_config

        with patch('config.OPENAI_API_KEY', 'test_key'), \
             patch('config.OPENAI_BASE_URL', 'https://api.test.com'), \
             patch('config.EMBEDDING_MODEL', 'test-model'), \
             patch('config.CHUNK_SIZE', -1):
            errors = validate_config()
            self.assertIn("CHUNK_SIZE 必须大于 0", errors)

    def test_ensure_directories(self):
        """测试目录创建"""
        from config import ensure_directories, DOCUMENTS_DIRECTORY, CHROMA_PERSIST_DIRECTORY
        from pathlib import Path

        # 确保目录存在
        ensure_directories()

        # 验证目录存在
        self.assertTrue(Path(DOCUMENTS_DIRECTORY).exists())
        self.assertTrue(Path(CHROMA_PERSIST_DIRECTORY).exists())


class TestConstants(unittest.TestCase):
    """常量模块测试类"""

    def test_all_constants_are_positive(self):
        """测试所有数值常量为正数"""
        from constants import (
            DEFAULT_PORT,
            DEFAULT_MAX_ITERATIONS,
            DEFAULT_CONTENT_TRUNCATE_LENGTH,
            DEFAULT_FILE_LINES,
            DEFAULT_SESSION_HISTORY_LIMIT,
            DEFAULT_SEARCH_TOP_K,
            DEFAULT_CHUNK_SIZE,
            DEFAULT_CHUNK_OVERLAP
        )

        self.assertGreater(DEFAULT_PORT, 0)
        self.assertGreater(DEFAULT_MAX_ITERATIONS, 0)
        self.assertGreater(DEFAULT_CONTENT_TRUNCATE_LENGTH, 0)
        self.assertGreater(DEFAULT_FILE_LINES, 0)
        self.assertGreater(DEFAULT_SESSION_HISTORY_LIMIT, 0)
        self.assertGreater(DEFAULT_SEARCH_TOP_K, 0)
        self.assertGreater(DEFAULT_CHUNK_SIZE, 0)
        self.assertGreaterEqual(DEFAULT_CHUNK_OVERLAP, 0)


if __name__ == '__main__':
    unittest.main()
