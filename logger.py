"""
日志配置模块
提供统一的日志记录功能，支持敏感信息脱敏
"""
import logging
import sys
import re
from pathlib import Path
from typing import Literal

# 日志级别类型
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class SensitiveDataFilter(logging.Filter):
    """
    敏感数据脱敏过滤器

    过滤日志中的敏感信息，如 API Key、密码等
    """

    def __init__(self) -> None:
        super().__init__()
        # 匹配各种格式的 API Key
        self.patterns = [
            (r'sk-[\w]{32,}', '***API_KEY***'),  # OpenAI/DeepSeek API Key
            (r'password[=:]\s*\S+', 'password=***'),  # 密码
            (r'token[=:]\s*\S+', 'token=***'),  # Token
        ]

    def filter(self, record: logging.LogRecord) -> bool:
        """
        过滤日志记录中的敏感信息

        Args:
            record: 日志记录对象

        Returns:
            True 表示记录应该被输出
        """
        if isinstance(record.msg, str):
            for pattern, replacement in self.patterns:
                record.msg = re.sub(pattern, replacement, record.msg)
        return True


def setup_logger(
    name: str = "localdocs",
    level: LogLevel = "INFO"
) -> logging.Logger:
    """
    配置并返回日志记录器

    Args:
        name: 日志记录器名称
        level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)

    Returns:
        配置好的日志记录器
    """
    # 创建日志目录
    log_dir: Path = Path("./logs")
    log_dir.mkdir(exist_ok=True)

    # 创建日志记录器
    logger: logging.Logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # 避免重复添加处理器
    if logger.handlers:
        return logger

    # 敏感数据脱敏过滤器
    sensitive_filter: SensitiveDataFilter = SensitiveDataFilter()

    # 控制台处理器
    console_handler: logging.StreamHandler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_format: logging.Formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    console_handler.setFormatter(console_format)
    console_handler.addFilter(sensitive_filter)

    # 文件处理器
    file_handler: logging.FileHandler = logging.FileHandler(
        log_dir / f"{name}.log",
        encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_format: logging.Formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(file_format)
    file_handler.addFilter(sensitive_filter)

    # 错误文件处理器
    error_handler: logging.FileHandler = logging.FileHandler(
        log_dir / f"{name}_error.log",
        encoding="utf-8"
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_format)
    error_handler.addFilter(sensitive_filter)

    # 添加处理器
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)

    return logger


# 默认日志记录器
logger: logging.Logger = setup_logger()
