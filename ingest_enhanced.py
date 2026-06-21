"""
增强版文档向量化入库脚本
支持多格式文档、增量更新、文件监控
"""
import os
import sys
import hashlib
import json
from pathlib import Path
from typing import List, Dict, Any

from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader,
    PyPDFLoader,
    Docx2txtLoader
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings  # 本地模型兜底
from langchain_openai import OpenAIEmbeddings                       # API 优先
from langchain_community.vectorstores import Chroma

from config import (
    DOCUMENTS_DIRECTORY,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    CHROMA_PERSIST_DIRECTORY,
    EMBEDDING_MODEL,
    EMBEDDING_API_MODEL,
    EMBEDDING_USE_API,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    SUPPORTED_EXTENSIONS
)
from logger import logger
from utils import get_file_hash, get_documents_info


def load_documents(directory: str) -> List[Any]:
    """
    加载目录中的所有支持格式的文档

    Args:
        directory: 文档目录路径

    Returns:
        加载的文档列表
    """
    documents = []
    dir_path = Path(directory)

    if not dir_path.exists():
        logger.error(f"目录不存在: {directory}")
        return documents

    # 加载 Markdown 和文本文件
    md_files = list(dir_path.glob("*.md")) + list(dir_path.glob("*.txt"))
    if md_files:
        loader = DirectoryLoader(directory, glob="*.{md,txt}", loader_cls=TextLoader)
        documents.extend(loader.load())
        logger.info(f"加载了 {len(md_files)} 个文本文件")

    # 加载 PDF 文件
    pdf_files = list(dir_path.glob("*.pdf"))
    for pdf_file in pdf_files:
        try:
            loader = PyPDFLoader(str(pdf_file))
            documents.extend(loader.load())
            logger.info(f"加载 PDF: {pdf_file.name}")
        except Exception as e:
            logger.error(f"加载 PDF 失败 {pdf_file.name}: {e}")

    # 加载 Word 文档
    docx_files = list(dir_path.glob("*.docx"))
    for docx_file in docx_files:
        try:
            loader = Docx2txtLoader(str(docx_file))
            documents.extend(loader.load())
            logger.info(f"加载 Word: {docx_file.name}")
        except Exception as e:
            logger.error(f"加载 Word 失败 {docx_file.name}: {e}")

    return documents


def split_documents(documents: List[Any]) -> List[Any]:
    """
    将文档分割成小块

    Args:
        documents: 文档列表

    Returns:
        分割后的文档块列表
    """
    if not documents:
        return []

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", "。", "！", "？", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)
    logger.info(f"将 {len(documents)} 个文档分割为 {len(chunks)} 个文本块")
    return chunks


def get_index_metadata() -> Dict[str, Any]:
    """
    获取索引元数据

    Returns:
        包含索引信息的字典
    """
    metadata_path = Path(CHROMA_PERSIST_DIRECTORY) / "index_metadata.json"
    if metadata_path.exists():
        with open(metadata_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"files": {}, "last_indexed": None}


def save_index_metadata(metadata: Dict[str, Any]) -> None:
    """
    保存索引元数据

    Args:
        metadata: 索引元数据
    """
    metadata_path = Path(CHROMA_PERSIST_DIRECTORY) / "index_metadata.json"
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)


def needs_reindex() -> bool:
    """
    检查是否需要重新索引

    Returns:
        如果需要重新索引返回 True
    """
    metadata = get_index_metadata()
    current_files = get_documents_info(DOCUMENTS_DIRECTORY)

    # 检查文件数量
    if len(current_files) != len(metadata.get("files", {})):
        return True

    # 检查每个文件的哈希值
    for file_info in current_files:
        file_name = file_info["name"]
        file_hash = file_info["hash"]
        if file_name not in metadata["files"]:
            return True
        if metadata["files"][file_name]["hash"] != file_hash:
            return True

    return False


def build_vectorstore(force: bool = False) -> bool:
    """
    构建向量库

    Args:
        force: 是否强制重新构建

    Returns:
        是否成功
    """
    logger.info("开始构建向量库...")

    # 检查是否需要重新索引
    if not force and not needs_reindex():
        logger.info("文档未变化，跳过索引")
        return True

    # 加载文档
    documents = load_documents(DOCUMENTS_DIRECTORY)
    if not documents:
        logger.warning("没有找到可加载的文档")
        return False

    # 分割文档
    chunks = split_documents(documents)
    if not chunks:
        logger.warning("文档分割失败")
        return False

    # 初始化 Embedding（优先 API，无需下载模型）
    if EMBEDDING_USE_API and OPENAI_API_KEY:
        logger.info(f"使用 API Embedding: {EMBEDDING_API_MODEL} @ {OPENAI_BASE_URL}")
        embedding = OpenAIEmbeddings(
            model=EMBEDDING_API_MODEL,
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL,
        )
    else:
        logger.info(f"使用本地 Embedding 模型: {EMBEDDING_MODEL}")
        try:
            embedding = HuggingFaceEmbeddings(
                model_name=EMBEDDING_MODEL,
                model_kwargs={"local_files_only": True}
            )
            logger.info("（离线模式）")
        except Exception:
            logger.info("本地缓存不存在，尝试在线下载...")
            embedding = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    # 创建或更新向量库
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding,
        persist_directory=CHROMA_PERSIST_DIRECTORY
    )

    # 保存索引元数据
    current_files = get_documents_info(DOCUMENTS_DIRECTORY)
    metadata = {
        "files": {f["name"]: {"hash": f["hash"], "size": f["size"]} for f in current_files},
        "last_indexed": str(Path.cwd()),
        "total_chunks": len(chunks),
        "total_documents": len(documents)
    }
    save_index_metadata(metadata)

    logger.info(f"向量库构建完成，共 {len(chunks)} 个文本块")
    return True


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="文档向量化入库")
    parser.add_argument("--force", "-f", action="store_true", help="强制重新索引")
    parser.add_argument("--check", "-c", action="store_true", help="仅检查是否需要重新索引")
    args = parser.parse_args()

    if args.check:
        if needs_reindex():
            print("需要重新索引")
            sys.exit(1)
        else:
            print("索引是最新的")
            sys.exit(0)

    success = build_vectorstore(force=args.force)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
