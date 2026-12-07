import json
import logging
from contextlib import asynccontextmanager
from threading import Lock
from uuid import uuid4

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from config import configure_models
from ingest import run_ingestion
from rag_engine import get_chat_session
from storage import get_vector_store, initialize_database

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
ingestion_lock = Lock()
ingestion_status = {"status": "idle"}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализирует модели и схему, закрывает хранилище при остановке."""
    configure_models()
    await run_in_threadpool(initialize_database)
    yield
    await get_vector_store().close()


app = FastAPI(
    title="DevOps RAG Assistant API",
    description="Поиск по документации с потоковыми ответами и отдельными сессиями",
    version="2.0.0", lifespan=lifespan,
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str = Field(default_factory=lambda: str(uuid4()), min_length=1)


def collect_sources(nodes):
    """Собирает уникальные источники с URL, разделами и версиями."""
    sources = []
    seen = set()
    for node in nodes:
        metadata = node.metadata
        source = {
            "title": metadata.get("title", "Документация"),
            "url": metadata.get("source_url", ""),
            "section": metadata.get("section", ""),
            "product_version": metadata.get("product_version", ""),
            "source_path": metadata.get("source_path", ""),
        }
        key = tuple(source.values())
        if key not in seen:
            sources.append(source)
            seen.add(key)
    return sources


@app.post("/chat/stream")
async def chat_stream_endpoint(request: ChatRequest):
    """Возвращает источники и токены ответа в формате SSE."""
    engine, lock = get_chat_session(request.session_id)

    async def event_generator():
        """Передаёт поток ответа, исключая одновременную запись в память сессии."""
        async with lock:
            try:
                response = await engine.astream_chat(request.message)
                yield f"data: {json.dumps({'type': 'sources', 'content': collect_sources(response.source_nodes)})}\n\n"
                has_text = False
                async for token in response.async_response_gen():
                    has_text = has_text or bool(token.strip())
                    yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"
                if not has_text:
                    raise RuntimeError("Модель завершила поток без текста ответа")
            except Exception:
                logger.exception("Ошибка потоковой генерации")
                yield f"data: {json.dumps({'type': 'error', 'content': 'Не удалось получить ответ. Проверьте PostgreSQL и Ollama.'})}\n\n"

    return StreamingResponse(
        event_generator(), media_type="text/event-stream",
        headers={"X-Session-ID": request.session_id, "Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def ingest_in_background():
    """Обновляет индекс и сохраняет результат фоновой загрузки."""
    global ingestion_status
    ingestion_status = {"status": "running"}
    try:
        result = run_ingestion()
        ingestion_status = {"status": "completed", **result}
    except Exception:
        logger.exception("Ошибка индексации")
        ingestion_status = {"status": "failed", "message": "Ошибка индексации; подробности в журнале API."}
    finally:
        ingestion_lock.release()


@app.post("/ingest", status_code=202)
async def trigger_ingestion(background_tasks: BackgroundTasks):
    """Запускает одну фоновую индексацию, отклоняя повторный запуск."""
    global ingestion_status
    if not ingestion_lock.acquire(blocking=False):
        raise HTTPException(status_code=409, detail="Индексация уже выполняется")
    ingestion_status = {"status": "pending"}
    background_tasks.add_task(ingest_in_background)
    return {"message": "Индексация запущена", "status_url": "/ingest/status"}


@app.get("/ingest/status")
async def get_ingestion_status():
    """Показывает состояние и счётчики последней индексации процесса."""
    return dict(ingestion_status)


@app.get("/health")
async def health_check():
    """Подтверждает работу API; внешние зависимости не проверяет."""
    return {"status": "healthy"}
