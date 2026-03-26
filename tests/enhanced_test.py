"""增强测试脚本 - 包含相似度阈值测试和优化建议"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from config.settings import get_settings
from src.document_processor import DocumentProcessor
from src.embeddings import get_embedding_generator
from src.vector_store import VectorStore
from src.retriever import Retriever


def test_similarity_thresholds():
    """测试不同相似度阈值的效果"""
    print("\n" + "=" * 70)
    print("相似度阈值优化测试")
    print("=" * 70)

    settings = get_settings()

    # 初始化组件
    document_processor = DocumentProcessor(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap
    )
    embedding_gen = get_embedding_generator(settings.embedding_model)
    vector_store = VectorStore(settings.vector_db_path)

    # 清空并加载测试文档
    print("\n准备测试数据...")
    vector_store.reset_database()

    test_docs_dir = Path(__file__).parent / "sample_documents"
    test_docs = list(test_docs_dir.glob("*.md")) + list(test_docs_dir.glob("*.txt"))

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
        print(f"  ✓ 加载: {doc_path.name} ({len(chunks)} 块)")

    # 测试问题
    test_questions = [
        ("什么是 Python 的列表推导式？", "python_basics.md"),
        ("如何在 Python 中读取文件？", "python_basics.md"),
        ("什么是监督学习？", "machine_learning.txt"),
        ("机器学习的工作流程是什么？", "machine_learning.txt"),
        ("今天天气怎么样？", None),  # 不相关问题
    ]

    # 测试不同阈值
    thresholds = [0.2, 0.3, 0.4, 0.5, 0.6]

    print("\n" + "=" * 70)
    print("测试不同相似度阈值的效果")
    print("=" * 70)

    results = {}

    for threshold in thresholds:
        print(f"\n阈值: {threshold}")
        print("-" * 70)

        retriever = Retriever(
            vector_store=vector_store,
            embedding_generator=embedding_gen,
            top_k=5,
            similarity_threshold=threshold
        )

        threshold_results = []

        for question, expected_source in test_questions:
            chunks = retriever.retrieve(question)

            if chunks:
                max_sim = max(c.similarity_score for c in chunks)
                sources = set(c.metadata.get('source_file', '') for c in chunks)
                found_expected = expected_source in sources if expected_source else False
            else:
                max_sim = 0.0
                sources = set()
                found_expected = False

            threshold_results.append({
                'question': question,
                'expected': expected_source,
                'found': len(chunks),
                'max_sim': max_sim,
                'sources': sources,
                'correct': found_expected or (expected_source is None and len(chunks) == 0)
            })

            status = "✓" if (found_expected or (expected_source is None and len(chunks) == 0)) else "✗"
            print(f"  {status} {question[:40]:40} | 检索: {len(chunks)} | 最高: {max_sim:.3f}")

        results[threshold] = threshold_results

        correct = sum(1 for r in threshold_results if r['correct'])
        print(f"  准确率: {correct}/{len(test_questions)} ({correct/len(test_questions)*100:.1f}%)")

    # 分析最佳阈值
    print("\n" + "=" * 70)
    print("阈值分析")
    print("=" * 70)

    best_threshold = None
    best_score = 0

    for threshold, threshold_results in results.items():
        correct = sum(1 for r in threshold_results if r['correct'])
        relevant_found = sum(1 for r in threshold_results if r['expected'] and r['found'] > 0)
        irrelevant_filtered = sum(1 for r in threshold_results if not r['expected'] and r['found'] == 0)

        score = correct / len(test_questions)

        print(f"\n阈值 {threshold}:")
        print(f"  - 总体准确率: {correct}/{len(test_questions)} ({score*100:.1f}%)")
        print(f"  - 相关问题检索成功: {relevant_found}/4")
        print(f"  - 不相关问题过滤: {irrelevant_filtered}/1")

        if score > best_score:
            best_score = score
            best_threshold = threshold

    print("\n" + "=" * 70)
    print(f"💡 推荐阈值: {best_threshold} (准确率: {best_score*100:.1f}%)")
    print("=" * 70)

    return best_threshold


def test_retrieval_quality():
    """测试检索质量"""
    print("\n" + "=" * 70)
    print("检索质量详细测试")
    print("=" * 70)

    settings = get_settings()

    embedding_gen = get_embedding_generator(settings.embedding_model)
    vector_store = VectorStore(settings.vector_db_path)
    retriever = Retriever(
        vector_store=vector_store,
        embedding_generator=embedding_gen,
        top_k=5,
        similarity_threshold=settings.similarity_threshold
    )

    # 测试问题
    test_cases = [
        {
            'question': '什么是 Python 的列表推导式？',
            'expected_keywords': ['列表', '推导', 'comprehension', 'for'],
            'category': '精确匹配'
        },
        {
            'question': '如何读取文件？',
            'expected_keywords': ['文件', 'file', 'open', 'read'],
            'category': '概念匹配'
        },
        {
            'question': 'Python 有哪些数据类型？',
            'expected_keywords': ['数据类型', 'int', 'str', 'list'],
            'category': '综合查询'
        },
        {
            'question': '什么是监督学习？',
            'expected_keywords': ['监督', 'supervised', '标签', '训练'],
            'category': '跨文档查询'
        },
    ]

    print(f"\n当前配置:")
    print(f"  - 相似度阈值: {settings.similarity_threshold}")
    print(f"  - Top-K: {settings.top_k}")
    print(f"  - 嵌入模型: {settings.embedding_model}")

    for test_case in test_cases:
        question = test_case['question']
        keywords = test_case['expected_keywords']
        category = test_case['category']

        print(f"\n{'-' * 70}")
        print(f"问题: {question}")
        print(f"类别: {category}")
        print(f"期望关键词: {', '.join(keywords)}")

        chunks = retriever.retrieve(question)

        if not chunks:
            print(f"  ⚠️  未检索到任何相关文档")
            print(f"  建议: 降低相似度阈值或检查文档内容")
            continue

        print(f"\n  检索结果: {len(chunks)} 个相关块")

        for idx, chunk in enumerate(chunks, 1):
            source = chunk.metadata.get('source_file', 'Unknown')
            section = chunk.metadata.get('section_title', '')
            sim = chunk.similarity_score

            # 检查关键词匹配
            content_lower = chunk.content.lower()
            matched_keywords = [kw for kw in keywords if kw.lower() in content_lower]

            print(f"\n  [{idx}] 相似度: {sim:.3f}")
            print(f"      来源: {source} - {section}")
            print(f"      匹配关键词: {', '.join(matched_keywords) if matched_keywords else '无'}")
            print(f"      内容预览: {chunk.content[:100]}...")

        # 评估质量
        all_matched_keywords = set()
        for chunk in chunks:
            content_lower = chunk.content.lower()
            all_matched_keywords.update(kw for kw in keywords if kw.lower() in content_lower)

        quality_score = len(all_matched_keywords) / len(keywords)

        print(f"\n  质量评分: {quality_score*100:.1f}%")
        if quality_score >= 0.5:
            print(f"  ✓ 检索质量良好")
        else:
            print(f"  ⚠️  检索质量需要改进")


def main():
    """运行增强测试"""
    print("=" * 70)
    print("RAG 系统 - 增强测试套件")
    print("=" * 70)

    # 测试相似度阈值
    best_threshold = test_similarity_thresholds()

    # 测试检索质量
    test_retrieval_quality()

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)
    print(f"\n💡 优化建议:")
    print(f"   1. 将相似度阈值设置为: {best_threshold}")
    print(f"   2. 在 .env 文件中修改: SIMILARITY_THRESHOLD={best_threshold}")
    print(f"   3. 重启应用以应用更改")
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()
