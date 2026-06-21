"""
文档摄入脚本
将 documents/ 目录下的 Markdown 文件向量化并存入 Chroma

用法:
    python ingest.py                全量重建（清空旧库，重新处理所有文件）
    python ingest.py --incremental  增量更新（只处理新增/修改/删除的文件）
"""
import os
import sys
import json
import hashlib
from pathlib import Path
from typing import Set, Dict

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
import chromadb

from config import (
    EMBEDDING_API_MODEL,
    EMBEDDING_USE_API,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    EMBEDDING_MODEL,
    CHROMA_PERSIST_DIRECTORY,
    DOCUMENTS_DIRECTORY,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)
from logger import logger

MANIFEST_FILE = ".ingest_manifest.json"


# ── Embedding 加载 ─────────────────────────────────────────────

def _get_embedding():
    """加载 Embedding 模型（优先本地离线）"""
    if EMBEDDING_USE_API and OPENAI_API_KEY:
        print(f"使用 API Embedding: {EMBEDDING_API_MODEL} @ {OPENAI_BASE_URL}")
        from langchain_openai import OpenAIEmbeddings
        return OpenAIEmbeddings(
            model=EMBEDDING_API_MODEL,
            api_key=OPENAI_API_KEY,
            base_url=OPENAI_BASE_URL,
        )

    print(f"使用本地 Embedding 模型: {EMBEDDING_MODEL}")
    from langchain_community.embeddings import HuggingFaceEmbeddings
    try:
        emb = HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"local_files_only": True}
        )
        print("（离线模式）")
        return emb
    except Exception:
        print("本地缓存不存在，尝试在线下载...")
        return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


# ── 文件扫描 & 哈希 ────────────────────────────────────────────

def _file_hash(filepath: str) -> str:
    """计算文件 MD5（文件小于 8KB 读全量，否则读头尾 4KB）"""
    h = hashlib.md5()
    file_size = os.path.getsize(filepath)
    with open(filepath, "rb") as f:
        if file_size <= 8192:
            h.update(f.read())
        else:
            h.update(f.read(4096))
            f.seek(-4096, os.SEEK_END)
            h.update(f.read(4096))
    return h.hexdigest()


def _scan_documents(directory: str) -> Dict[str, str]:
    """
    扫描目录下所有 .md 文件

    Returns:
        {文件绝对路径: MD5哈希}
    """
    files = {}
    doc_dir = Path(directory)
    if not doc_dir.exists():
        print(f"警告：目录 {directory} 不存在")
        return files

    for md_file in doc_dir.rglob("*.md"):
        abs_path = str(md_file.resolve())
        files[abs_path] = _file_hash(abs_path)

    return files


# ── 全量重建 ───────────────────────────────────────────────────

def full_rebuild():
    """全量重建向量库（清空旧数据，重新处理所有文件）"""
    # 删除旧库
    if os.path.exists(CHROMA_PERSIST_DIRECTORY):
        import shutil
        shutil.rmtree(CHROMA_PERSIST_DIRECTORY)
        print(f"已清空旧向量库: {CHROMA_PERSIST_DIRECTORY}")

    # 加载文档
    loader = DirectoryLoader(
        DOCUMENTS_DIRECTORY,
        glob="*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents = loader.load()
    print(f"加载了 {len(documents)} 个文档")

    if not documents:
        print("没有找到文档，退出。")
        return

    # 切割文档
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP
    )
    docs = text_splitter.split_documents(documents)
    print(f"切割出 {len(docs)} 个文本块")

    # 向量化并存入
    embedding = _get_embedding()
    Chroma.from_documents(
        documents=docs,
        embedding=embedding,
        persist_directory=CHROMA_PERSIST_DIRECTORY
    )

    # 保存清单文件
    _save_manifest(DOCUMENTS_DIRECTORY)
    print("向量库构建完成，已持久化。")


# ── 增量更新 ───────────────────────────────────────────────────

def _save_manifest(directory: str):
    """保存文件清单（记录当前所有已入库文件的哈希）"""
    manifest = {
        "directory": str(Path(directory).resolve()),
        "files": _scan_documents(directory)
    }
    with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"清单已保存: {MANIFEST_FILE}")


def _load_manifest() -> Dict[str, str]:
    """加载上次入库的文件清单"""
    if not os.path.exists(MANIFEST_FILE):
        return {}
    with open(MANIFEST_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("files", {})


def _delete_chunks(file_path: str, vectorstore: Chroma):
    """从向量库中删除指定文件的全部文本块"""
    try:
        collection = vectorstore._collection
        collection.delete(where={"source": file_path})
        return True
    except Exception as e:
        print(f"  删除旧块失败: {e}")
        return False


def incremental_update():
    """增量更新：只处理新增/修改/删除的文件"""
    # 检查向量库是否存在
    if not os.path.exists(CHROMA_PERSIST_DIRECTORY):
        print("向量库不存在，切换为全量重建...")
        return full_rebuild()

    embedding = _get_embedding()
    vectorstore = Chroma(
        persist_directory=CHROMA_PERSIST_DIRECTORY,
        embedding_function=embedding
    )

    # 比对文件变化
    old_manifest = _load_manifest()
    current_files = _scan_documents(DOCUMENTS_DIRECTORY)

    old_paths: Set[str] = set(old_manifest.keys())
    new_paths: Set[str] = set(current_files.keys())

    added = new_paths - old_paths
    removed = old_paths - new_paths
    modified = {
        p for p in (old_paths & new_paths)
        if old_manifest[p] != current_files[p]
    }
    unchanged = {
        p for p in (old_paths & new_paths)
        if old_manifest[p] == current_files[p]
    }

    # 汇总
    if not added and not removed and not modified:
        print("没有文件变化，向量库已是最新。")
        return

    print(f"文件变更: +{len(added)} 新增  ~{len(modified)} 修改  -{len(removed)} 删除  ={len(unchanged)} 不变")

    # 处理删除的文件
    for path in removed:
        print(f"  - 删除: {path}")
        _delete_chunks(path, vectorstore)

    # 处理修改的文件（先删旧块，再添加新块）
    for path in modified:
        print(f"  ~ 修改: {path}")
        _delete_chunks(path, vectorstore)

    # 处理新增 + 修改的文件（添加新块）
    files_to_add = list(added) + list(modified)
    if files_to_add:
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )

        for path in files_to_add:
            print(f"  + 处理: {path}")
            try:
                loader = TextLoader(path, encoding="utf-8")
                docs = loader.load()
                chunks = text_splitter.split_documents(docs)
                vectorstore.add_documents(chunks)
                print(f"    添加了 {len(chunks)} 个文本块")
            except Exception as e:
                print(f"    失败: {e}")

    # 持久化并更新清单
    _save_manifest(DOCUMENTS_DIRECTORY)
    print("增量更新完成。")


# ── 入口 ────────────────────────────────────────────────────────

if __name__ == "__main__":
    if "--incremental" in sys.argv or "-i" in sys.argv:
        print("模式: 增量更新")
        incremental_update()
    else:
        print("模式: 全量重建")
        full_rebuild()
