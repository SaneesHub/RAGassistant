"""Ручная инициализация той же схемы, которую использует API."""
from app.storage import initialize_database


if __name__ == "__main__":
    initialize_database()
    print("Схема PostgreSQL и pgvector инициализирована.")
