"""智能自动化测试脚本 - 可自动发现和报告问题"""

import sys
import os
from pathlib import Path
import traceback
from typing import List, Dict, Tuple
import time

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import get_settings
from src.document_processor import DocumentProcessor
from src.embeddings import get_embedding_generator
from src.vector_store import VectorStore
from src.retriever import Retriever
from src.llm_handler import LLMHandler
from src.relevance_checker import RelevanceChecker


class TestResult:
    """测试结果"""
    def __init__(self, name: str, passed: bool, message: str = "", error: str = ""):
        self.name = name
        self.passed = passed
        self.message = message
        self.error = error
        self.duration = 0.0


class SmartTester:
    """智能测试器"""

    def __init__(self):
        self.results: List[TestResult] = []
        self.issues: List[str] = []
        self.warnings: List[str] = []

    def add_result(self, result: TestResult):
        """添加测试结果"""
        self.results.append(result)
        if not result.passed:
            self.issues.append(f"{result.name}: {result.error}")

    def add_warning(self, warning: str):
        """添加警告"""
        self.warnings.append(warning)

    def test_imports(self) -> TestResult:
        """测试 1: 模块导入"""
        print("\n[测试 1] 检查所有模块导入...")
        start = time.time()

        try:
            # 所有必要的导入已在文件顶部完成
            result = TestResult(
                "模块导入",
                True,
                "所有必要模块导入成功"
            )
        except Exception as e:
            result = TestResult(
                "模块导入",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}: {result.message or result.error}")
        return result

    def test_configuration(self) -> TestResult:
        """测试 2: 配置加载"""
        print("\n[测试 2] 检查配置加载...")
        start = time.time()

        try:
            settings = get_settings()

            # 检查关键配置
            checks = []
            checks.append(("LLM 后端", settings.llm_backend))
            checks.append(("嵌入模型", settings.embedding_model))
            checks.append(("向量数据库路径", settings.vector_db_path))
            checks.append(("文档上传目录", settings.upload_dir))

            print(f"  配置详情:")
            for name, value in checks:
                print(f"    - {name}: {value}")

            result = TestResult(
                "配置加载",
                True,
                f"配置加载成功 (后端: {settings.llm_backend})"
            )
        except Exception as e:
            result = TestResult(
                "配置加载",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def test_document_processor(self) -> TestResult:
        """测试 3: 文档处理器"""
        print("\n[测试 3] 检查文档处理器...")
        start = time.time()

        try:
            settings = get_settings()
            processor = DocumentProcessor(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap
            )

            # 测试处理一个文档
            test_doc = Path(__file__).parent / "sample_documents" / "python_basics.md"
            if not test_doc.exists():
                raise FileNotFoundError(f"测试文档不存在: {test_doc}")

            chunks = processor.process_document(str(test_doc))

            print(f"  文档分块结果:")
            print(f"    - 文档: python_basics.md")
            print(f"    - 分块数量: {len(chunks)}")
            print(f"    - 块大小: {settings.chunk_size}")
            print(f"    - 重叠大小: {settings.chunk_overlap}")

            if len(chunks) == 0:
                raise ValueError("文档分块失败，未生成任何块")

            result = TestResult(
                "文档处理器",
                True,
                f"成功处理文档，生成 {len(chunks)} 个文本块"
            )
        except Exception as e:
            result = TestResult(
                "文档处理器",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def test_embeddings(self) -> TestResult:
        """测试 4: 嵌入生成"""
        print("\n[测试 4] 检查嵌入生成器...")
        start = time.time()

        try:
            settings = get_settings()
            print(f"  加载嵌入模型: {settings.embedding_model}")
            print(f"  (首次加载可能需要下载模型，请耐心等待...)")

            embedding_gen = get_embedding_generator(settings.embedding_model)

            # 测试生成嵌入
            test_text = "这是一个测试文本"
            embedding = embedding_gen.generate_embedding(test_text)

            print(f"  嵌入生成结果:")
            print(f"    - 向量维度: {len(embedding)}")
            print(f"    - 向量类型: {type(embedding)}")

            if len(embedding) == 0:
                raise ValueError("嵌入向量为空")

            result = TestResult(
                "嵌入生成",
                True,
                f"成功生成 {len(embedding)} 维嵌入向量"
            )
        except Exception as e:
            result = TestResult(
                "嵌入生成",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def test_vector_store(self) -> TestResult:
        """测试 5: 向量存储"""
        print("\n[测试 5] 检查向量存储...")
        start = time.time()

        try:
            settings = get_settings()
            vector_store = VectorStore(settings.vector_db_path)

            # 清空数据库
            print(f"  清空现有数据...")
            vector_store.reset_database()

            # 测试添加文档
            test_texts = ["测试文本1", "测试文本2", "测试文本3"]
            test_embeddings = [[0.1] * 384, [0.2] * 384, [0.3] * 384]
            test_metadatas = [
                {"source_file": "test.txt", "chunk_index": i}
                for i in range(3)
            ]

            vector_store.add_documents(
                texts=test_texts,
                embeddings=test_embeddings,
                metadatas=test_metadatas
            )

            # 检查统计
            stats = vector_store.get_collection_stats()

            print(f"  向量存储结果:")
            print(f"    - 存储路径: {settings.vector_db_path}")
            print(f"    - 文本块数量: {stats['total_chunks']}")
            print(f"    - 文档数量: {stats['total_documents']}")

            if stats['total_chunks'] != 3:
                raise ValueError(f"预期 3 个文本块，实际 {stats['total_chunks']} 个")

            # 清理测试数据
            vector_store.reset_database()

            result = TestResult(
                "向量存储",
                True,
                f"成功存储和检索向量数据"
            )
        except Exception as e:
            result = TestResult(
                "向量存储",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def test_retriever(self) -> TestResult:
        """测试 6: 文档检索"""
        print("\n[测试 6] 检查文档检索...")
        start = time.time()

        try:
            settings = get_settings()
            embedding_gen = get_embedding_generator(settings.embedding_model)
            vector_store = VectorStore(settings.vector_db_path)

            # 准备测试数据
            vector_store.reset_database()

            test_texts = [
                "Python 是一种编程语言",
                "机器学习是人工智能的一个分支",
                "今天天气很好"
            ]

            embeddings = embedding_gen.generate_batch_embeddings(test_texts, show_progress=False)
            metadatas = [
                {"source_file": "test.txt", "chunk_index": i}
                for i in range(len(test_texts))
            ]

            vector_store.add_documents(
                texts=test_texts,
                embeddings=[emb.tolist() for emb in embeddings],
                metadatas=metadatas
            )

            # 测试检索
            retriever = Retriever(
                vector_store=vector_store,
                embedding_generator=embedding_gen,
                top_k=settings.top_k,
                similarity_threshold=settings.similarity_threshold
            )

            question = "什么是 Python？"
            chunks = retriever.retrieve(question)

            print(f"  检索测试:")
            print(f"    - 问题: {question}")
            print(f"    - 检索到: {len(chunks)} 个相关块")
            if chunks:
                print(f"    - 最高相似度: {chunks[0].similarity_score:.3f}")

            # 清理
            vector_store.reset_database()

            result = TestResult(
                "文档检索",
                True,
                f"成功检索到 {len(chunks)} 个相关文档块"
            )
        except Exception as e:
            result = TestResult(
                "文档检索",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def test_llm_connection(self) -> TestResult:
        """测试 7: LLM 连接"""
        print("\n[测试 7] 检查 LLM 连接...")
        start = time.time()

        try:
            settings = get_settings()
            backend = settings.llm_backend

            print(f"  LLM 配置:")
            print(f"    - 后端: {backend}")

            if backend == "openai":
                print(f"    - Base URL: {settings.openai_base_url}")
                print(f"    - 模型: {settings.openai_model}")

                llm_handler = LLMHandler(
                    api_key=settings.openai_api_key,
                    model=settings.openai_model,
                    backend="openai",
                    base_url=settings.openai_base_url
                )
            elif backend == "ollama":
                print(f"    - Base URL: {settings.ollama_base_url}")
                print(f"    - 模型: {settings.ollama_model}")

                llm_handler = LLMHandler(
                    model=settings.ollama_model,
                    backend="ollama",
                    base_url=settings.ollama_base_url
                )
            elif backend == "claude":
                print(f"    - 模型: {settings.claude_model}")

                llm_handler = LLMHandler(
                    api_key=settings.anthropic_api_key,
                    model=settings.claude_model,
                    backend="claude"
                )
            else:
                raise ValueError(f"未知的后端: {backend}")

            # 测试连接
            print(f"  正在测试连接...")
            is_connected = llm_handler.check_connection()

            if is_connected:
                print(f"  ✓ LLM 服务连接成功")
                result = TestResult(
                    "LLM 连接",
                    True,
                    f"{backend} 服务连接成功"
                )
            else:
                print(f"  ✗ LLM 服务未连接")
                error_msg = f"{backend} 服务未运行"

                if backend == "openai":
                    error_msg += f"\n    请确保 MCP 服务运行在: {settings.openai_base_url}"
                    error_msg += f"\n    测试命令: curl {settings.openai_base_url}/models"
                elif backend == "ollama":
                    error_msg += "\n    请启动 Ollama: ollama serve"

                self.add_warning(error_msg)

                result = TestResult(
                    "LLM 连接",
                    False,
                    error=error_msg
                )
        except Exception as e:
            result = TestResult(
                "LLM 连接",
                False,
                error=str(e)
            )

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def test_end_to_end(self) -> TestResult:
        """测试 8: 端到端测试"""
        print("\n[测试 8] 端到端集成测试...")
        start = time.time()

        try:
            settings = get_settings()

            # 初始化所有组件
            print(f"  初始化组件...")
            document_processor = DocumentProcessor(
                chunk_size=settings.chunk_size,
                chunk_overlap=settings.chunk_overlap
            )
            embedding_gen = get_embedding_generator(settings.embedding_model)
            vector_store = VectorStore(settings.vector_db_path)
            retriever = Retriever(
                vector_store=vector_store,
                embedding_generator=embedding_gen,
                top_k=settings.top_k,
                similarity_threshold=settings.similarity_threshold
            )

            # 清空数据库
            vector_store.reset_database()

            # 加载测试文档
            print(f"  加载测试文档...")
            test_docs_dir = Path(__file__).parent / "sample_documents"
            test_docs = list(test_docs_dir.glob("*.md")) + list(test_docs_dir.glob("*.txt"))

            if not test_docs:
                raise FileNotFoundError("未找到测试文档")

            print(f"  找到 {len(test_docs)} 个测试文档:")
            for doc in test_docs:
                print(f"    - {doc.name}")

            # 处理文档
            print(f"  处理文档...")
            total_chunks = 0
            for doc_path in test_docs:
                chunks = document_processor.process_document(str(doc_path))
                texts = [chunk.content for chunk in chunks]
                embeddings = embedding_gen.generate_batch_embeddings(texts, show_progress=False)
                metadatas = [chunk.metadata for chunk in chunks]

                vector_store.add_documents(
                    texts=texts,
                    embeddings=[emb.tolist() for emb in embeddings],
                    metadatas=metadatas
                )

                total_chunks += len(chunks)
                print(f"    - {doc_path.name}: {len(chunks)} 个块")

            # 测试检索
            print(f"  测试检索功能...")
            test_questions = [
                "什么是 Python 的列表推导式？",
                "什么是监督学习？",
                "今天天气怎么样？"
            ]

            for question in test_questions:
                chunks = retriever.retrieve(question)
                print(f"    - \"{question}\"")
                print(f"      检索到 {len(chunks)} 个相关块")
                if chunks:
                    print(f"      最高相似度: {chunks[0].similarity_score:.3f}")

            # 检查统计
            stats = vector_store.get_collection_stats()
            print(f"  数据库统计:")
            print(f"    - 文档数: {stats['total_documents']}")
            print(f"    - 文本块数: {stats['total_chunks']}")

            result = TestResult(
                "端到端测试",
                True,
                f"成功处理 {len(test_docs)} 个文档，{total_chunks} 个文本块"
            )
        except Exception as e:
            result = TestResult(
                "端到端测试",
                False,
                error=str(e)
            )
            traceback.print_exc()

        result.duration = time.time() - start
        self.add_result(result)
        print(f"  {'✓' if result.passed else '✗'} {result.name}")
        return result

    def print_summary(self):
        """打印测试总结"""
        print("\n" + "=" * 70)
        print("测试总结")
        print("=" * 70)

        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)

        print(f"\n测试结果: {passed}/{total} 通过")
        print("-" * 70)

        for result in self.results:
            status = "✓ 通过" if result.passed else "✗ 失败"
            duration = f"({result.duration:.2f}s)"
            print(f"{status:8} | {result.name:20} | {duration:10}")
            if result.message:
                print(f"         | {result.message}")
            if result.error:
                print(f"         | 错误: {result.error}")

        if self.warnings:
            print("\n" + "=" * 70)
            print("⚠️  警告")
            print("=" * 70)
            for warning in self.warnings:
                print(f"\n{warning}")

        if self.issues:
            print("\n" + "=" * 70)
            print("❌ 发现的问题")
            print("=" * 70)
            for idx, issue in enumerate(self.issues, 1):
                print(f"\n{idx}. {issue}")

        print("\n" + "=" * 70)
        if passed == total:
            print("🎉 所有测试通过！")
        else:
            print(f"⚠️  {total - passed} 个测试失败")
        print("=" * 70)

        return passed == total


def main():
    """运行智能测试"""
    print("=" * 70)
    print("RAG 知识库问答系统 - 智能自动化测试")
    print("=" * 70)
    print("\n本测试会自动检测系统各个组件的状态")
    print("并提供详细的问题报告和优化建议\n")

    tester = SmartTester()

    # 运行所有测试
    tester.test_imports()
    tester.test_configuration()
    tester.test_document_processor()
    tester.test_embeddings()
    tester.test_vector_store()
    tester.test_retriever()
    tester.test_llm_connection()
    tester.test_end_to_end()

    # 打印总结
    all_passed = tester.print_summary()

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
