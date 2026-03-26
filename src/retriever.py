"""Document retrieval module."""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import logging

from src.vector_store import VectorStore
from src.embeddings import EmbeddingGenerator

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    """Represents a retrieved document chunk with metadata."""
    content: str
    metadata: Dict
    similarity_score: float
    doc_id: str


class Retriever:
    """Handles document retrieval from vector store."""

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_generator: EmbeddingGenerator,
        top_k: int = 5,
        similarity_threshold: float = 0.5
    ):
        """
        Initialize the retriever.

        Args:
            vector_store: VectorStore instance
            embedding_generator: EmbeddingGenerator instance
            top_k: Number of documents to retrieve
            similarity_threshold: Minimum similarity score
        """
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator
        self.top_k = top_k
        self.similarity_threshold = similarity_threshold

    def retrieve(
        self,
        question: str,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict] = None
    ) -> List[RetrievedChunk]:
        """
        Retrieve relevant documents for a question.

        Args:
            question: User question
            top_k: Number of documents to retrieve (optional)
            filter_metadata: Optional metadata filter

        Returns:
            List of RetrievedChunk objects
        """
        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        # Use default top_k if not provided
        if top_k is None:
            top_k = self.top_k

        # Generate query embedding
        logger.info(f"Generating embedding for query: {question[:50]}...")
        query_embedding = self.embedding_generator.generate_embedding(question)

        # Search vector store
        texts, metadatas, similarities, ids = self.vector_store.search(
            query_embedding=query_embedding.tolist(),
            top_k=top_k,
            filter_metadata=filter_metadata
        )

        # Create RetrievedChunk objects
        retrieved_chunks = []
        for text, metadata, similarity, doc_id in zip(texts, metadatas, similarities, ids):
            chunk = RetrievedChunk(
                content=text,
                metadata=metadata,
                similarity_score=similarity,
                doc_id=doc_id
            )
            retrieved_chunks.append(chunk)

        # Filter by threshold
        filtered_chunks = self.filter_by_threshold(retrieved_chunks)

        logger.info(
            f"Retrieved {len(filtered_chunks)} chunks "
            f"(filtered from {len(retrieved_chunks)}) "
            f"above threshold {self.similarity_threshold}"
        )

        return filtered_chunks

    def filter_by_threshold(
        self,
        chunks: List[RetrievedChunk]
    ) -> List[RetrievedChunk]:
        """
        Filter chunks by similarity threshold.

        Args:
            chunks: List of RetrievedChunk objects

        Returns:
            Filtered list of chunks
        """
        return [
            chunk for chunk in chunks
            if chunk.similarity_score >= self.similarity_threshold
        ]

    def get_max_similarity(self, chunks: List[RetrievedChunk]) -> float:
        """
        Get maximum similarity score from chunks.

        Args:
            chunks: List of RetrievedChunk objects

        Returns:
            Maximum similarity score, or 0.0 if no chunks
        """
        if not chunks:
            return 0.0
        return max(chunk.similarity_score for chunk in chunks)

    def format_context(self, chunks: List[RetrievedChunk]) -> str:
        """
        Format retrieved chunks into context string.

        Args:
            chunks: List of RetrievedChunk objects

        Returns:
            Formatted context string
        """
        if not chunks:
            return ""

        context_parts = []
        for idx, chunk in enumerate(chunks, 1):
            source = chunk.metadata.get('source_file', 'Unknown')
            section = chunk.metadata.get('section_title', '')

            # Format chunk
            header = f"[文档{idx} - {source}"
            if section:
                header += f", 章节: {section}"
            header += "]"

            context_parts.append(f"{header}\n{chunk.content}\n")

        return "\n".join(context_parts)

    def get_source_citations(self, chunks: List[RetrievedChunk]) -> List[Dict]:
        """
        Extract source citations from chunks.

        Args:
            chunks: List of RetrievedChunk objects

        Returns:
            List of citation dictionaries
        """
        citations = []
        seen = set()

        for chunk in chunks:
            source = chunk.metadata.get('source_file', 'Unknown')
            section = chunk.metadata.get('section_title', '')

            # Create unique key
            key = (source, section)
            if key in seen:
                continue

            seen.add(key)
            citations.append({
                'source_file': source,
                'section_title': section,
                'similarity_score': chunk.similarity_score
            })

        return citations


from typing import Optional
