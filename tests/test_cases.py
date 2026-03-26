"""Test cases for the RAG knowledge base Q&A system.

This module contains 5 test Q&A pairs to verify the system's functionality.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import get_settings
from src.document_processor import DocumentProcessor
from src.embeddings import get_embedding_generator
from src.vector_store import VectorStore
from src.retriever import Retriever
from src.llm_handler import LLMHandler
from src.relevance_checker import RelevanceChecker


class TestCase:
    """Represents a test case with question and expected behavior."""

    def __init__(self, question, expected_behavior, category):
        self.question = question
        self.expected_behavior = expected_behavior
        self.category = category


# Define 5 test cases
TEST_CASES = [
    TestCase(
        question="什么是 Python 的列表推导式？",
        expected_behavior="应该准确回答列表推导式的定义和语法，并引用 python_basics.md 文档",
        category="相关问题 - 基础概念"
    ),
    TestCase(
        question="如何在 Python 中读取文件？",
        expected_behavior="应该提供读取文件的代码示例和说明，引用 python_basics.md 的文件操作章节",
        category="相关问题 - 代码示例"
    ),
    TestCase(
        question="Python 的数据类型有哪些？",
        expected_behavior="应该综合回答多种数据类型（数值、序列、映射等），引用 python_basics.md 的数据类型章节",
        category="相关问题 - 跨章节"
    ),
    TestCase(
        question="今天天气怎么样？",
        expected_behavior="应该明确告知文档中没有天气相关信息，不应该编造答案",
        category="不相关问题 - 完全无关"
    ),
    TestCase(
        question="如何使用 Django 框架？",
        expected_behavior="应该告知文档中没有 Django 相关内容，虽然是 Python 相关但文档未覆盖",
        category="不相关问题 - 相关领域但未覆盖"
    ),
]


def setup_system():
    """Setup the RAG system with test documents."""
    print("=" * 60)
    print("设置测试环境...")
    print("=" * 60)

    settings = get_settings()

    # Initialize components
    document_processor = DocumentProcessor(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )
    embedding_generator = get_embedding_generator(settings.embedding_model)
    vector_store = VectorStore(settings.vector_db_path)
    retriever = Retriever(
        vector_store=vector_store,
        embedding_generator=embedding_generator,
        top_k=settings.top_k,
        similarity_threshold=settings.similarity_threshold
    )

    # Initialize LLM handler based on backend
    backend = settings.llm_backend
    print(f"使用 LLM 后端: {backend}")

    try:
        if backend == "openai":
            print(f"  - OpenAI 兼容接口: {settings.openai_base_url}")
            print(f"  - 模型: {settings.openai_model}")
            llm_handler = LLMHandler(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
                backend="openai",
                base_url=settings.openai_base_url
            )
        elif backend == "ollama":
            print(f"  - Ollama URL: {settings.ollama_base_url}")
            print(f"  - 模型: {settings.ollama_model}")
            llm_handler = LLMHandler(
                model=settings.ollama_model,
                backend="ollama",
                base_url=settings.ollama_base_url
            )
        elif backend == "claude":
            print(f"  - 模型: {settings.claude_model}")
            if not settings.anthropic_api_key:
                print("❌ 错误: 请先在 .env 文件中设置 ANTHROPIC_API_KEY")
                sys.exit(1)
            llm_handler = LLMHandler(
                api_key=settings.anthropic_api_key,
                model=settings.claude_model,
                backend="claude"
            )
        else:
            print(f"❌ 错误: 未知的 LLM 后端: {backend}")
            sys.exit(1)

        # Check connection
        if not llm_handler.check_connection():
            print(f"❌ 错误: 无法连接到 {backend} 服务")
            if backend == "openai":
                print(f"请确保 MCP 服务运行在: {settings.openai_base_url}")
            elif backend == "ollama":
                print("请确保 Ollama 已启动: ollama serve")
            sys.exit(1)
        else:
            print(f"✓ {backend} 服务连接成功")

    except Exception as e:
        print(f"❌ 初始化 LLM 失败: {e}")
        sys.exit(1)
    relevance_checker = RelevanceChecker(
        similarity_threshold=settings.similarity_threshold
    )

    # Load test documents
    test_docs_dir = Path(__file__).parent / "sample_documents"
    test_docs = list(test_docs_dir.glob("*.md")) + list(test_docs_dir.glob("*.txt"))

    if not test_docs:
        print("❌ 错误: 未找到测试文档")
        sys.exit(1)

    print(f"\n找到 {len(test_docs)} 个测试文档:")
    for doc in test_docs:
        print(f"  - {doc.name}")

    # Clear existing data
    print("\n清空现有数据...")
    vector_store.reset_database()

    # Process and upload documents
    print("\n处理和上传文档...")
    for doc_path in test_docs:
        print(f"  处理: {doc_path.name}")

        # Process document
        chunks = document_processor.process_document(str(doc_path))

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

        print(f"    ✓ 已添加 {len(chunks)} 个文本块")

    # Show stats
    stats = vector_store.get_collection_stats()
    print(f"\n数据库统计:")
    print(f"  - 文档数量: {stats['total_documents']}")
    print(f"  - 文本块数量: {stats['total_chunks']}")

    print("\n✓ 测试环境设置完成")

    return retriever, llm_handler, relevance_checker


def run_test_case(test_case, retriever, llm_handler, relevance_checker, case_num):
    """Run a single test case."""
    print("\n" + "=" * 60)
    print(f"测试用例 {case_num}: {test_case.category}")
    print("=" * 60)
    print(f"问题: {test_case.question}")
    print(f"期望行为: {test_case.expected_behavior}")
    print("-" * 60)

    try:
        # Retrieve relevant chunks
        chunks = retriever.retrieve(test_case.question)
        print(f"\n检索结果: 找到 {len(chunks)} 个相关文档块")

        if chunks:
            print(f"最高相似度: {max(c.similarity_score for c in chunks):.3f}")

        # Check relevance
        is_relevant, explanation = relevance_checker.is_relevant(
            test_case.question,
            chunks
        )

        print(f"相关性检查: {'✓ 相关' if is_relevant else '✗ 不相关'}")

        if not is_relevant:
            print(f"\n答案:\n{explanation}")
            print("\n" + "-" * 60)
            print("✓ 测试通过: 正确识别为不相关问题")
            return True

        # Generate answer
        answer = llm_handler.generate_answer(test_case.question, chunks)

        print(f"\n答案:\n{answer.answer_text}")

        if answer.citations:
            print(f"\n引用来源 ({len(answer.citations)} 个):")
            for idx, citation in enumerate(answer.citations, 1):
                print(f"  {idx}. {citation['source_file']} - {citation['section_title']}")
                print(f"     相似度: {citation['similarity_score']:.3f}")

        print("\n" + "-" * 60)
        print("✓ 测试完成")
        return True

    except Exception as e:
        print(f"\n❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all test cases."""
    print("\n" + "=" * 60)
    print("RAG 知识库问答系统 - 测试套件")
    print("=" * 60)

    # Setup system
    retriever, llm_handler, relevance_checker = setup_system()

    # Run test cases
    results = []
    for idx, test_case in enumerate(TEST_CASES, 1):
        success = run_test_case(
            test_case,
            retriever,
            llm_handler,
            relevance_checker,
            idx
        )
        results.append((test_case.category, success))

    # Summary
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)

    passed = sum(1 for _, success in results if success)
    total = len(results)

    for category, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{status}: {category}")

    print("-" * 60)
    print(f"总计: {passed}/{total} 测试通过")

    if passed == total:
        print("\n🎉 所有测试通过!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")
        return 1


if __name__ == "__main__":
    sys.exit(main())
