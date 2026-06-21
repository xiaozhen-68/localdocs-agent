"""
核心 Agent 模块
实现基于 LangChain 的 ReAct Agent
"""
import os
from typing import List, Dict, Any

# 设置环境变量（必须在 import 之前）
os.environ["HF_ENDPOINT"] = os.getenv("HF_ENDPOINT", "https://modelscope.cn")

from langchain_classic.agents import AgentExecutor, create_react_agent
from langchain_core.prompts import PromptTemplate
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI

from tools import search_notes, read_file
from config import (
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    LLM_MODEL,
    LLM_TEMPERATURE
)
from logger import logger
from constants import DEFAULT_MAX_ITERATIONS

# 设置 LLM（支持 DeepSeek、OpenAI、Ollama）
# 推荐用 DeepSeek（性价比高）或 OpenAI
# streaming=True 降低首字延迟，request_timeout 防止长时间挂起
llm: ChatOpenAI = ChatOpenAI(
    model=LLM_MODEL,
    temperature=LLM_TEMPERATURE,
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_BASE_URL,
    streaming=True,           # 启用流式输出，减少感知延迟
    request_timeout=60,       # 单次请求超时 60 秒
    max_retries=2,            # 失败自动重试 2 次
)

# 若本地用 Ollama，替换为：
# from langchain_community.chat_models import ChatOllama
# llm = ChatOllama(model="qwen2.5", temperature=0)

# 标准 ReAct 提示模板（内联定义，避免 LangSmith 拉取问题）
prompt: PromptTemplate = PromptTemplate.from_template(
    """Answer the following questions as best you can. You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""
)

# 组装工具
tools: List[BaseTool] = [search_notes, read_file]

# 创建 Agent
agent = create_react_agent(llm, tools, prompt)
agent_executor: AgentExecutor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=False,  # 生产环境关闭详细输出
    handle_parsing_errors=True,  # 解析错误自动重试
    max_iterations=DEFAULT_MAX_ITERATIONS  # 防止无限循环
)


def preload_resources() -> bool:
    """
    预加载 Embedding 模型和向量库
    在应用启动时调用，避免首次查询时的冷启动延迟

    Returns:
        True 表示预加载成功，False 表示失败（将在首次查询时重试）
    """
    try:
        logger.info("预加载 Embedding 模型和向量库...")
        from tools import _get_vectorstore
        _get_vectorstore()
        logger.info("资源预加载完成 ✓")
        return True
    except Exception as e:
        logger.warning(f"资源预加载失败（将在首次查询时懒加载）: {e}")
        return False


def query_agent(question: str) -> str:
    """
    查询 Agent

    Args:
        question: 用户问题

    Returns:
        Agent 的响应
    """
    try:
        result: Dict[str, Any] = agent_executor.invoke({"input": question})
        return result["output"]
    except Exception as e:
        logger.error(f"Agent 查询失败: {e}", exc_info=True)
        return "抱歉，处理您的问题时出了些错误。"


if __name__ == "__main__":
    # 测试执行
    question: str = "我的 Docker 笔记里写了怎么限制容器内存吗？"
    result: str = query_agent(question)
    print("\n=== 最终回答 ===")
    print(result)
