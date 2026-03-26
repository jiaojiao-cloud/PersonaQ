"""Configuration management for the RAG system."""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # LLM Backend Configuration
    llm_backend: str = Field(
        default="openai",
        description="LLM backend: 'openai', 'ollama', or 'claude'"
    )

    # OpenAI-compatible API (MCP CatPaw)
    openai_base_url: str = Field(
        default="http://localhost:8080/v1",
        description="OpenAI-compatible API base URL"
    )

    openai_api_key: str = Field(
        default="catpaw",
        description="API key for OpenAI-compatible API"
    )

    openai_model: str = Field(
        default="gpt-3.5-turbo",
        description="Model name for OpenAI-compatible API"
    )

    # Ollama Configuration
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Ollama API base URL"
    )

    ollama_model: str = Field(
        default="llama3.2",
        description="Ollama model name"
    )

    # Claude API Configuration
    anthropic_api_key: str = Field(
        default="",
        description="Anthropic API key for Claude"
    )

    # Embedding Model
    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Sentence transformer model name"
    )

    # Chunking Configuration
    chunk_size: int = Field(
        default=800,
        description="Maximum characters per chunk"
    )
    chunk_overlap: int = Field(
        default=200,
        description="Overlap between chunks"
    )

    # Retrieval Configuration
    top_k: int = Field(
        default=5,
        description="Number of top documents to retrieve"
    )
    similarity_threshold: float = Field(
        default=0.5,
        description="Minimum similarity score for retrieval"
    )

    # Vector Database
    vector_db_path: str = Field(
        default="./data/vector_db",
        description="Path to ChromaDB storage"
    )

    # Upload Directory
    upload_dir: str = Field(
        default="./data/uploads",
        description="Directory for uploaded files"
    )

    # Claude Model
    claude_model: str = Field(
        default="claude-sonnet-4-6",
        description="Claude model to use"
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or create settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings


def reload_settings() -> Settings:
    """Reload settings from environment."""
    global _settings
    _settings = Settings()
    return _settings
