"""
项目配置管理
从环境变量加载配置，提供默认值和验证
"""
import os
from pathlib import Path
from typing import List

from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# 基础路径
BASE_DIR: Path = Path(__file__).parent

# LLM 配置
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com")
LLM_MODEL: str = os.getenv("LLM_MODEL", "deepseek-chat")
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0"))

# Embedding 配置
# 优先使用 API Embedding（与 LLM 共用 API，无需下载模型）
# 留空则回退到本地 HuggingFace 模型
EMBEDDING_API_MODEL: str = os.getenv("EMBEDDING_API_MODEL", "deepseek-chat")
EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-zh")
# 是否强制使用 API Embedding（跳过本地模型）
EMBEDDING_USE_API: bool = os.getenv("EMBEDDING_USE_API", "true").lower() == "true"

# 向量库配置
CHROMA_PERSIST_DIRECTORY: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")

# 文档配置
DOCUMENTS_DIRECTORY: str = os.getenv("DOCUMENTS_DIRECTORY", "./documents")
CHUNK_SIZE: int = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP: int = int(os.getenv("CHUNK_OVERLAP", "50"))

# 搜索配置
SEARCH_TOP_K: int = int(os.getenv("SEARCH_TOP_K", "3"))

# 支持的文件格式
SUPPORTED_EXTENSIONS: List[str] = [".md", ".txt", ".pdf", ".docx", ".xlsx"]


def validate_config() -> List[str]:
    """
    验证必要配置

    Returns:
        错误消息列表，如果配置有效则返回空列表
    """
    errors: List[str] = []
    if not OPENAI_API_KEY:
        errors.append("OPENAI_API_KEY 未设置")
    if not OPENAI_BASE_URL:
        errors.append("OPENAI_BASE_URL 未设置")
    if not EMBEDDING_MODEL:
        errors.append("EMBEDDING_MODEL 未设置")
    if CHUNK_SIZE <= 0:
        errors.append("CHUNK_SIZE 必须大于 0")
    if CHUNK_OVERLAP < 0:
        errors.append("CHUNK_OVERLAP 不能为负数")
    if SEARCH_TOP_K <= 0:
        errors.append("SEARCH_TOP_K 必须大于 0")
    return errors


def ensure_directories() -> None:
    """
    确保必要目录存在

    创建文档目录和向量库目录（如果不存在）
    """
    Path(DOCUMENTS_DIRECTORY).mkdir(parents=True, exist_ok=True)
    Path(CHROMA_PERSIST_DIRECTORY).mkdir(parents=True, exist_ok=True)
