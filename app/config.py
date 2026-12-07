import os
from functools import lru_cache

from dotenv import load_dotenv
from llama_index.core import Settings
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.llms.ollama import Ollama

load_dotenv(encoding="utf-8")


@lru_cache(maxsize=1)
def configure_models():
    """Настраивает одинаковые модели Ollama для загрузки и поиска."""
    base_url = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    Settings.llm = Ollama(
        model=os.getenv("LLM_MODEL", "qwen2.5:7b-instruct-q4_K_M"),
        base_url=base_url,
        request_timeout=float(os.getenv("OLLAMA_TIMEOUT", "300")),
        temperature=0.0,
    )
    Settings.embed_model = OllamaEmbedding(model_name="nomic-embed-text", base_url=base_url)
