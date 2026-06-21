# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

基于 LangChain + Chroma + Streamlit 的本地文档助手 Agent，支持自然语言查询本地 Markdown 笔记。

## 常用命令

### 环境设置
```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 构建向量库
```bash
python ingest.py                  # 全量重建（清空旧库）
python ingest.py --incremental    # 增量更新（只处理变化文件）
```

增量模式通过 `.ingest_manifest.json` 记录每个文件的 MD5 哈希，下次运行时自动识别新增/修改/删除的文件，只处理变化部分。

### 运行应用
```bash
python start.py                   # 推荐，自动检查环境
streamlit run app.py              # 直接启动
```

### 停止 / 状态
```bash
python stop.py                    # 停止占用 8501 端口的实例
python status.py                  # 检查环境状态
python test_agent.py              # 环境测试
```

## 代码架构

### 数据流

```
用户查询 → app.py → agent.py (ReAct) → tools.py ─┬─ search_notes → Chroma (向量检索)
                                                   └─ read_file   → documents/ (原文)
                          ↓
                       LLM (DeepSeek API) → 生成回答
```

### 核心组件

**配置层 (`config.py`)** — 从 `.env` 加载全部配置，两套 Embedding 方案：

| 配置项 | 作用 |
|--------|------|
| `EMBEDDING_USE_API` | `true`=API Embedding / `false`=本地 HuggingFace 模型 |
| `EMBEDDING_API_MODEL` | API 模式下使用的模型名 |
| `EMBEDDING_MODEL` | 本地模型名（`BAAI/bge-small-zh-v1.5`） |
| `DOCUMENTS_DIRECTORY` | 笔记目录，默认 `./documents` |

**数据摄入层 (`ingest.py`)** — 两种模式：
- **全量重建**：清空 `chroma_db/`，重新处理所有 `.md` 文件
- **增量更新** (`--incremental`)：比对 `.ingest_manifest.json`，只处理变化文件。注意：全量重建时 Chroma 文件可能被运行中的应用锁住，需先 `python stop.py`

**工具层 (`tools.py`)** — Agent 可用的两个工具：
- `search_notes(query)`: 向量语义搜索，返回 Top-K 结果
- `read_file(path, start, end)`: 读取 `documents/` 内文件，有路径遍历防护

Embedding 加载策略（`_load_embedding()`）：
1. 若 `EMBEDDING_USE_API=true` → 用 `OpenAIEmbeddings` 走 API（与 LLM 共用 base_url/key）
2. 否则先尝试 `HuggingFaceEmbeddings(local_files_only=True)` 离线加载
3. 本地缓存不存在才尝试在线下载

**Agent 层 (`agent.py`)** — LangChain ReAct Agent：
- LLM 配置了 `streaming=True`、`request_timeout=60`、`max_retries=2`
- `preload_resources()` 在应用启动时预热 Embedding 和向量库，失败不阻塞启动
- 最多 `DEFAULT_MAX_ITERATIONS` 次迭代防止死循环

**界面层 (`app.py`)** — Streamlit 聊天界面：
- 自定义 CSS 旋转圈（`.init-spinner` / `.chat-spinner`）用于初始化和回答时的加载动画
- 用 `st.session_state.agent_executor` 缓存 Agent 实例（替代 `@st.cache_resource`）
- 首次初始化显示动态加载提示，预加载失败优雅降级

**关键依赖：**
- `langchain_openai` + `langchain_community` + `langchain_classic`（不是标准 langchain）
- `langchain_text_splitters`（不是 `langchain.text_splitter`，后者在新版已移除）
- Chroma 向量库 + `chromadb` 包
- `sentence_transformers`（本地 Embedding 方案）

## 重要约定

1. **Embedding 模型位置**：`缓存目录下的 `models--BAAI--bge-small-zh-v1.5\``（184MB），不要删除
2. **文件编码**：`TextLoader` 必须指定 `encoding="utf-8"`，否则 Windows 下默认 GBK 会乱码
3. **向量库锁**：运行中的应用会锁住 `chroma_db/`，先 `python stop.py` 再重建
4. **text_splitter 导入**：从 `langchain_text_splitters` 导入，非 `langchain.text_splitter`
5. **配置管理**：`.env` 文件不提交，用 `.env.example` 做模板
6. **read_file 安全**：实现路径遍历防护，`os.path.realpath` + `startswith` 校验
7. **默认端口**：8501

## Embedding 模型下载

如果本地缓存丢失需要重新下载：
```bash
python -c "
import os
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
from huggingface_hub import snapshot_download
snapshot_download('BAAI/bge-small-zh-v1.5')
"
```

hf-mirror.com 是当前唯一可用的镜像（ModelScope 对该模型返回 HTTP 500）。
