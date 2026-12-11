"""Build the embedding and chat models named in the settings."""

import hashlib
import math
import re

from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel, SimpleChatModel

from .config import Settings


class HashEmbeddings(Embeddings):
    """Offline stand-in for tests: hashed bag of words. Not semantic."""

    dim = 256

    def embed_query(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for word in re.findall(r"[a-z0-9]+", text.lower()):
            digest = hashlib.sha256(word.encode()).digest()
            vector[int.from_bytes(digest[:4], "big") % self.dim] += 1.0
        norm = math.sqrt(sum(v * v for v in vector))
        if norm == 0:
            # Cosine distance is undefined for a zero vector.
            vector[0], norm = 1.0, 1.0
        return [v / norm for v in vector]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(t) for t in texts]


class ExtractiveChatModel(SimpleChatModel):
    """Offline stand-in for tests: quotes the start of source [1]."""

    @property
    def _llm_type(self) -> str:
        return "fake-extractive"

    def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
        match = re.search(r'<source id="1"[^>]*>\n(.*?)\n</source>', messages[-1].content, re.S)
        if not match:
            return "NOT_FOUND"
        return f"{' '.join(match.group(1).split())[:200]} [1]"


def get_embeddings(settings: Settings) -> Embeddings:
    if settings.embedding_provider == "fake":
        return HashEmbeddings()
    if settings.embedding_provider == "ollama":
        from langchain_ollama import OllamaEmbeddings

        return OllamaEmbeddings(model=settings.embedding_model, base_url=settings.ollama_base_url)
    from langchain_openai import OpenAIEmbeddings

    return OpenAIEmbeddings(
        model=settings.embedding_model,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
        # OpenAI-compatible servers expect strings, not OpenAI token ids.
        check_embedding_ctx_length=False,
        dimensions=settings.embedding_dimensions,
        # Gemini accepts at most 100 inputs per request.
        chunk_size=100,
        max_retries=settings.max_retries,
    )


def get_chat_model(settings: Settings) -> BaseChatModel:
    if settings.llm_provider == "fake":
        return ExtractiveChatModel()
    if settings.llm_provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(
            model=settings.llm_model, base_url=settings.ollama_base_url, temperature=0
        )
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=settings.llm_model,
        base_url=settings.openai_base_url,
        api_key=settings.openai_api_key,
        temperature=0,
        max_retries=settings.max_retries,
    )
