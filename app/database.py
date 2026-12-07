# -*- coding: utf-8 -*-
import os
import logging
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import ThreadedConnectionPool
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv(encoding="utf-8")

# Конфигурация подключения к PostgreSQL
DB_USER = os.getenv("DB_USER", "devops_rag")
DB_PASSWORD = os.getenv("DB_PASSWORD", "rag_secure_pass")
DB_NAME = os.getenv("DB_NAME", "knowledge_base")
DB_HOST = os.getenv("DB_HOST", "localhost")  # В Compose передаётся postgres.
DB_PORT = os.getenv("DB_PORT", "5432")

# Глобальный пул соединений
db_pool: Optional[ThreadedConnectionPool] = None


def init_db_pool(minconn: int = 1, maxconn: int = 10):
    """Инициализирует пул соединений PostgreSQL."""
    global db_pool
    if db_pool is None or db_pool.closed:
        try:
            db_pool = ThreadedConnectionPool(
                minconn=minconn,
                maxconn=maxconn,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD,
                host=DB_HOST,
                port=DB_PORT
            )
            logger.info("Пул соединений PostgreSQL успешно инициализирован.")
        except Exception as e:
            logger.error(f"Ошибка при инициализации пула соединений: {e}")
            raise e


def close_db_pool():
    """Безопасно закрывает пул соединений при остановке приложения."""
    global db_pool
    if db_pool and not db_pool.closed:
        db_pool.closeall()
        logger.info("Пул соединений PostgreSQL закрыт.")


@contextmanager
def get_db_connection():
    """Выдаёт соединение из пула, фиксирует транзакцию или откатывает её."""
    global db_pool
    if db_pool is None or db_pool.closed:
        init_db_pool()

    conn = db_pool.getconn()
    try:
        conn.set_client_encoding('UTF8')
        yield conn
    except Exception as e:
        conn.rollback()
        logger.error(f"Ошибка транзакции БД: {e}")
        raise e
    else:
        conn.commit()
    finally:
        if db_pool and not db_pool.closed:
            db_pool.putconn(conn)

# ФУНКЦИИ МЕНЕДЖМЕНТА СЕССИЙ И СООБЩЕНИЙ (CHAT MANAGEMENT)

def create_chat_session(user_id: str = "anonymous_devops") -> Optional[str]:
    """Создает новую чат-сессию и возвращает её session_id (UUID)."""
    sql = """
    INSERT INTO chat_sessions (user_id)
    VALUES (%s)
    RETURNING session_id;
    """
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (user_id,))
            res = cursor.fetchone()
            if res:
                session_id = str(res[0])
                logger.info(f"Создана новая сессия чата: {session_id}")
                return session_id
    return None


def add_chat_message(session_id: str, role: str, content: str) -> bool:
    """Сохраняет сообщение (user / assistant / system) в историю диалога."""
    sql = """
    INSERT INTO chat_messages (session_id, role, content)
    VALUES (%s, %s, %s);
    """
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (session_id, role, content))
            return True


def get_chat_history(session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
    """Получает хронологическую историю сообщений для указанной сессии."""
    sql = """
    SELECT role, content, created_at
    FROM chat_messages
    WHERE session_id = %s
    ORDER BY created_at ASC
    LIMIT %s;
    """
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, (session_id, limit))
            messages = cursor.fetchall()
            return [dict(msg) for msg in messages]


def session_exists(session_id: str) -> bool:
    """Проверяет существование сессии в базе данных."""
    sql = "SELECT 1 FROM chat_sessions WHERE session_id = %s;"
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, (session_id,))
            return cursor.fetchone() is not None
