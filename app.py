"""Streamlit application for RAG knowledge base Q&A system."""

import streamlit as st
import os
from pathlib import Path
import logging

from config.settings import get_settings
from src.document_processor import DocumentProcessor
from src.embeddings import get_embedding_generator
from src.vector_store import VectorStore
from src.retriever import Retriever
from src.llm_handler import LLMHandler
from src.relevance_checker import RelevanceChecker

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="个人知识库问答系统",
    page_icon="📚",
    layout="wide"
)


@st.cache_resource
def initialize_components():
    """Initialize all components (cached)."""
    settings = get_settings()

    # Create data directories if they don't exist
    os.makedirs(settings.upload_dir, exist_ok=True)
    os.makedirs(settings.vector_db_path, exist_ok=True)

    # Initialize components
    embedding_generator = get_embedding_generator(settings.embedding_model)
    vector_store = VectorStore(settings.vector_db_path)
    retriever = Retriever(
        vector_store=vector_store,
        embedding_generator=embedding_generator,
        top_k=settings.top_k,
        similarity_threshold=settings.similarity_threshold
    )
    document_processor = DocumentProcessor(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )

    # Initialize LLM handler
    try:
        backend = settings.llm_backend

        if backend == "openai":
            # Use OpenAI-compatible API (MCP CatPaw)
            llm_handler = LLMHandler(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                backend="openai",
                base_url=settings.openai_base_url
            )
        elif backend == "ollama":
            # Use Ollama
            llm_handler = LLMHandler(
                model=settings.ollama_model,
                backend="ollama",
                base_url=settings.ollama_base_url
            )
        elif backend == "claude":
            # Use Claude API
            api_key = settings.anthropic_api_key
            if not api_key:
                llm_handler = None
            else:
                llm_handler = LLMHandler(
                    api_key=api_key,
                    model=settings.claude_model,
                    backend="claude"
                )
        else:
            logger.error(f"Unknown backend: {backend}")
            llm_handler = None
    except Exception as e:
        logger.error(f"Failed to initialize LLM handler: {e}")
        llm_handler = None

    relevance_checker = RelevanceChecker(
        similarity_threshold=settings.similarity_threshold
    )

    return {
        'settings': settings,
        'embedding_generator': embedding_generator,
        'vector_store': vector_store,
        'retriever': retriever,
        'document_processor': document_processor,
        'llm_handler': llm_handler,
        'relevance_checker': relevance_checker
    }


