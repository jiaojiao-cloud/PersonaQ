"""简化的演示版本 - 展示界面和功能（不需要 Ollama）"""

import streamlit as st
import os
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="个人知识库问答系统 - 演示版",
    page_icon="📚",
    layout="wide"
)

def main():
    """Main application."""
    st.title("📚 个人知识库问答系统")
    st.markdown("基于 RAG 技术的智能文档问答助手")

    # 显示状态信息
    st.info("""
    **当前状态**: 演示模式

    要使用完整功能，需要完成以下步骤：
    1. ✅ Python 依赖正在安装中...
    2. ⏳ 安装 Ollama: `curl -fsSL https://ollama.com/install.sh | sh`
    3. ⏳ 启动服务: `ollama serve`
    4. ⏳ 下载模型: `ollama pull llama3.2`
    5. ⏳ 运行完整版: `streamlit run app.py`

    详细步骤请查看: `FINAL_STEPS.md`
    """)

    # Sidebar for document management
    with st.sidebar:
        st.header("📄 文档管理")

        st.info("演示模式 - 上传功能已禁用")

        st.divider()

        st.subheader("📊 项目信息")
        st.text("项目位置:")
        st.code("~/knowledge-base-rag/")

        st.text("测试文档:")
        st.code("""
tests/sample_documents/
├── python_basics.md
└── machine_learning.txt
        """)

        st.divider()

        st.subheader("🚀 快速开始")
        st.markdown("""
        **在终端运行**:
        ```bash
        cd ~/knowledge-base-rag

        # 1. 安装 Ollama
        open https://ollama.com/download

        # 2. 启动 Ollama (新终端)
        ollama serve

        # 3. 下载模型 (另一个终端)
        ollama pull llama3.2

        # 4. 运行完整版
        streamlit run app.py
        ```
        """)

    # Main area
    st.header("💬 功能演示")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📤 文档上传")
        st.markdown("""
        完整版支持：
        - ✅ TXT 和 Markdown 格式
        - ✅ 批量上传
        - ✅ 自动分块和向量化
        - ✅ 去重检测
        """)

        st.image("https://via.placeholder.com/400x200/4CAF50/FFFFFF?text=Document+Upload",
                 caption="文档上传界面")

    with col2:
        st.subheader("💡 智能问答")
        st.markdown("""
        完整版支持：
        - ✅ 自然语言提问
        - ✅ 基于文档回答
        - ✅ 来源引用
        - ✅ 不相关问题检测
        """)

        st.image("https://via.placeholder.com/400x200/2196F3/FFFFFF?text=Q%26A+Interface",
                 caption="问答界面")

    st.divider()

    st.subheader("🎯 示例问答")

    # 示例问答
    questions = [
        {
            "question": "什么是 Python 的列表推导式？",
            "answer": "列表推导式是 Python 中一种简洁的创建列表的方法...",
            "source": "python_basics.md - 列表推导式章节"
        },
        {
            "question": "如何在 Python 中读取文件？",
            "answer": "Python 提供了多种方式来读取文件...",
            "source": "python_basics.md - 文件操作章节"
        },
        {
            "question": "今天天气怎么样？",
            "answer": "抱歉，我在知识库中没有找到与天气相关的内容。",
            "source": "无相关文档"
        }
    ]

    for i, qa in enumerate(questions, 1):
        with st.expander(f"示例 {i}: {qa['question']}", expanded=(i==1)):
            st.markdown(f"**问题**: {qa['question']}")
            st.markdown(f"**答案**: {qa['answer']}")
            st.markdown(f"**来源**: {qa['source']}")

    st.divider()

    st.subheader("📚 技术架构")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("**文档处理**")
        st.code("""
• LangChain
• 智能分块
• 元数据提取
        """)

    with col2:
        st.markdown("**向量检索**")
        st.code("""
• sentence-transformers
• ChromaDB
• 相似度匹配
        """)

    with col3:
        st.markdown("**LLM 生成**")
        st.code("""
• Ollama (本地)
• Claude API (可选)
• 来源引用
        """)

    st.divider()

    st.subheader("🎉 项目特点")

    features = [
        ("💰", "完全免费", "使用 Ollama 本地模型，无需 API Key"),
        ("🔒", "数据隐私", "所有数据本地处理，不上传云端"),
        ("🚀", "无限使用", "没有调用次数限制"),
        ("🔧", "灵活切换", "支持 Ollama 和 Claude API"),
        ("📖", "文档完善", "8 个详细指南文档"),
        ("✨", "易于部署", "自动化脚本，快速启动")
    ]

    cols = st.columns(3)
    for i, (icon, title, desc) in enumerate(features):
        with cols[i % 3]:
            st.markdown(f"### {icon} {title}")
            st.text(desc)

    st.divider()

    st.success("""
    **准备好了吗？**

    查看 `FINAL_STEPS.md` 文件，按照步骤完成部署！

    ```bash
    cd ~/knowledge-base-rag
    cat FINAL_STEPS.md
    ```
    """)


if __name__ == "__main__":
    main()
