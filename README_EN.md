# 📚 Local Docs Agent

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

An intelligent note retrieval system powered by LangChain + Chroma + Streamlit, supporting natural language queries for local Markdown notes.

[中文文档](README.md) | English

## ✨ Features

- 🔍 **Semantic Search**: Intelligent content retrieval based on vector similarity
- 🤖 **Agent-Driven**: ReAct Agent automatically selects tools to answer questions
- 📖 **File Reading**: Read original note content for context verification
- 💬 **Interactive UI**: Streamlit chat interface with conversation history
- 🔒 **Privacy-First**: Local processing, no data upload
- 🌐 **Offline Support**: Local Embedding model support

## 🚀 Quick Start

### Requirements

- Python 3.8 or higher
- pip or conda

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/xiaozhen-68/localdocs-agent.git
   cd localdocs-agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # or
   venv\Scripts\activate     # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file and add your API Key
   ```

5. **Prepare your notes**
   Place your Markdown notes in the `documents/` directory.

6. **Build vector database**
   ```bash
   python ingest.py
   ```

7. **Start the service**
   ```bash
   python start.py
   ```
   Open http://localhost:8501 in your browser

## 📁 Project Structure

```
localdocs-agent/
├── documents/          # Markdown notes directory
│   ├── docker.md
│   ├── redis.md
│   └── python.md
├── scripts/            # Management scripts
│   ├── start.py        # Start application
│   ├── stop.py         # Stop application
│   └── status.py       # Status check
├── tests/              # Test files
├── .github/            # GitHub templates
├── src/                # Source code
│   ├── config.py       # Configuration management
│   ├── agent.py        # Core Agent
│   ├── app.py          # Streamlit interface
│   ├── tools.py        # Agent tools
│   ├── ingest.py       # Document ingestion
│   └── logger.py       # Logging module
├── requirements.txt    # Python dependencies
├── requirements-dev.txt # Development dependencies
├── .env.example        # Environment template
├── CONTRIBUTING.md     # Contributing guide
├── CHANGELOG.md        # Changelog
├── SECURITY.md         # Security policy
└── README.md           # Project documentation
```

## 🔧 Configuration

### LLM Configuration

Supports multiple LLM providers:

| Provider | Configuration Example | Description |
|----------|----------------------|-------------|
| DeepSeek | `OPENAI_BASE_URL=https://api.deepseek.com` | Recommended, cost-effective |
| OpenAI | `OPENAI_BASE_URL=https://api.openai.com` | GPT-4/GPT-4o-mini |
| Ollama | `OPENAI_BASE_URL=http://localhost:11434` | Local models |

### Embedding Configuration

Two Embedding modes supported:

1. **API Mode** (Recommended): Uses LLM API, no model download needed
2. **Local Mode**: Uses HuggingFace local model, fully offline

For detailed configuration, see `.env.example` file.

## 📖 Usage Examples

Enter questions in the chat box, for example:

- "How to limit Docker container memory?"
- "What are the Redis data types?"
- "How to use Python decorators?"

The Agent will automatically search relevant notes and answer.

## 🔒 Privacy Protection

This project prioritizes user privacy:

- ✅ All data processed locally, no third-party uploads
- ✅ Fully offline mode supported (local Embedding)
- ✅ API Keys via environment variables, no hardcoding
- ✅ Automatic sensitive data masking in logs
- ✅ `.gitignore` prevents accidental sensitive file commits

**Note**: When using online API mode, query content is sent to the LLM service. For complete privacy, use local models and local LLM.

## 🛠️ Management Scripts

### Start Application
```bash
python start.py
```
The start script automatically checks environment, validates configuration, handles port conflicts, then starts the application.

### Stop Application
```bash
python stop.py
```
Find and terminate processes occupying port 8501.

### Check Status
```bash
python status.py
```
Display virtual environment, configuration file, port occupancy, and dependency version information.

## 🧪 Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific tests
python -m pytest tests/test_tools.py -v

# With coverage report
python -m pytest tests/ --cov=src --cov-report=html
```

## 🤝 Contributing

All forms of contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) to learn how to participate.

### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Install pre-commit hooks
pre-commit install

# Run code formatting
black .
```

## 📝 Changelog

See [CHANGELOG.md](CHANGELOG.md) for version update history.

## 📄 License

This project is open-sourced under the [MIT License](LICENSE).

## 🙏 Acknowledgments

Thanks to the following open source projects:

- [LangChain](https://github.com/langchain-ai/langchain) - LLM application framework
- [Chroma](https://github.com/chroma-core/chroma) - Lightweight vector database
- [Streamlit](https://github.com/streamlit/streamlit) - Interactive web framework
- [Sentence Transformers](https://github.com/UKPLab/sentence-transformers) - Text vectorization

## 📞 Contact

- Project Homepage: [GitHub Repository](https://github.com/xiaozhen-68/localdocs-agent)
- Issue Tracker: [GitHub Issues](https://github.com/xiaozhen-68/localdocs-agent/issues)

---

**⭐ If this project helps you, please give it a Star!**