def main():
    """Main application."""
    st.title("📚 个人知识库问答系统")
    st.markdown("### 基于 RAG 技术的智能文档问答助手")

    # Initialize components
    try:
        components = initialize_components()
    except Exception as e:
        st.error(f"初始化失败: {str(e)}")
        st.info("请检查 .env 文件配置")
        return

    settings = components['settings']
    vector_store = components['vector_store']
    retriever = components['retriever']
    document_processor = components['document_processor']
    llm_handler = components['llm_handler']
    embedding_generator = components['embedding_generator']
    relevance_checker = components['relevance_checker']

    # Display LLM status at the top of main page
    st.markdown("---")

    # Check if LLM is configured
    if llm_handler is None:
        st.error("⚠️ LLM 服务未配置")
        st.info(f"""
        **当前配置的后端**: {settings.llm_backend}

        请检查 .env 文件配置，确保 LLM 服务正确配置。
        """)
        return

    # Display LLM connection status
    backend_name = {
        "openai": f"OpenAI API ({settings.openai_model})",
        "ollama": f"Ollama ({settings.ollama_model})",
        "claude": f"Claude API ({settings.claude_model})"
    }.get(settings.llm_backend, "Unknown")

    # Check connection with suppressed logging
    try:
        is_connected = llm_handler.check_connection()
    except Exception:
        is_connected = False

    if is_connected:
        st.success(f"🤖 {backend_name} - 已连接")
    else:
        st.warning(f"🤖 {backend_name} - 未连接")
        with st.expander("📋 连接说明", expanded=False):
            if settings.llm_backend == "openai":
                st.info(f"""
                **MCP 服务配置：**
                - 服务地址: {settings.openai_base_url}
                - 模型: {settings.openai_model}

                **请确保：**
                1. MCP 服务已启动
                2. 服务运行在正确的端口
                3. 可以访问: {settings.openai_base_url}/models

                **测试命令：**
                ```bash
                curl {settings.openai_base_url}/models
                ```
                """)
            elif settings.llm_backend == "ollama":
                st.info("""
                **Ollama 配置：**

                **请确保：**
                1. Ollama 已安装
                2. 启动 Ollama 服务: `ollama serve`
                3. 模型已下载

                **测试命令：**
                ```bash
                ollama list
                ```
                """)
            elif settings.llm_backend == "claude":
                st.info("""
                **Claude API 配置：**

                **请确保：**
                1. .env 文件中设置了 ANTHROPIC_API_KEY
                2. API Key 有效且有足够额度
                """)
        st.info("💡 提示：文档管理功能仍可正常使用，只有问答功能需要 LLM 服务")

    # Get stats early for display
    stats = vector_store.get_collection_stats()

    # Display document stats
    if stats['total_documents'] > 0:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("📄 已上传文档", stats['total_documents'])
        with col2:
            st.metric("📦 文本块数量", stats['total_chunks'])

    # 添加使用说明
    with st.expander("💡 使用说明", expanded=False):
        st.markdown("""
        **欢迎使用个人知识库问答系统！**

        **快速开始三步骤：**

        1. **📤 上传文档**
           - 在左侧边栏点击"选择文件"
           - 支持 TXT 和 Markdown 格式
           - 可以批量上传多个文件

        2. **⏳ 等待处理**
           - 系统会自动分块和向量化
           - 处理完成后会显示在文档列表中

        3. **💬 开始提问**
           - 在下方输入框输入问题
           - 系统会从文档中检索相关内容
           - 返回答案并标注来源

        **功能特点：**
        - ✅ 智能检索：基于语义相似度匹配
        - ✅ 来源追溯：每个答案都标注出处
        - ✅ 不相关问题识别：诚实告知无法回答
        - ✅ 支持中文：优化的中文处理
        """)

    # Sidebar for document management
    with st.sidebar:
        st.header("📄 文档管理")

        # File uploader
        uploaded_files = st.file_uploader(
            "上传文档 (TXT/Markdown)",
            type=['txt', 'md'],
            accept_multiple_files=True
        )

        if st.button("上传文档", type="primary"):
            if uploaded_files:
                upload_documents(
                    uploaded_files,
                    document_processor,
                    embedding_generator,
                    vector_store,
                    settings
                )
            else:
                st.warning("请先选择文件")

        st.divider()

        # Display uploaded documents
        st.subheader("已上传文档")

        if stats['total_documents'] == 0:
            st.info("还没有上传任何文档")
        else:
            # List sources with delete button
            for source in stats['sources']:
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.text(f"📄 {source}")
                with col2:
                    if st.button("删除", key=f"del_{source}"):
                        vector_store.delete_by_source(source)
                        st.success(f"已删除: {source}")
                        st.rerun()

        st.divider()

        # Database management
        st.subheader("数据库管理")
        if st.button("清空数据库", type="secondary"):
            if st.checkbox("确认清空所有数据"):
                vector_store.reset_database()
                st.success("数据库已清空")
                st.rerun()

    # Main area for Q&A
    st.markdown("---")
    st.header("💬 智能问答")

    # Check if documents are uploaded
    if stats['total_documents'] == 0:
        st.warning("⚠️ 还没有上传文档")
        st.info("""
        **请先上传文档：**
        1. 点击左侧边栏的 "选择文件" 按钮
        2. 选择 TXT 或 Markdown 文件
        3. 点击 "上传文档" 按钮

        **测试文档位置：**
        - `~/knowledge-base-rag/tests/sample_documents/python_basics.md`
        - `~/knowledge-base-rag/tests/sample_documents/machine_learning.txt`
        """)
        return

    # Question input with better UI
    st.subheader("🔍 输入您的问题")

    question = st.text_area(
        "在此输入问题：",
        placeholder="例如：什么是 Python 的列表推导式？\n或：如何在 Python 中读取文件？",
        height=100,
        help="输入与已上传文档相关的问题，系统会从文档中检索答案"
    )

    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        submit_button = st.button("🚀 提交问题", type="primary", use_container_width=True)
    with col2:
        if st.button("🔄 清空", use_container_width=True):
            st.rerun()

    # 添加示例问题
    with st.expander("📝 示例问题", expanded=False):
        st.markdown("""
        **Python 相关：**
        - 什么是 Python 的列表推导式？
        - 如何在 Python 中读取文件？
        - Python 有哪些数据类型？

        **机器学习相关：**
        - 什么是监督学习？
        - 机器学习的工作流程是什么？
        - 如何解决过拟合问题？

        **测试不相关问题：**
        - 今天天气怎么样？（应该识别为不相关）
        """)

    if submit_button and question:
        with st.spinner("🔍 正在检索文档并生成答案..."):
            answer_question(
                question,
                retriever,
                llm_handler,
                relevance_checker
            )
    elif submit_button and not question:
        st.warning("⚠️ 请先输入问题")


