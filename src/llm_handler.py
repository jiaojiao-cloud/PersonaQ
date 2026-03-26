"""LLM handler module for LLM interaction (supports multiple backends)."""

from typing import List, Dict, Optional
from dataclasses import dataclass
import logging
import requests
import json

from src.retriever import RetrievedChunk

logger = logging.getLogger(__name__)

# Try to import OpenAI for OpenAI-compatible API
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI package not available. Install with: pip install openai")


@dataclass
class Answer:
    """Represents an answer with citations."""
    answer_text: str
    citations: List[Dict]
    has_answer: bool


class LLMHandler:
    """Handles interaction with LLM (supports OpenAI-compatible API, Ollama and Claude API)."""

    def __init__(
        self,
        api_key: str = None,
        model: str = "gpt-3.5-turbo",
        max_tokens: int = 2048,
        backend: str = "openai",  # "openai", "ollama", "claude"
        base_url: str = None
    ):
        """
        Initialize the LLM handler.

        Args:
            api_key: API key (e.g., "catpaw" for MCP)
            model: Model name
            max_tokens: Maximum tokens for response
            backend: Backend type ("openai", "ollama", "claude")
            base_url: Base URL for API (e.g., "http://localhost:8080/v1" for MCP)
        """
        self.api_key = api_key
        self.model = model
        self.max_tokens = max_tokens
        self.backend = backend
        self.base_url = base_url
        self.client = None

        if backend == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("OpenAI package is required. Install with: pip install openai")
            self.client = OpenAI(
                api_key=api_key or "dummy",
                base_url=base_url
            )
            logger.info(f"LLM handler initialized with OpenAI-compatible API: {base_url}, model: {model}")

        elif backend == "ollama":
            self.ollama_base_url = base_url or "http://localhost:11434"
            logger.info(f"LLM handler initialized with Ollama: {self.ollama_base_url}, model: {model}")

        elif backend == "claude":
            if not api_key:
                raise ValueError("API key is required for Claude API")
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=api_key)
            except ImportError:
                raise ImportError("anthropic package is required for Claude API. Install with: pip install anthropic")
            logger.info(f"LLM handler initialized with Claude API, model: {model}")

        else:
            raise ValueError(f"Unknown backend: {backend}")

    def construct_prompt(
        self,
        question: str,
        context_chunks: List[RetrievedChunk]
    ) -> str:
        """
        Construct prompt with context and question.

        Args:
            question: User question
            context_chunks: Retrieved document chunks

        Returns:
            Formatted prompt string
        """
        # Format context
        context_parts = []
        for idx, chunk in enumerate(context_chunks, 1):
            source = chunk.metadata.get('source_file', 'Unknown')
            section = chunk.metadata.get('section_title', '')

            header = f"[文档{idx} - {source}"
            if section:
                header += f", 章节: {section}"
            header += f"] (相似度: {chunk.similarity_score:.2f})"

            context_parts.append(f"{header}\n{chunk.content}\n")

        context_str = "\n".join(context_parts)

        # Construct full prompt
        prompt = f"""你是一个基于文档回答问题的智能助手。

上下文文档：
{context_str}

用户问题：{question}

指令：
1. 仅使用上述上下文中的信息回答问题
2. 在回答中引用来源，使用格式：[来源: 文件名, 章节: 标题]
3. 如果上下文不包含足够的信息来回答问题，请明确说明"根据提供的文档，我无法回答这个问题"
4. 回答要简洁、准确、有条理
5. 不要编造或推测上下文中没有的信息

请回答："""

        return prompt

    def generate_answer(
        self,
        question: str,
        context_chunks: List[RetrievedChunk]
    ) -> Answer:
        """
        Generate answer using LLM (Ollama or Claude API).

        Args:
            question: User question
            context_chunks: Retrieved document chunks

        Returns:
            Answer object
        """
        if not context_chunks:
            return Answer(
                answer_text="抱歉，我在知识库中没有找到与您的问题相关的内容。请尝试上传相关文档或换一个问题。",
                citations=[],
                has_answer=False
            )

        # Construct prompt
        prompt = self.construct_prompt(question, context_chunks)

        try:
            if self.backend == "openai":
                answer_text = self._call_openai(prompt)
            elif self.backend == "ollama":
                answer_text = self._call_ollama(prompt)
            elif self.backend == "claude":
                answer_text = self._call_claude(prompt)
            else:
                raise ValueError(f"Unknown backend: {self.backend}")

            # Check if answer indicates no information
            no_answer_phrases = [
                "无法回答",
                "没有找到",
                "没有相关信息",
                "不包含",
                "无法确定"
            ]

            has_answer = not any(phrase in answer_text for phrase in no_answer_phrases)

            # Extract citations
            citations = self._extract_citations(context_chunks)

            logger.info(f"Answer generated successfully (has_answer={has_answer})")

            return Answer(
                answer_text=answer_text,
                citations=citations,
                has_answer=has_answer
            )

        except Exception as e:
            logger.error(f"Error generating answer: {e}")
            return Answer(
                answer_text=f"抱歉，生成答案时出错：{str(e)}",
                citations=[],
                has_answer=False
            )

    def _call_openai(self, prompt: str) -> str:
        """
        Call OpenAI-compatible API (e.g., MCP CatPaw).

        Args:
            prompt: Prompt text

        Returns:
            Generated answer
        """
        logger.info(f"Calling OpenAI-compatible API with model: {self.model}")

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"OpenAI API 调用失败: {str(e)}")

    def _call_ollama(self, prompt: str) -> str:
        """
        Call Ollama API.

        Args:
            prompt: Prompt text

        Returns:
            Generated answer
        """
        logger.info(f"Calling Ollama API with model: {self.model}")

        url = f"{self.ollama_base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": self.max_tokens
            }
        }

        try:
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            result = response.json()
            return result.get("response", "")
        except requests.exceptions.ConnectionError:
            raise Exception(
                f"无法连接到 Ollama 服务 ({self.ollama_base_url})。"
                f"请确保 Ollama 已启动并运行。\n"
                f"启动命令: ollama serve"
            )
        except requests.exceptions.Timeout:
            raise Exception("Ollama 请求超时，请稍后重试")
        except Exception as e:
            raise Exception(f"Ollama API 调用失败: {str(e)}")

    def _call_claude(self, prompt: str) -> str:
        """
        Call Claude API.

        Args:
            prompt: Prompt text

        Returns:
            Generated answer
        """
        logger.info(f"Calling Claude API with model: {self.model}")

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        return response.content[0].text

    def _extract_citations(
        self,
        context_chunks: List[RetrievedChunk]
    ) -> List[Dict]:
        """
        Extract citation information from context chunks.

        Args:
            context_chunks: Retrieved document chunks

        Returns:
            List of citation dictionaries
        """
        citations = []
        seen = set()

        for chunk in context_chunks:
            source = chunk.metadata.get('source_file', 'Unknown')
            section = chunk.metadata.get('section_title', '')

            key = (source, section)
            if key in seen:
                continue

            seen.add(key)
            citations.append({
                'source_file': source,
                'section_title': section if section else '(无标题)',
                'similarity_score': chunk.similarity_score,
                'chunk_preview': chunk.content[:150] + "..." if len(chunk.content) > 150 else chunk.content
            })

        return citations

    def check_connection(self) -> bool:
        """
        Check if LLM service is available.

        Returns:
            True if service is available, False otherwise
        """
        try:
            if self.backend == "openai":
                # Check OpenAI-compatible API
                # Use a simple test request
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": "test"}],
                    max_tokens=5
                )
                return True
            elif self.backend == "ollama":
                # Check Ollama connection
                url = f"{self.ollama_base_url}/api/tags"
                response = requests.get(url, timeout=5)
                return response.status_code == 200
            elif self.backend == "claude":
                # Check Claude API
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=10,
                    messages=[{"role": "user", "content": "test"}]
                )
                return True
            return False
        except Exception as e:
            # Silently log the error without printing to console
            logger.debug(f"Connection check failed: {e}")
            return False
