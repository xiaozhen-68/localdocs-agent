"""
Agent 工具定义
提供笔记搜索和文件读取功能
"""
import os
from typing import List, Tuple, Optional

from langchain.tools import tool
from langchain_community.vectorstores import Chroma

from config import (
    EMBEDDING_MODEL,
    EMBEDDING_API_MODEL,
    EMBEDDING_USE_API,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    CHROMA_PERSIST_DIRECTORY,
    SEARCH_TOP_K,
    DOCUMENTS_DIRECTORY
)
from logger import logger
from constants import DEFAULT_CONTENT_TRUNCATE_LENGTH, DEFAULT_FILE_LINES

# 初始化向量库（模块级别，但使用懒加载）
embedding = None
vectorstore: Optional[Chroma] = None


def _load_embedding():
    """
    加载 Embedding 模型

    优先使用 API Embedding（OpenAIEmbeddings，与 LLM 共用 DeepSeek API），
    无需下载本地模型，彻底解决 HuggingFace 网络问题。

    Returns:
        Embeddings 实例

    Raises:
        RuntimeError: 加载失败
    """
    global embedding

    if embedding is not None:
        return embedding

    # 方式 1：API Embedding（推荐，无需下载模型）
    if EMBEDDING_USE_API and OPENAI_API_KEY:
        try:
            logger.info(f"使用 API Embedding: {EMBEDDING_API_MODEL} @ {OPENAI_BASE_URL}")
            from langchain_openai import OpenAIEmbeddings
            embedding = OpenAIEmbeddings(
                model=EMBEDDING_API_MODEL,
                api_key=OPENAI_API_KEY,
                base_url=OPENAI_BASE_URL,
            )
            # 快速验证连通性
            _ = embedding.embed_query("test")
            logger.info("API Embedding 连接成功 ✓")
            return embedding
        except Exception as e:
            logger.warning(f"API Embedding 失败: {e}，回退到本地模型...")

    # 方式 2：本地 HuggingFace 模型（兜底，优先尝试离线加载）
    logger.info(f"使用本地 Embedding 模型: {EMBEDDING_MODEL}")
    from langchain_community.embeddings import HuggingFaceEmbeddings

    # 先尝试本地离线加载（不联网）
    try:
        embedding = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"local_files_only": True}
        )
        logger.info("本地 Embedding 模型加载完成（离线模式）")
        return embedding
    except Exception:
        logger.info("本地模型不存在，尝试在线下载...")
        embedding = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
        logger.info("本地 Embedding 模型加载完成")
        return embedding


def _get_vectorstore() -> Chroma:
    """
    获取向量库实例（懒加载 + 多端点回退）

    Returns:
        Chroma 向量库实例

    Raises:
        RuntimeError: 向量库初始化失败
    """
    global vectorstore
    if vectorstore is None:
        logger.info("初始化向量库...")
        emb = _load_embedding()
        vectorstore = Chroma(
            persist_directory=CHROMA_PERSIST_DIRECTORY,
            embedding_function=emb
        )
        logger.info("向量库初始化完成")
    return vectorstore


@tool
def search_notes(query: str) -> str:
    """
    在本地笔记向量库中搜索相关内容

    使用向量相似度搜索，返回相关片段及来源文件。

    Args:
        query: 搜索查询字符串

    Returns:
        格式化的搜索结果，包含来源和相关度
    """
    try:
        # 输入验证
        if not query or not query.strip():
            return "搜索查询不能为空。"

        query = query.strip()
        if len(query) > 1000:
            return "搜索查询过长，请缩短查询内容。"

        # 获取向量库
        vs = _get_vectorstore()

        # 执行搜索
        docs: List[Tuple] = vs.similarity_search_with_score(
            query,
            k=SEARCH_TOP_K
        )

        if not docs:
            return "没有找到相关内容。"

        results: List[str] = []
        for doc, score in docs:
            source: str = doc.metadata.get("source", "unknown")
            content: str = doc.page_content[:DEFAULT_CONTENT_TRUNCATE_LENGTH]
            results.append(f"[来源: {source}] 相关度: {score:.3f}\n{content}")

        return "\n\n".join(results)

    except Exception as e:
        logger.error(f"搜索失败: {e}", exc_info=True)
        return f"搜索时发生错误: {e}"


@tool
def read_file(file_path: str, start_line: int = 0, end_line: int = DEFAULT_FILE_LINES) -> str:
    """
    读取指定文件的指定行数

    用于确认上下文，路径需相对于 documents 目录。
    包含路径遍历防护，只能读取 documents 目录内的文件。

    Args:
        file_path: 相对路径（相对于 documents 目录）
        start_line: 起始行号（从 0 开始）
        end_line: 结束行号（不包含）

    Returns:
        文件内容字符串，或错误消息
    """
    # 输入验证
    if not file_path:
        return "错误：文件路径不能为空。"

    # 清理路径，移除空字节
    file_path = file_path.replace('\x00', '')

    # 安全校验：限定只能读取 documents 目录
    base_dir: str = os.path.abspath(DOCUMENTS_DIRECTORY)
    full_path: str = os.path.abspath(os.path.join(DOCUMENTS_DIRECTORY, file_path))

    # 使用 realpath 防止路径遍历攻击
    try:
        real_path: str = os.path.realpath(full_path)
    except Exception as e:
        logger.warning(f"路径解析失败: {file_path} - {e}")
        return "错误：无效的文件路径。"

    # 检查是否在允许的目录内
    if not real_path.startswith(base_dir):
        logger.warning(f"路径遍历攻击尝试: {file_path} -> {real_path}")
        return "错误：不允许访问 documents 目录以外的文件。"

    # 检查是否是文件
    if not os.path.isfile(real_path):
        return f"错误：文件 {file_path} 不存在或不是文件。"

    # 检查文件大小（限制 10MB）
    try:
        file_size: int = os.path.getsize(real_path)
        if file_size > 10 * 1024 * 1024:  # 10MB
            return f"错误：文件过大 ({file_size // 1024}KB)，无法读取。"
    except Exception as e:
        logger.error(f"获取文件大小失败: {real_path} - {e}")
        return f"错误：无法访问文件 {file_path}。"

    # 读取文件
    try:
        with open(real_path, 'r', encoding='utf-8') as f:
            lines: List[str] = f.readlines()[start_line:end_line]
        return ''.join(lines)
    except UnicodeDecodeError:
        return f"错误：文件 {file_path} 编码错误，无法读取。"
    except Exception as e:
        logger.error(f"读取文件失败 {file_path}: {e}", exc_info=True)
        return f"读取失败: {e}"
