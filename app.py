"""
Streamlit Web 应用
提供交互式聊天界面
"""
import streamlit as st
from typing import Dict, Any

from logger import logger
from constants import DEFAULT_SESSION_HISTORY_LIMIT

# 页面配置
st.set_page_config(
    page_title="文档助手 Agent",
    page_icon="📚",
    layout="centered"
)

st.title("📚 本地文档助手 Agent")

# 自定义动态加载动画样式
st.markdown("""
<style>
    @keyframes dot-spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    .init-spinner, .chat-spinner {
        display: inline-block;
        width: 20px;
        height: 20px;
        border: 3px solid #e8e8e8;
        border-top: 3px solid #667eea;
        border-radius: 50%;
        animation: dot-spin 0.7s linear infinite;
        vertical-align: middle;
    }
    .chat-spinner {
        width: 16px;
        height: 16px;
        border-width: 2px;
    }
</style>
""", unsafe_allow_html=True)


def get_agent_executor():
    """
    获取 Agent 执行器，首次调用时预加载资源

    Returns:
        AgentExecutor 实例
    """
    from agent import agent_executor, preload_resources
    preload_resources()  # 预加载 Embedding 模型，避免首次查询冷启动
    return agent_executor


def initialize_session_state() -> None:
    """初始化会话状态"""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "agent_executor" not in st.session_state:
        st.session_state.agent_executor = None


def display_chat_history() -> None:
    """显示聊天历史"""
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


def manage_session_history() -> None:
    """管理会话历史大小"""
    if len(st.session_state.messages) > DEFAULT_SESSION_HISTORY_LIMIT:
        # 保留最新的消息
        st.session_state.messages = st.session_state.messages[-DEFAULT_SESSION_HISTORY_LIMIT:]
        logger.info(f"会话历史已裁剪至 {DEFAULT_SESSION_HISTORY_LIMIT} 条")


def handle_user_input(agent_executor) -> None:
    """
    处理用户输入

    Args:
        agent_executor: Agent 执行器实例
    """
    if prompt := st.chat_input("问任何关于你笔记的问题"):
        # 添加用户消息
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 获取 Agent 响应
        with st.chat_message("assistant"):
            # 显示自定义旋转圈（在气泡内）
            spin_placeholder = st.empty()
            spin_placeholder.markdown(
                '<span class="chat-spinner"></span> 思考中...',
                unsafe_allow_html=True
            )

            try:
                result: Dict[str, Any] = agent_executor.invoke({"input": prompt})
                answer: str = result["output"]
            except Exception as e:
                logger.error(f"Agent 执行失败: {e}", exc_info=True)
                answer = "抱歉，处理您的问题时出了些错误。请稍后再试。"

            # 移除旋转圈，显示回答
            spin_placeholder.empty()
            st.markdown(answer)

        # 添加助手消息
        st.session_state.messages.append({"role": "assistant", "content": answer})

        # 管理会话历史大小
        manage_session_history()


def main() -> None:
    """应用主函数"""
    # 初始化会话状态
    initialize_session_state()

    # 显示聊天历史
    display_chat_history()

    # 获取 Agent 执行器（首次加载时显示动态旋转圈）
    if st.session_state.agent_executor is None:
        # 显示自定义动态加载动画
        loading_html = st.empty()
        loading_html.markdown(
            '<div style="display:flex;align-items:center;padding:1rem 0;justify-content:center;">'
            '<div class="init-spinner"></div>'
            '<span style="margin-left:12px;color:#888;font-size:14px;">正在初始化本地文档助手...</span>'
            '</div>',
            unsafe_allow_html=True
        )

        try:
            st.session_state.agent_executor = get_agent_executor()
        except Exception as e:
            logger.error(f"初始化 Agent 失败: {e}", exc_info=True)
            loading_html.empty()
            st.error("初始化失败，请检查配置和依赖。")
            st.stop()

        loading_html.empty()  # 加载完成，移除动画

    # 处理用户输入
    handle_user_input(st.session_state.agent_executor)


if __name__ == "__main__":
    main()