def upload_documents(uploaded_files, document_processor, embedding_generator, vector_store, settings):
    """Upload and process documents."""
    progress_bar = st.progress(0)
    status_text = st.empty()

    total_files = len(uploaded_files)
    processed_count = 0

    for idx, uploaded_file in enumerate(uploaded_files):
        try:
            status_text.text(f"处理文档 {idx + 1}/{total_files}: {uploaded_file.name}")

            # Save uploaded file
            file_path = Path(settings.upload_dir) / uploaded_file.name
            with open(file_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())

            # Check for duplicates
            content = uploaded_file.getvalue().decode('utf-8')
            import hashlib
            file_hash = hashlib.md5(content.encode('utf-8')).hexdigest()

            if vector_store.check_duplicate(file_hash):
                st.warning(f"文档 {uploaded_file.name} 已存在，跳过")
                continue

            # Process document
            chunks = document_processor.process_document(str(file_path))

            # Generate embeddings
            texts = [chunk.content for chunk in chunks]
            embeddings = embedding_generator.generate_batch_embeddings(
                texts,
                show_progress=False
            )

            # Store in vector database
            metadatas = [chunk.metadata for chunk in chunks]
            vector_store.add_documents(
                texts=texts,
                embeddings=[emb.tolist() for emb in embeddings],
                metadatas=metadatas
            )

            processed_count += 1
            progress_bar.progress((idx + 1) / total_files)

        except Exception as e:
            st.error(f"处理 {uploaded_file.name} 时出错: {str(e)}")
            logger.error(f"Error processing {uploaded_file.name}: {e}")

    status_text.text(f"完成！成功处理 {processed_count}/{total_files} 个文档")
    st.success(f"成功上传 {processed_count} 个文档")


def answer_question(question, retriever, llm_handler, relevance_checker):
    """Answer a question using RAG."""
    try:
        st.markdown("---")

        # Retrieve relevant chunks
        st.subheader("📊 检索与分析")
        with st.status("正在检索文档...", expanded=True) as status:
            st.write("🔍 从向量数据库中检索相关文档...")
            chunks = retriever.retrieve(question)

            if not chunks:
                status.update(label="❌ 未找到相关文档", state="error")
                st.error("没有找到与问题相关的文档内容")
                return

            st.write(f"✅ 找到 {len(chunks)} 个相关文档块")

            # Check relevance
            st.write("🔍 检查问题相关性...")
            is_relevant, explanation = relevance_checker.is_relevant(question, chunks)

            if not is_relevant:
                status.update(label="⚠️ 问题不相关", state="error")
                st.warning("**问题可能与文档内容不相关**")
                st.info(explanation)
                return

            st.write("✅ 相关性检查通过")
            status.update(label="✅ 检索完成", state="complete")

        # Generate answer
        st.subheader("💡 智能回答")
        with st.status("正在生成答案...", expanded=False) as status:
            st.write("🤖 调用 LLM 生成答案...")
            answer = llm_handler.generate_answer(question, chunks)
            status.update(label="✅ 答案生成完成", state="complete")

        # Display answer in a nice box
        st.markdown("### 📝 回答内容")
        st.info(answer.answer_text)

        # Display citations
        if answer.citations:
            st.markdown("---")
            st.subheader("📚 来源引用")
            st.caption(f"本回答参考了 {len(answer.citations)} 个文档来源")

            for idx, citation in enumerate(answer.citations, 1):
                with st.expander(
                    f"📄 来源 {idx}: {citation['source_file']} - {citation['section_title']}",
                    expanded=(idx == 1)  # 第一个来源默认展开
                ):
                    col1, col2 = st.columns([1, 3])
                    with col1:
                        st.metric("相似度", f"{citation['similarity_score']:.1%}")
                    with col2:
                        st.markdown("**内容预览：**")
                        st.text(citation['chunk_preview'])

        # Success message
        st.success("✅ 回答完成！如有其他问题，请继续提问。")

    except Exception as e:
        st.error(f"❌ 处理问题时出错: {str(e)}")
        logger.error(f"Error answering question: {e}")
        st.info("请检查 MCP 服务是否正常运行，或查看终端日志了解详细错误。")


if __name__ == "__main__":
    main()
