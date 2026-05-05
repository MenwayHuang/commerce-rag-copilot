from __future__ import annotations

import json
import time
from dataclasses import dataclass
from math import sqrt
from typing import Protocol

try:
    import psycopg
except ImportError:  # pragma: no cover - import guarded for optional runtime.
    psycopg = None


@dataclass
class StoredDocument:
    document_id: str
    title: str
    source: str
    tags: list[str]
    chunk_count: int


@dataclass
class StoredChunk:
    chunk_id: str
    document_id: str
    title: str
    source: str
    text: str
    tags: list[str]
    embedding: list[float]


class VectorStore(Protocol):
    def ensure_schema(self) -> None: ...

    def upsert_document(self, document: StoredDocument, chunks: list[StoredChunk]) -> None: ...

    def search(self, query_embedding: list[float], top_k: int = 4) -> list[tuple[StoredChunk, float]]: ...

    def list_documents(self) -> list[StoredDocument]: ...

    @property
    def backend_name(self) -> str: ...


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._documents: dict[str, StoredDocument] = {}
        self._chunks: list[StoredChunk] = []

    @property
    def backend_name(self) -> str:
        return "memory"

    def ensure_schema(self) -> None:
        return None

    def upsert_document(self, document: StoredDocument, chunks: list[StoredChunk]) -> None:
        self._documents[document.document_id] = document
        self._chunks = [item for item in self._chunks if item.document_id != document.document_id]
        self._chunks.extend(chunks)

    def search(self, query_embedding: list[float], top_k: int = 4) -> list[tuple[StoredChunk, float]]:
        scored: list[tuple[StoredChunk, float]] = []
        for chunk in self._chunks:
            score = self._cosine_similarity(query_embedding, chunk.embedding)
            scored.append((chunk, score))
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]

    @staticmethod
    def _cosine_similarity(left: list[float], right: list[float]) -> float:
        dot = sum(a * b for a, b in zip(left, right))
        left_norm = sqrt(sum(a * a for a in left)) or 1.0
        right_norm = sqrt(sum(b * b for b in right)) or 1.0
        return dot / (left_norm * right_norm)

    def list_documents(self) -> list[StoredDocument]:
        return sorted(self._documents.values(), key=lambda item: item.title)


class PgVectorStore:
    def __init__(
        self,
        *,
        dsn: str,
        embedding_dim: int,
        connect_retries: int = 10,
        connect_retry_interval_seconds: float = 2.0,
    ) -> None:
        if psycopg is None:
            raise RuntimeError("psycopg is required for the pgvector backend.")
        self.dsn = dsn
        self.embedding_dim = embedding_dim
        self.connect_retries = connect_retries
        self.connect_retry_interval_seconds = connect_retry_interval_seconds

    @property
    def backend_name(self) -> str:
        return "pgvector"

    def ensure_schema(self) -> None:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS documents (
                        document_id TEXT PRIMARY KEY,
                        title TEXT NOT NULL,
                        source TEXT NOT NULL,
                        tags JSONB NOT NULL DEFAULT '[]'::jsonb,
                        chunk_count INTEGER NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
                    """
                )
                cur.execute(
                    f"""
                    CREATE TABLE IF NOT EXISTS chunks (
                        chunk_id TEXT PRIMARY KEY,
                        document_id TEXT NOT NULL REFERENCES documents(document_id) ON DELETE CASCADE,
                        title TEXT NOT NULL,
                        source TEXT NOT NULL,
                        text TEXT NOT NULL,
                        tags JSONB NOT NULL DEFAULT '[]'::jsonb,
                        embedding VECTOR({self.embedding_dim}) NOT NULL,
                        updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
                    """
                )
                cur.execute(
                    "CREATE INDEX IF NOT EXISTS idx_chunks_document_id ON chunks(document_id)"
                )

    def upsert_document(self, document: StoredDocument, chunks: list[StoredChunk]) -> None:
        self._ensure_embedding_dim(chunks)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO documents (document_id, title, source, tags, chunk_count, updated_at)
                    VALUES (%s, %s, %s, %s::jsonb, %s, NOW())
                    ON CONFLICT (document_id)
                    DO UPDATE SET
                        title = EXCLUDED.title,
                        source = EXCLUDED.source,
                        tags = EXCLUDED.tags,
                        chunk_count = EXCLUDED.chunk_count,
                        updated_at = NOW()
                    """,
                    (
                        document.document_id,
                        document.title,
                        document.source,
                        json.dumps(document.tags),
                        document.chunk_count,
                    ),
                )
                cur.execute("DELETE FROM chunks WHERE document_id = %s", (document.document_id,))
                for chunk in chunks:
                    cur.execute(
                        """
                        INSERT INTO chunks (chunk_id, document_id, title, source, text, tags, embedding, updated_at)
                        VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s::vector, NOW())
                        """,
                        (
                            chunk.chunk_id,
                            chunk.document_id,
                            chunk.title,
                            chunk.source,
                            chunk.text,
                            json.dumps(chunk.tags),
                            self._format_vector(chunk.embedding),
                        ),
                    )

    def search(self, query_embedding: list[float], top_k: int = 4) -> list[tuple[StoredChunk, float]]:
        if len(query_embedding) != self.embedding_dim:
            raise ValueError(
                f"Query embedding dim={len(query_embedding)} does not match pgvector dim={self.embedding_dim}."
            )
        formatted_vector = self._format_vector(query_embedding)
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        chunk_id,
                        document_id,
                        title,
                        source,
                        text,
                        tags,
                        1 - (embedding <=> %s::vector) AS score
                    FROM chunks
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s
                    """,
                    (formatted_vector, formatted_vector, top_k),
                )
                rows = cur.fetchall()

        return [
            (
                StoredChunk(
                    chunk_id=row[0],
                    document_id=row[1],
                    title=row[2],
                    source=row[3],
                    text=row[4],
                    tags=self._normalize_tags(row[5]),
                    embedding=[],
                ),
                float(row[6]),
            )
            for row in rows
        ]

    def list_documents(self) -> list[StoredDocument]:
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT document_id, title, source, tags, chunk_count
                    FROM documents
                    ORDER BY updated_at DESC, title ASC
                    """
                )
                rows = cur.fetchall()

        return [
            StoredDocument(
                document_id=row[0],
                title=row[1],
                source=row[2],
                tags=self._normalize_tags(row[3]),
                chunk_count=row[4],
            )
            for row in rows
        ]

    @staticmethod
    def _format_vector(values: list[float]) -> str:
        return "[" + ",".join(f"{value:.8f}" for value in values) + "]"

    @staticmethod
    def _normalize_tags(value: object) -> list[str]:
        if isinstance(value, list):
            return [str(item) for item in value]
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError:
                return [value]
            if isinstance(parsed, list):
                return [str(item) for item in parsed]
        return []

    def _ensure_embedding_dim(self, chunks: list[StoredChunk]) -> None:
        for chunk in chunks:
            if len(chunk.embedding) != self.embedding_dim:
                raise ValueError(
                    f"Chunk embedding dim={len(chunk.embedding)} does not match pgvector dim={self.embedding_dim}."
                )

    def _connect(self):
        last_error = None
        for attempt in range(1, self.connect_retries + 1):
            try:
                return psycopg.connect(self.dsn)
            except psycopg.OperationalError as exc:
                last_error = exc
                if attempt == self.connect_retries:
                    break
                time.sleep(self.connect_retry_interval_seconds)

        raise RuntimeError(
            f"Failed to connect to pgvector after {self.connect_retries} attempts."
        ) from last_error
