"""Vector store module using ChromaDB."""

from typing import List, Dict, Optional, Tuple
import chromadb
from chromadb.config import Settings as ChromaSettings
import logging
import uuid

logger = logging.getLogger(__name__)


class VectorStore:
    """Manages vector storage and retrieval using ChromaDB."""

    def __init__(self, persist_directory: str = "./data/vector_db"):
        """
        Initialize the vector store.

        Args:
            persist_directory: Directory for persistent storage
        """
        self.persist_directory = persist_directory

        # Initialize ChromaDB client with persistence
        self.client = chromadb.Client(
            ChromaSettings(
                persist_directory=persist_directory,
                is_persistent=True
            )
        )

        # Get or create collection
        self.collection_name = "documents"
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Document chunks with embeddings"}
        )

        logger.info(f"Vector store initialized at: {persist_directory}")

    def add_documents(
        self,
        texts: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """
        Add documents to the vector store.

        Args:
            texts: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: Optional list of document IDs

        Returns:
            List of document IDs
        """
        if not texts:
            return []

        # Generate IDs if not provided
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in texts]

        # Add to collection
        self.collection.add(
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )

        logger.info(f"Added {len(texts)} documents to vector store")
        return ids

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5,
        filter_metadata: Optional[Dict] = None
    ) -> Tuple[List[str], List[Dict], List[float], List[str]]:
        """
        Search for similar documents.

        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return
            filter_metadata: Optional metadata filter

        Returns:
            Tuple of (texts, metadatas, distances, ids)
        """
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filter_metadata
        )

        # Extract results
        texts = results['documents'][0] if results['documents'] else []
        metadatas = results['metadatas'][0] if results['metadatas'] else []
        distances = results['distances'][0] if results['distances'] else []
        ids = results['ids'][0] if results['ids'] else []

        # Convert distances to similarity scores (ChromaDB uses L2 distance)
        # Similarity = 1 / (1 + distance)
        similarities = [1 / (1 + d) for d in distances]

        logger.info(f"Retrieved {len(texts)} documents from vector store")

        return texts, metadatas, similarities, ids

    def delete_by_source(self, source_file: str) -> int:
        """
        Delete all documents from a specific source file.

        Args:
            source_file: Name of the source file

        Returns:
            Number of documents deleted
        """
        # Get all documents with this source
        results = self.collection.get(
            where={"source_file": source_file}
        )

        if not results['ids']:
            return 0

        # Delete documents
        self.collection.delete(ids=results['ids'])

        count = len(results['ids'])
        logger.info(f"Deleted {count} documents from source: {source_file}")
        return count

    def delete_by_ids(self, ids: List[str]) -> None:
        """
        Delete documents by IDs.

        Args:
            ids: List of document IDs to delete
        """
        if not ids:
            return

        self.collection.delete(ids=ids)
        logger.info(f"Deleted {len(ids)} documents")

    def get_all_sources(self) -> List[str]:
        """
        Get list of all source files in the database.

        Returns:
            List of unique source file names
        """
        # Get all documents
        results = self.collection.get()

        if not results['metadatas']:
            return []

        # Extract unique source files
        sources = set()
        for metadata in results['metadatas']:
            if 'source_file' in metadata:
                sources.add(metadata['source_file'])

        return sorted(list(sources))

    def get_collection_stats(self) -> Dict:
        """
        Get statistics about the collection.

        Returns:
            Dictionary with collection statistics
        """
        count = self.collection.count()
        sources = self.get_all_sources()

        stats = {
            'total_chunks': count,
            'total_documents': len(sources),
            'sources': sources
        }

        return stats

    def reset_database(self) -> None:
        """Delete all documents from the database."""
        self.client.delete_collection(self.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "Document chunks with embeddings"}
        )
        logger.warning("Vector database has been reset")

    def check_duplicate(self, file_hash: str) -> bool:
        """
        Check if a document with the given hash already exists.

        Args:
            file_hash: MD5 hash of the file content

        Returns:
            True if duplicate exists, False otherwise
        """
        results = self.collection.get(
            where={"file_hash": file_hash}
        )

        return len(results['ids']) > 0
