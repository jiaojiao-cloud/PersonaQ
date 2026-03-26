"""Document processing module for loading and chunking documents."""

from typing import List, Dict, Tuple
from dataclasses import dataclass
from pathlib import Path
import hashlib
from datetime import datetime
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import TextLoader
import re


@dataclass
class DocumentChunk:
    """Represents a chunk of a document with metadata."""
    content: str
    metadata: Dict[str, any]
    chunk_index: int


class DocumentProcessor:
    """Handles document loading, chunking, and metadata extraction."""

    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 200):
        """
        Initialize the document processor.

        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Overlap between consecutive chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
        )

    def load_document(self, file_path: str) -> Tuple[str, Dict]:
        """
        Load a document from file.

        Args:
            file_path: Path to the document file

        Returns:
            Tuple of (content, metadata)

        Raises:
            ValueError: If file format is not supported
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Check file extension
        if path.suffix.lower() not in ['.txt', '.md']:
            raise ValueError(f"Unsupported file format: {path.suffix}")

        # Try different encodings
        encodings = ['utf-8', 'gbk', 'gb2312', 'latin-1']
        content = None

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue

        if content is None:
            raise ValueError(f"Could not decode file with supported encodings: {encodings}")

        # Extract metadata
        metadata = self.extract_metadata(file_path, content)

        return content, metadata

    def extract_metadata(self, file_path: str, content: str) -> Dict:
        """
        Extract metadata from file.

        Args:
            file_path: Path to the file
            content: File content

        Returns:
            Dictionary of metadata
        """
        path = Path(file_path)

        # Calculate file hash for duplicate detection
        file_hash = hashlib.md5(content.encode('utf-8')).hexdigest()

        metadata = {
            'source_file': path.name,
            'file_path': str(path.absolute()),
            'file_hash': file_hash,
            'upload_timestamp': datetime.now().isoformat(),
            'file_size': len(content),
            'file_type': path.suffix.lower(),
        }

        return metadata

    def extract_section_title(self, text: str, is_markdown: bool = False) -> str:
        """
        Extract section title from text.

        Args:
            text: Text content
            is_markdown: Whether the text is markdown format

        Returns:
            Section title or empty string
        """
        if not is_markdown:
            # For plain text, use first line if it's short
            first_line = text.split('\n')[0].strip()
            if len(first_line) < 100:
                return first_line
            return ""

        # For markdown, look for headers
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line.startswith('#'):
                # Remove # symbols and return
                return line.lstrip('#').strip()

        return ""

    def chunk_document(self, content: str, metadata: Dict) -> List[DocumentChunk]:
        """
        Chunk document into smaller pieces.

        Args:
            content: Document content
            metadata: Document metadata

        Returns:
            List of DocumentChunk objects
        """
        is_markdown = metadata.get('file_type') == '.md'

        # Split text into chunks
        chunks = self.text_splitter.split_text(content)

        # Create DocumentChunk objects with metadata
        document_chunks = []
        for idx, chunk_text in enumerate(chunks):
            # Extract section title for this chunk
            section_title = self.extract_section_title(chunk_text, is_markdown)

            # Create chunk metadata
            chunk_metadata = {
                **metadata,
                'chunk_index': idx,
                'chunk_size': len(chunk_text),
                'section_title': section_title,
            }

            document_chunks.append(
                DocumentChunk(
                    content=chunk_text,
                    metadata=chunk_metadata,
                    chunk_index=idx
                )
            )

        return document_chunks

    def process_document(self, file_path: str) -> List[DocumentChunk]:
        """
        Process a document: load, extract metadata, and chunk.

        Args:
            file_path: Path to the document

        Returns:
            List of DocumentChunk objects
        """
        # Load document
        content, metadata = self.load_document(file_path)

        # Chunk document
        chunks = self.chunk_document(content, metadata)

        return chunks


def validate_file_format(file_path: str) -> bool:
    """
    Validate if file format is supported.

    Args:
        file_path: Path to the file

    Returns:
        True if supported, False otherwise
    """
    path = Path(file_path)
    return path.suffix.lower() in ['.txt', '.md']
