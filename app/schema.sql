CREATE EXTENSION IF NOT EXISTS vector;

-- Формат PGVectorStore 0.1.5: префикс data_, поля text и metadata_.
CREATE TABLE IF NOT EXISTS data_devops_knowledge_base (
    id BIGSERIAL PRIMARY KEY,
    text VARCHAR NOT NULL,
    metadata_ JSONB,
    node_id VARCHAR,
    embedding VECTOR(768),
    text_search_tsv TSVECTOR GENERATED ALWAYS AS
        (to_tsvector('simple', text)) STORED
);

-- Совместимость с таблицей, ранее созданной без гибридного поиска.
ALTER TABLE data_devops_knowledge_base
    ADD COLUMN IF NOT EXISTS text_search_tsv TSVECTOR GENERATED ALWAYS AS
        (to_tsvector('simple', text)) STORED;

CREATE INDEX IF NOT EXISTS devops_knowledge_base_text_idx
    ON data_devops_knowledge_base USING GIN (text_search_tsv);
CREATE INDEX IF NOT EXISTS devops_knowledge_base_embedding_idx
    ON data_devops_knowledge_base USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);
CREATE INDEX IF NOT EXISTS devops_knowledge_base_doc_idx
    ON data_devops_knowledge_base ((metadata_->>'doc_id'));

CREATE TABLE IF NOT EXISTS knowledge_documents (
    doc_id TEXT PRIMARY KEY,
    source_path TEXT UNIQUE NOT NULL,
    content_hash TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(100) DEFAULT 'anonymous_devops',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    session_id UUID REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
