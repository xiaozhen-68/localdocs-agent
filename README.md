# 📚 本地文档助手 Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/) [![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

[English](README_EN.md) | 中文

基于 LangChain + Chroma + Streamlit 的智能笔记检索系统，支持自然语言查询本地 Markdown 笔记。

## ✨ 功能特性

- 🔍 **语义搜索**：基于向量相似度的智能内容检索
- 🤖 **Agent 驱动**：使用 ReAct Agent 自动选择工具回答问题
- 📖 **文件读取**：支持读取笔记原文确认上下文
- 💬 **交互界面**：Streamlit 聊天界面，支持对话历史
- 🔒 **隐私优先**：本地处理，数据不上传
- 🌐 **离线支持**：支持本地 Embedding 模型

## 🚀 快速开始

### 环境要求

- Python 3.8 或更高版本
- pip 或 conda

### 安装步骤

1. **克隆仓库**
   ```bash
   git clone https://github.com/your-username/localdocs-agent.git
   cd localdocs-agent
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # 或
   venv\Scripts\activate     # Windows
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，填入你的 API Key
   ```

5. **准备笔记**
   将你的 Markdown 笔记放入 `documents/` 目录。

6. **构建向量库**
   ```bash
   python ingest.py
   ```

7. **启动服务**
   ```bash
   python start.py
   ```
   浏览器访问 http://localhost:8501

## 📁 项目结构

```
localdocs-agent/
├── documents/          # 存放 Markdown 笔记
│   ├── docker.md
│   ├── redis.md
│   └── python.md
├── scripts/            # 管理脚本
│   ├── start.py        # 启动应用
│   ├── stop.py         # 停止应用
│   └── status.py       # 状态检查
├── tests/              # 测试文件
├── src/                # 源代码
│   ├── config.py       # 配置管理
│   ├── agent.py        # 核心 Agent
│   ├── app.py          # Streamlit 界面
│   ├── tools.py        # Agent 工具
│   ├── ingest.py       # 文档入库
│   └── logger.py       # 日志模块
├── requirements.txt    # Python 依赖
├── .env.example        # 环境变量模板
├── CONTRIBUTING.md     # 贡献指南
├── CHANGELOG.md        # 更新日志
└── README.md           # 项目说明
```

## 🔧 配置说明

### LLM 配置

支持多种 LLM 提供商：

| 提供商 | 配置示例 | 说明 |
|--------|---------|------|
| DeepSeek | `OPENAI_BASE_URL=https://api.deepseek.com` | 推荐，性价比高 |
| OpenAI | `OPENAI_BASE_URL=https://api.openai.com` | GPT-4/GPT-4o-mini |
| Ollama | `OPENAI_BASE_URL=http://localhost:11434` | 本地模型 |

### Embedding 配置

支持两种 Embedding 方式：

1. **API 模式**（推荐）：使用 LLM 的 API，无需下载模型
2. **本地模式**：使用 HuggingFace 本地模型，完全离线

详细配置请参考 `.env.example` 文件。

## 📖 使用示例

在聊天框中输入问题，例如：

- "Docker 怎么限制容器内存？"
- "Redis 有哪些数据类型？"
- "Python 装饰器怎么用？"

Agent 会自动搜索相关笔记并回答。

## 🔒 隐私保护

本项目重视用户隐私：

- ✅ 所有数据本地处理，不上传到第三方
- ✅ 支持完全离线模式（本地 Embedding）
- ✅ API Key 通过环境变量配置，不硬编码
- ✅ 敏感信息自动脱敏（日志中）
- ✅ `.gitignore` 防止意外提交敏感文件

**请注意**：使用在线 API 模式时，查询内容会发送到 LLM 服务。如需完全隐私，请使用本地模型和本地 LLM。

## 🛠️ 管理脚本

### 启动应用
```bash
python start.py
```
启动脚本会自动检查环境、验证配置、处理端口冲突，然后启动应用。

### 关闭应用
```bash
python stop.py
```
查找并终止占用 8501 端口的进程。

### 检查状态
```bash
python status.py
```
显示虚拟环境、配置文件、端口占用和依赖版本等信息。

## 🧪 运行测试

```bash
# 运行所有测试
python -m pytest tests/ -v

# 运行特定测试
python -m pytest tests/test_tools.py -v

# 带覆盖率报告
python -m pytest tests/ --cov=src --cov-report=html
```

## 🤝 贡献

欢迎各种形式的贡献！请阅读 [CONTRIBUTING.md](CONTRIBUTING.md) 了解如何参与。

### 开发环境设置

```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 安装 pre-commit hooks
pre-commit install

# 运行代码格式化
black .
```

## 📝 更新日志

查看 [CHANGELOG.md](CHANGELOG.md) 了解版本更新历史。

## 📄 许可证

本项目使用 [MIT License](LICENSE) 开源。

## 🙏 致谢

感谢以下开源项目：

- [LangChain](https://github.com/langchain-ai/langchain) - LLM 应用框架
- [Chroma](https://github.com/chroma-core/chroma) - 轻量级向量数据库
- [Streamlit](https://github.com/streamlit/streamlit) - 交互式 Web 框架
- [Sentence Transformers](https://github.com/UKPLab/sentence-transformers) - 文本向量化

## 📞 联系方式

- 项目主页：[GitHub Repository](https://github.com/your-username/localdocs-agent)
- 问题反馈：[GitHub Issues](https://github.com/your-username/localdocs-agent/issues)

---

**⭐ 如果这个项目对你有帮助，请给一个 Star！**
