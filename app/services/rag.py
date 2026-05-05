from __future__ import annotations

from uuid import NAMESPACE_URL, uuid5

from app.schemas import DocumentSummary, RetrievedChunk
from app.services.chunker import TextChunker
from app.services.embedder import Embedder
from app.services.vector_store import StoredChunk, StoredDocument, VectorStore


class RAGService:
    def __init__(
        self,
        chunker: TextChunker,
        embedder: Embedder,
        vector_store: VectorStore,
    ) -> None:
        self.chunker = chunker
        self.embedder = embedder
        self.vector_store = vector_store

    def initialize(self) -> None:
        self.vector_store.ensure_schema()

    def ingest_document(
        self,
        *,
        title: str,
        text: str,
        source: str,
        tags: list[str],
    ) -> tuple[str, int]:
        # A stable id keeps sample seeding and repeated uploads idempotent.
        document_id = str(uuid5(NAMESPACE_URL, f"{source}:{title}"))
        chunks = self.chunker.split(text)
        stored_chunks: list[StoredChunk] = []
        for index, chunk_text in enumerate(chunks):
            stored_chunks.append(
                StoredChunk(
                    chunk_id=f"{document_id}:{index}",
                    document_id=document_id,
                    title=title,
                    source=source,
                    text=chunk_text,
                    tags=tags,
                    embedding=self.embedder.embed(chunk_text),
                )
            )

        self.vector_store.upsert_document(
            StoredDocument(
                document_id=document_id,
                title=title,
                source=source,
                tags=tags,
                chunk_count=len(stored_chunks),
            ),
            stored_chunks,
        )
        return document_id, len(stored_chunks)

    def search(self, query: str, top_k: int) -> list[RetrievedChunk]:
        query_embedding = self.embedder.embed(query)
        results = self.vector_store.search(query_embedding=query_embedding, top_k=top_k)
        return [
            RetrievedChunk(
                chunk_id=chunk.chunk_id,
                document_id=chunk.document_id,
                title=chunk.title,
                source=chunk.source,
                text=chunk.text,
                tags=chunk.tags,
                score=round(score, 4),
            )
            for chunk, score in results
        ]

    def list_documents(self) -> list[DocumentSummary]:
        return [
            DocumentSummary(
                document_id=item.document_id,
                title=item.title,
                source=item.source,
                tags=item.tags,
                chunk_count=item.chunk_count,
            )
            for item in self.vector_store.list_documents()
        ]
