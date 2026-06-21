"""
日志模块测试
"""
import os
import sys
import logging
import unittest
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))


class TestLogger(unittest.TestCase):
    """日志模块测试类"""

    def test_logger_creation(self):
        """测试日志记录器创建"""
        from logger import setup_logger

        test_logger = setup_logger(name="test_logger", level="DEBUG")
        self.assertIsInstance(test_logger, logging.Logger)
        self.assertEqual(test_logger.level, logging.DEBUG)

    def test_logger_with_different_levels(self):
        """测试不同日志级别"""
        from logger import setup_logger

        levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        for level in levels:
            test_logger = setup_logger(name=f"test_{level}", level=level)
            self.assertEqual(test_logger.level, getattr(logging, level))

    def test_sensitive_data_filter(self):
        """测试敏感数据过滤器"""
        from logger import SensitiveDataFilter
        import re

        filter_obj = SensitiveDataFilter()

        # 创建测试日志记录
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="API key: sk-1234567890abcdef1234567890abcdef",
            args=(),
            exc_info=None
        )

        # 应用过滤器
        result = filter_obj.filter(record)

        # 验证过滤器返回 True
        self.assertTrue(result)

        # 验证敏感信息被脱敏
        self.assertIn("***API_KEY***", record.msg)
        self.assertNotIn("sk-1234567890abcdef1234567890abcdef", record.msg)

    def test_log_directory_creation(self):
        """测试日志目录创建"""
        from logger import setup_logger

        # 创建日志记录器
        setup_logger(name="test_dir_logger")

        # 验证日志目录存在
        log_dir = Path("./logs")
        self.assertTrue(log_dir.exists())
        self.assertTrue(log_dir.is_dir())

    def test_multiple_handlers(self):
        """测试多个处理器"""
        from logger import setup_logger

        test_logger = setup_logger(name="test_handlers")

        # 应该有 3 个处理器：控制台、文件、错误文件
        self.assertGreaterEqual(len(test_logger.handlers), 1)


class TestSensitiveDataFilterEdgeCases(unittest.TestCase):
    """敏感数据过滤器边界情况测试"""

    def test_empty_message(self):
        """测试空消息"""
        from logger import SensitiveDataFilter

        filter_obj = SensitiveDataFilter()
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg="",
            args=(),
            exc_info=None
        )

        result = filter_obj.filter(record)
        self.assertTrue(result)
        self.assertEqual(record.msg, "")

    def test_normal_message(self):
        """测试正常消息"""
        from logger import SensitiveDataFilter

        filter_obj = SensitiveDataFilter()
        original_msg = "This is a normal log message"
        record = logging.LogRecord(
            name="test",
            level=logging.INFO,
            pathname="test.py",
            lineno=1,
            msg=original_msg,
            args=(),
            exc_info=None
        )

        result = filter_obj.filter(record)
        self.assertTrue(result)
        self.assertEqual(record.msg, original_msg)


if __name__ == '__main__':
    unittest.main()
