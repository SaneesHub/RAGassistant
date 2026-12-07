import asyncio
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from fastapi.testclient import TestClient
from llama_index.core import Settings
from llama_index.core.embeddings import MockEmbedding
from llama_index.core.vector_stores.utils import metadata_dict_to_node

import ingest
import main
import rag_engine
import storage


class MemoryConnection:
    """Имитирует транзакции реестра и чанков без внешней БД."""

    def __init__(self):
        """Создаёт пустую тестовую базу."""
        self.documents = {}
        self.rows = []
        self.result = []

    def __enter__(self):
        """Запоминает состояние для возможного отката."""
        self.snapshot = copy.deepcopy((self.documents, self.rows))
        return self

    def __exit__(self, exc_type, exc, traceback):
        """Восстанавливает состояние при исключении."""
        if exc_type:
            self.documents, self.rows = self.snapshot

    def cursor(self):
        """Возвращает тестовый курсор."""
        return MemoryCursor(self)


class MemoryCursor:
    """Выполняет используемые конвейером служебные операции."""

    def __init__(self, connection):
        """Сохраняет соединение тестового курсора."""
        self.connection = connection

    def __enter__(self):
        """Открывает контекст курсора."""
        return self

    def __exit__(self, *args):
        """Закрывает контекст курсора."""

    def execute(self, sql, params=()):
        """Изменяет тестовые данные согласно типу SQL-операции."""
        db = self.connection
        if sql.startswith("SELECT doc_id"):
            db.result = [(key, value[1]) for key, value in db.documents.items()]
        elif sql.startswith("DELETE FROM data_"):
            db.rows = [row for row in db.rows if row[2].adapted["doc_id"] != params[0]]
        elif sql.startswith("DELETE FROM knowledge_documents"):
            db.documents.pop(params[0], None)
        elif sql.startswith("INSERT INTO knowledge_documents"):
            db.documents[params[0]] = (params[1], params[2])
        else:
            raise AssertionError(sql)

    def fetchall(self):
        """Возвращает результат последнего чтения."""
        return self.connection.result


def save_rows(cursor, sql, rows, **kwargs):
    """Имитирует пакетную запись чанков в текущей транзакции."""
    cursor.connection.rows.extend(rows)


class IngestionTests(unittest.TestCase):
    """Проверяет метаданные и синхронизацию содержимого."""

    def setUp(self):
        """Создаёт временный корпус и локальную модель эмбеддингов."""
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "metric.md"
        self.db = MemoryConnection()
        Settings.embed_model = MockEmbedding(embed_dim=768)

    def write_article(self, body="Описание метрики CPU.", version="8.0"):
        """Записывает статью с проверяемыми метаданными."""
        self.path.write_text(
            f"---\ntitle: Метрики\nsource_url: https://example.org/api\n"
            f"section: CPU\npriority: P0\nproduct_version: '{version}'\n---\n# Метрики\n{body}\n",
            encoding="utf-8",
        )

    def sync(self):
        """Синхронизирует временный корпус с тестовой базой."""
        with patch.object(ingest, "execute_values", side_effect=save_rows):
            return ingest.sync_documents(self.db, ingest.load_documents(self.root))

    def test_metadata_round_trip_and_stable_id(self):
        """Метаданные сохраняются в формате PGVectorStore."""
        self.write_article()
        first = ingest.read_document(self.path, self.root)
        self.assertEqual(self.sync()["updated"], 1)
        row = self.db.rows[0]
        node = metadata_dict_to_node(row[2].adapted, text=row[1])
        self.assertEqual(node.ref_doc_id, first.doc_id)
        self.assertEqual(node.metadata["source_url"], "https://example.org/api")
        self.assertEqual(node.metadata["product_version"], "8.0")
        self.assertEqual(node.metadata["priority"], "P0")
        self.write_article(version="8.1")
        second = ingest.read_document(self.path, self.root)
        self.assertEqual(first.doc_id, second.doc_id)
        self.assertNotEqual(first.metadata["content_hash"], second.metadata["content_hash"])

    def test_repeat_update_and_delete(self):
        """Повторный запуск не дублирует статьи, изменения заменяются."""
        self.write_article()
        self.sync()
        count = len(self.db.rows)
        with patch.object(MockEmbedding, "get_text_embedding_batch", side_effect=AssertionError("Повторный embedding")):
            self.assertEqual(self.sync(), {"updated": 0, "deleted": 0, "unchanged": 1})
        self.assertEqual(len(self.db.rows), count)
        self.write_article(body="Изменённая метрика.")
        self.assertEqual(self.sync()["updated"], 1)
        self.assertEqual(len(self.db.rows), count)
        self.assertIn("Изменённая", self.db.rows[0][1])
        self.path.unlink()
        self.assertEqual(self.sync()["deleted"], 1)
        self.assertFalse(self.db.rows)
        self.assertFalse(self.db.documents)

    def test_embedding_failure_preserves_previous_index(self):
        """Ошибка модели не удаляет предыдущую версию статьи."""
        self.write_article()
        self.sync()
        before = copy.deepcopy((self.db.documents, [row[1] for row in self.db.rows]))
        self.write_article(body="Новая версия")
        with patch.object(MockEmbedding, "get_text_embedding_batch", side_effect=RuntimeError("Ollama offline")):
            with self.assertRaises(RuntimeError):
                self.sync()
        self.assertEqual((self.db.documents, [row[1] for row in self.db.rows]), before)

    def test_write_failure_rolls_back_deletion(self):
        """Ошибка записи откатывает удаление старых чанков."""
        self.write_article()
        self.sync()
        old_texts = [row[1] for row in self.db.rows]
        self.write_article(body="Новая версия")
        with patch.object(ingest, "execute_values", side_effect=RuntimeError("Write failed")):
            with self.assertRaises(RuntimeError):
                ingest.sync_documents(self.db, ingest.load_documents(self.root))
        self.assertEqual([row[1] for row in self.db.rows], old_texts)

    def test_invalid_metadata_and_empty_files(self):
        """Некорректные метаданные отклоняются, пустые файлы пропускаются."""
        self.path.write_text("", encoding="utf-8")
        self.assertEqual(ingest.load_documents(self.root), [])
        self.path.write_text("---\n- invalid\n---\nBody", encoding="utf-8")
        with self.assertRaises(ValueError):
            ingest.load_documents(self.root)
        self.path.write_text("---\nsource_url: javascript:alert(1)\n---\nBody", encoding="utf-8")
        with self.assertRaises(ValueError):
            ingest.load_documents(self.root)
        with self.assertRaises(FileNotFoundError):
            ingest.load_documents(self.root / "missing")


