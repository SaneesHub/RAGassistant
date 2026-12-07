import asyncio
import re
from functools import lru_cache

from llama_index.core import PromptTemplate, VectorStoreIndex
from llama_index.core.postprocessor.types import BaseNodePostprocessor

from config import configure_models
from storage import get_vector_store

SYSTEM_PROMPT = """
Вы — технический RAG-ассистент для разработчиков и DevOps-инженеров.
Отвечайте по-русски. Не переключайте язык ответа; названия API, продуктов,
параметров и URL сохраняйте в исходном виде.
Отвечайте только на основании найденной документации.
Если ответа в контексте нет, сообщите:
"В корпоративной документации отсутствует информация по данному запросу".
Не придумывайте параметры, API и решения проекта.
Не подменяйте указанный пользователем технический параметр похожим именем.
Сопровождайте технические утверждения ссылками на source_url из метаданных;
если URL отсутствует, указывайте title и source_path. Учитывайте product_version.
traffice_forecast — отдельный проект прогнозирования нагрузки; интеграция
RAG в него не предполагается. Его готовый прикладной код в базе не требуется;
допустимы математические модели, документация и описания проектных решений.
"""


class TechnicalIdentifierSources(BaseNodePostprocessor):
    """Дополняет контекст точными совпадениями технических имён."""

    def _postprocess_nodes(self, nodes, query_bundle=None):
        """Поднимает найденные camelCase, snake_case и составные имена API."""
        if query_bundle is None:
            return nodes
        words = re.findall(r"\b[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*\b", query_bundle.query_str)
        identifiers = list(dict.fromkeys(
            word for word in words if "_" in word or "." in word
            or (any(char.islower() for char in word) and any(char.isupper() for char in word))
        ))
        if not identifiers:
            return nodes
        retriever = get_index().as_retriever(
            similarity_top_k=3, vector_store_query_mode="sparse"
        )
        exact_nodes = retriever.retrieve(" ".join(identifiers))
        # Для одного точного имени параметра посторонние темы не нужны.
        if len(identifiers) == 1:
            name = identifiers[0]
            if name[0].islower() and any(char.isupper() for char in name) and name != "vCenter":
                return exact_nodes[:3]
        selected = []
        seen = set()
        for node in exact_nodes + nodes:
            if node.node_id not in seen:
                selected.append(node)
                seen.add(node.node_id)
        return selected[:6]


@lru_cache(maxsize=1)
def get_index():
    """Подключает общий индекс с локальными моделями Ollama."""
    configure_models()
    return VectorStoreIndex.from_vector_store(vector_store=get_vector_store())


def get_query_engine():
    """Создаёт гибридный поиск для одиночных вопросов."""
    engine = get_index().as_query_engine(
        similarity_top_k=3, sparse_top_k=3, vector_store_query_mode="hybrid",
        node_postprocessors=[TechnicalIdentifierSources()],
    )
    engine.update_prompts({
        "response_synthesizer:text_qa_template": PromptTemplate(
            SYSTEM_PROMPT + "\nКонтекст:\n{context_str}\nВопрос: {query_str}\nОтвет:"
        )
    })
    return engine


@lru_cache(maxsize=128)
def get_chat_session(session_id: str):
    """Хранит движок и блокировку для последних 128 сессий процесса."""
    engine = get_index().as_chat_engine(
        chat_mode="context", system_prompt=SYSTEM_PROMPT,
        similarity_top_k=3, sparse_top_k=3, vector_store_query_mode="hybrid",
        node_postprocessors=[TechnicalIdentifierSources()],
    )
    return engine, asyncio.Lock()


def get_chat_engine(session_id: str):
    """Возвращает движок чата с отдельной памятью сессии."""
    return get_chat_session(session_id)[0]
