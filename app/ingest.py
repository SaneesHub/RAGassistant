import hashlib
import json
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml
from llama_index.core import Document, Settings
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import MetadataMode
from llama_index.core.vector_stores.utils import node_to_metadata_dict
from psycopg2.extras import Json, execute_values

from config import configure_models
from storage import connect_database, initialize_database

INGEST_LOCK = 731426101
PIPELINE_VERSION = "markdown-v2-priority:nomic-embed-text:768:512:64"
METADATA_FIELDS = (
    "title", "source_url", "section", "product_version", "project",
    "verified_at", "status", "priority",
)


def read_document(path: Path, root: Path):
    """Читает Markdown и YAML-метаданные, присваивает стабильный ID."""
    raw = path.read_text(encoding="utf-8-sig")
    content = raw
    metadata = {}
    front_matter = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", raw, re.DOTALL)
    if front_matter:
        metadata = yaml.safe_load(front_matter.group(1)) or {}
        if not isinstance(metadata, dict):
            raise ValueError(f"Некорректные метаданные: {path.name}")
        content = raw[front_matter.end():]
    if not content.strip():
        return None
    source_path = path.relative_to(root).as_posix()
    heading = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
    values = {key: str(metadata[key]) for key in METADATA_FIELDS if metadata.get(key) is not None}
    values.setdefault("title", heading.group(1).strip() if heading else path.stem)
    if values.get("source_url"):
        url = urlsplit(values["source_url"])
        if url.scheme not in ("https", "http") or not url.netloc:
            raise ValueError(f"source_url должен быть HTTP(S) URL: {source_path}")
    values["source_path"] = source_path
    values["content_hash"] = hashlib.sha256(
        (PIPELINE_VERSION + "\n" + raw).encode("utf-8")
    ).hexdigest()
    doc_id = hashlib.sha256(("mkdocs:" + source_path).encode("utf-8")).hexdigest()
    return Document(
        id_=doc_id, text=content, metadata=values,
        excluded_embed_metadata_keys=["content_hash", "verified_at", "source_path"],
        excluded_llm_metadata_keys=["content_hash"],
    )


def load_documents(root: Path):
    """Загружает непустые Markdown-статьи из существующего каталога."""
    if not root.is_dir():
        raise FileNotFoundError(f"Каталог документации не найден: {root}")
    documents = []
    for path in sorted(root.rglob("*.md")):
        document = read_document(path, root)
        if document is not None:
            documents.append(document)
    return documents


def sync_documents(connection, documents):
    """Атомарно заменяет изменённые статьи и удаляет исчезнувшие."""
    with connection, connection.cursor() as cursor:
        cursor.execute("SELECT doc_id, content_hash FROM knowledge_documents")
        previous = dict(cursor.fetchall())
        current = {document.doc_id: document for document in documents}
        changed = [doc for doc in documents if previous.get(doc.doc_id) != doc.metadata["content_hash"]]
        removed = previous.keys() - current.keys()
        splitter = SentenceSplitter(chunk_size=512, chunk_overlap=64)
        nodes = splitter.get_nodes_from_documents(changed) if changed else []
        # Сначала получаем все векторы; при ошибке прежний индекс сохраняется.
        embeddings = Settings.embed_model.get_text_embedding_batch([
            node.get_content(metadata_mode=MetadataMode.EMBED) for node in nodes
        ]) if nodes else []
        if len(embeddings) != len(nodes) or any(len(vector) != 768 for vector in embeddings):
            raise ValueError("Модель должна возвращать векторы размерности 768")
        for doc_id in removed | {doc.doc_id for doc in changed}:
            cursor.execute(
                "DELETE FROM data_devops_knowledge_base WHERE metadata_->>'doc_id' = %s", (doc_id,)
            )
        if nodes:
            execute_values(
                cursor,
                "INSERT INTO data_devops_knowledge_base (node_id, text, metadata_, embedding) VALUES %s",
                [
                    (node.node_id, node.text, Json(node_to_metadata_dict(node, remove_text=True)), json.dumps(vector))
                    for node, vector in zip(nodes, embeddings)
                ],
                template="(%s, %s, %s, %s::vector)",
            )
        for doc in changed:
            cursor.execute(
                """INSERT INTO knowledge_documents (doc_id, source_path, content_hash)
                VALUES (%s, %s, %s) ON CONFLICT (doc_id) DO UPDATE SET
                source_path = EXCLUDED.source_path, content_hash = EXCLUDED.content_hash,
                updated_at = CURRENT_TIMESTAMP""",
                (doc.doc_id, doc.metadata["source_path"], doc.metadata["content_hash"]),
            )
        for doc_id in removed:
            cursor.execute("DELETE FROM knowledge_documents WHERE doc_id = %s", (doc_id,))
    return {"updated": len(changed), "deleted": len(removed), "unchanged": len(documents) - len(changed)}


def run_ingestion():
    """Синхронизирует Markdown с индексом, блокируя параллельную загрузку."""
    configure_models()
    root = Path(os.getenv("DOCS_SOURCE", str(Path(__file__).resolve().parents[1] / "docs" / "docs")))
    if not root.is_dir():
        raise FileNotFoundError(f"Каталог документации не найден: {root}")
    initialize_database()
    connection = connect_database()
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_try_advisory_lock(%s)", (INGEST_LOCK,))
            if not cursor.fetchone()[0]:
                raise RuntimeError("Индексация уже выполняется другим процессом")
        connection.commit()
        return sync_documents(connection, load_documents(root))
    finally:
        # Сессионная advisory-блокировка снимается и при ошибке/откате.
        connection.close()


if __name__ == "__main__":
    print(run_ingestion())