class RuntimeTests(unittest.TestCase):
    """Проверяет реальные интерфейсы библиотек без внешних сервисов."""

    def test_technical_identifier_adds_missing_source(self):
        """Точное имя API возвращает статью, пропущенную общим поиском."""
        from llama_index.core.schema import NodeWithScore, QueryBundle, TextNode
        wrong = NodeWithScore(node=TextNode(id_="wrong", text="max_train_size"))
        exact = NodeWithScore(node=TextNode(id_="exact", text="maxSample игнорируется для истории"))
        with patch.object(rag_engine, "get_index") as index:
            index.return_value.as_retriever.return_value.retrieve.return_value = [exact]
            result = rag_engine.TechnicalIdentifierSources().postprocess_nodes(
                [wrong, exact], query_bundle=QueryBundle("Ограничивает ли maxSample число samples?")
            )
            self.assertEqual([node.node_id for node in result], ["exact"])
            index.return_value.as_retriever.return_value.retrieve.assert_called_once_with("maxSample")

    def test_real_engine_construction(self):
        """Закреплённая версия создаёт оба движка с гибридным поиском."""
        rag_engine.get_index.cache_clear()
        rag_engine.get_chat_session.cache_clear()
        query = rag_engine.get_query_engine()
        chat = rag_engine.get_chat_engine("actual-construction")
        self.assertEqual(query.retriever._vector_store_query_mode.value, "hybrid")
        self.assertEqual(chat._retriever._vector_store_query_mode.value, "hybrid")
        self.assertIn("{context_str}", query.get_prompts()["response_synthesizer:text_qa_template"].template)
        rag_engine.get_chat_session.cache_clear()
        rag_engine.get_index.cache_clear()

    def test_store_matches_schema_and_password_encoding(self):
        """Адаптер принимает настройки и корректно кодирует спецсимволы."""
        with patch.dict("os.environ", {"DB_PASSWORD": "a@b:/?#", "DB_PORT": "5544"}):
            from sqlalchemy import make_url
            url = make_url(storage.get_database_url())
            self.assertEqual(url.password, "a@b:/?#")
            self.assertEqual(url.port, 5544)
        store = storage.get_vector_store()
        self.assertTrue(store.hybrid_search)
        self.assertEqual(store._table_class.__tablename__, "data_devops_knowledge_base")
        self.assertIn("text_search_tsv", store._table_class.__table__.columns)

    def test_sparse_query_does_not_use_server_default_config(self):
        """Оба этапа разбора используют simple, сохраняя точные имена API."""
        from sqlalchemy.dialects import postgresql
        statement = storage.get_vector_store()._build_sparse_query("maxSample", 3)
        compiled = statement.compile(dialect=postgresql.dialect())
        sql = str(compiled)
        self.assertIn("to_tsquery(CAST(", sql)
        self.assertIn("plainto_tsquery(CAST(", sql)
        self.assertIn("simple", compiled.params.values())

    def test_model_host_and_session_isolation(self):
        """Модели используют Ollama, память разделена по ID сессии."""
        from config import configure_models
        configure_models.cache_clear()
        with patch.dict("os.environ", {"OLLAMA_HOST": "http://ollama:11434", "OLLAMA_TIMEOUT": "300"}):
            configure_models()
            self.assertEqual(Settings.llm.base_url, "http://ollama:11434")
            self.assertEqual(Settings.embed_model.base_url, "http://ollama:11434")
            self.assertEqual(Settings.llm.request_timeout, 300)
            self.assertEqual(Settings.llm.temperature, 0.0)
        rag_engine.get_chat_session.cache_clear()
        with patch.object(rag_engine, "get_index") as index:
            index.return_value.as_chat_engine.side_effect = [Mock(), Mock()]
            first = rag_engine.get_chat_engine("first")
            self.assertIs(first, rag_engine.get_chat_engine("first"))
            self.assertIsNot(first, rag_engine.get_chat_engine("second"))
            self.assertEqual(index.return_value.as_chat_engine.call_args.kwargs["vector_store_query_mode"], "hybrid")
        rag_engine.get_chat_session.cache_clear()
        configure_models.cache_clear()

    def test_sse_sources_tokens_and_error(self):
        """API передаёт структурированные источники, токены и ошибки."""
        async def tokens():
            """Имитирует поток модели."""
            yield "Ответ"

        node = SimpleNamespace(metadata={"title": "API", "source_url": "https://example.org", "product_version": "8"})
        engine = SimpleNamespace(astream_chat=AsyncMock(return_value=SimpleNamespace(
            source_nodes=[node, node], async_response_gen=tokens,
        )))
        with patch.object(main, "configure_models"), patch.object(main, "initialize_database"), \
             patch.object(main, "get_vector_store", return_value=SimpleNamespace(close=AsyncMock())), \
             patch.object(main, "get_chat_session", return_value=(engine, asyncio.Lock())):
            with TestClient(main.app) as client:
                response = client.post("/chat/stream", json={"message": "Вопрос"})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.headers["X-Session-ID"])
                events = [json.loads(line[6:]) for line in response.text.splitlines() if line.startswith("data: ")]
                self.assertEqual(len(events[0]["content"]), 1)
                self.assertEqual(events[0]["content"][0]["url"], "https://example.org")
                self.assertEqual(events[1], {"type": "token", "content": "Ответ"})
                engine.astream_chat.side_effect = RuntimeError("offline")
                response = client.post("/chat/stream", json={"message": "Вопрос"})
                self.assertIn('"type": "error"', response.text)
                self.assertEqual(client.post("/chat/stream", json={"message": ""}).status_code, 422)

    def test_ingest_status_and_concurrent_launch(self):
        """Фоновая загрузка сообщает итог и отклоняет параллельный запуск."""
        with patch.object(main, "configure_models"), patch.object(main, "initialize_database"), \
             patch.object(main, "get_vector_store", return_value=SimpleNamespace(close=AsyncMock())), \
             patch.object(main, "run_ingestion", return_value={"updated": 1, "deleted": 0, "unchanged": 0}):
            with TestClient(main.app) as client:
                self.assertEqual(client.post("/ingest").status_code, 202)
                self.assertEqual(client.get("/ingest/status").json()["status"], "completed")
                main.ingestion_lock.acquire()
                try:
                    self.assertEqual(client.post("/ingest").status_code, 409)
                finally:
                    main.ingestion_lock.release()

    def test_empty_generation_emits_error(self):
        """Пустой поток после внутреннего сбоя не выдаётся за успешный ответ."""
        async def empty_tokens():
            """Имитирует библиотеку, скрывшую ошибку модели."""
            for token in ():
                yield token

        response = SimpleNamespace(source_nodes=[], async_response_gen=empty_tokens)
        engine = SimpleNamespace(astream_chat=AsyncMock(return_value=response))
        with patch.object(main, "configure_models"), patch.object(main, "initialize_database"), \
             patch.object(main, "get_vector_store", return_value=SimpleNamespace(close=AsyncMock())), \
             patch.object(main, "get_chat_session", return_value=(engine, asyncio.Lock())):
            with TestClient(main.app) as client:
                result = client.post("/chat/stream", json={"message": "Вопрос"})
                self.assertIn('"type": "error"', result.text)


if __name__ == "__main__":
    unittest.main()
