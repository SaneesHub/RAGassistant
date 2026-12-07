import os
from functools import lru_cache
from pathlib import Path

import psycopg2
from dotenv import load_dotenv
from llama_index.vector_stores.postgres import PGVectorStore
from sqlalchemy import URL
from sqlalchemy import Text, cast, func, select, text
from sqlalchemy.dialects.postgresql import REGCONFIG

load_dotenv(encoding="utf-8")


class ConsistentPGVectorStore(PGVectorStore):
    """Исправляет повторную смену конфигурации поиска в адаптере 0.1.5."""

    def _build_sparse_query(self, query_str, limit, metadata_filters=None):
        """Разбирает и ранжирует запрос той же конфигурацией, что и индекс."""
        if query_str is None:
            raise ValueError("Для полнотекстового поиска требуется текст запроса")
        config = cast(self.text_search_config, REGCONFIG)
        parsed = func.plainto_tsquery(config, query_str)
        query = func.to_tsquery(config, func.replace(cast(parsed, Text), "&", "|"))
        table = self._table_class
        statement = (
            select(table.id, table.node_id, table.text, table.metadata_,
                   func.ts_rank(table.text_search_tsv, query).label("rank"))
            .where(table.text_search_tsv.op("@@")(query))
            .order_by(text("rank desc"))
        )
        return self._apply_filters_and_limit(statement, limit, metadata_filters)


def get_database_url(driver="postgresql"):
    """Собирает URL PostgreSQL с безопасным кодированием пароля."""
    return URL.create(
        drivername=driver,
        username=os.getenv("DB_USER", "devops_rag"),
        password=os.getenv("DB_PASSWORD", "rag_secure_pass"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "knowledge_base"),
    ).render_as_string(hide_password=False)


def connect_database():
    """Открывает соединение PostgreSQL для служебных транзакций."""
    return psycopg2.connect(get_database_url(), connect_timeout=10)


def initialize_database():
    """Создаёт общую схему приложения без удаления существующих данных."""
    schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    connection = connect_database()
    try:
        with connection, connection.cursor() as cursor:
            cursor.execute(schema)
    finally:
        connection.close()


@lru_cache(maxsize=1)
def get_vector_store():
    """Подключает pgvector и полнотекстовый поиск к общей схеме."""
    return ConsistentPGVectorStore.from_params(
        connection_string=get_database_url("postgresql+psycopg2"),
        async_connection_string=get_database_url("postgresql+asyncpg"),
        table_name="devops_knowledge_base", embed_dim=768,
        hybrid_search=True, text_search_config="simple",
        use_jsonb=True, perform_setup=False,
    )
