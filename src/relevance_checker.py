"""Relevance checker module for detecting irrelevant questions."""

from typing import List
import logging

from src.retriever import RetrievedChunk

logger = logging.getLogger(__name__)


class RelevanceChecker:
    """Checks if a question is relevant to the document corpus."""

    def __init__(self, similarity_threshold: float = 0.5):
        """
        Initialize the relevance checker.

        Args:
            similarity_threshold: Minimum similarity score for relevance
        """
        self.similarity_threshold = similarity_threshold

    def check_retrieval_confidence(
        self,
        chunks: List[RetrievedChunk]
    ) -> tuple[bool, str]:
        """
        Check retrieval confidence based on similarity scores.

        Args:
            chunks: Retrieved document chunks

        Returns:
            Tuple of (is_relevant, reason)
        """
        if not chunks:
            return False, "没有找到任何相关文档"

        max_score = max(chunk.similarity_score for chunk in chunks)

        if max_score < self.similarity_threshold:
            return False, f"最高相似度 ({max_score:.2f}) 低于阈值 ({self.similarity_threshold})"

        return True, "找到相关文档"

    def check_semantic_relevance(
        self,
        question: str,
        chunks: List[RetrievedChunk]
    ) -> tuple[bool, str]:
        """
        Check semantic relevance of retrieved chunks to question.

        This is a simple heuristic check. For production, you might want
        to use the LLM to assess relevance.

        Args:
            question: User question
            chunks: Retrieved document chunks

        Returns:
            Tuple of (is_relevant, reason)
        """
        # Check if we have enough chunks
        if len(chunks) < 2:
            return False, "检索到的相关文档太少"

        # Check average similarity score
        avg_score = sum(chunk.similarity_score for chunk in chunks) / len(chunks)

        if avg_score < self.similarity_threshold * 0.8:
            return False, f"平均相似度 ({avg_score:.2f}) 较低"

        return True, "语义相关性检查通过"

    def explain_irrelevance(self, question: str, reason: str) -> str:
        """
        Generate user-friendly explanation for irrelevant question.

        Args:
            question: User question
            reason: Technical reason for irrelevance

        Returns:
            User-friendly explanation
        """
        explanation = f"""抱歉，我无法回答这个问题。

原因：{reason}

这可能是因为：
1. 您的问题与已上传的文档内容不相关
2. 文档中没有包含相关信息
3. 问题的表述方式与文档内容差异较大

建议：
- 尝试换一个问题
- 上传与问题相关的文档
- 使用文档中的关键词重新提问
"""
        return explanation

    def is_relevant(
        self,
        question: str,
        chunks: List[RetrievedChunk]
    ) -> tuple[bool, str]:
        """
        Comprehensive relevance check.

        Args:
            question: User question
            chunks: Retrieved document chunks

        Returns:
            Tuple of (is_relevant, explanation)
        """
        # Layer 1: Check retrieval confidence
        is_confident, reason = self.check_retrieval_confidence(chunks)
        if not is_confident:
            explanation = self.explain_irrelevance(question, reason)
            return False, explanation

        # Layer 2: Check semantic relevance
        is_semantic, reason = self.check_semantic_relevance(question, chunks)
        if not is_semantic:
            explanation = self.explain_irrelevance(question, reason)
            return False, explanation

        # All checks passed
        return True, "问题相关"
