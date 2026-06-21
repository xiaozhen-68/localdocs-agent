"""
工具函数
"""
import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime


def get_file_hash(file_path: str) -> str:
    """计算文件的 MD5 哈希值，用于检测文件变化"""
    hasher = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def get_documents_info(documents_dir: str) -> List[Dict[str, Any]]:
    """获取文档目录中所有文件的信息"""
    docs_info = []
    docs_path = Path(documents_dir)

    if not docs_path.exists():
        return docs_info

    for file_path in docs_path.iterdir():
        if file_path.is_file() and file_path.suffix.lower() in [".md", ".txt", ".pdf", ".docx"]:
            stat = file_path.stat()
            docs_info.append({
                "name": file_path.name,
                "path": str(file_path),
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "hash": get_file_hash(str(file_path))
            })

    return docs_info


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def is_text_file(file_path: str) -> bool:
    """检查文件是否为文本文件"""
    text_extensions = {".md", ".txt", ".py", ".js", ".html", ".css", ".json", ".xml", ".csv"}
    return Path(file_path).suffix.lower() in text_extensions


def safe_read_file(file_path: str, encoding: str = "utf-8") -> str:
    """安全读取文件内容"""
    try:
        with open(file_path, "r", encoding=encoding) as f:
            return f.read()
    except UnicodeDecodeError:
        # 尝试其他编码
        with open(file_path, "r", encoding="gbk") as f:
            return f.read()
    except Exception as e:
        return f"读取文件失败: {e}"
