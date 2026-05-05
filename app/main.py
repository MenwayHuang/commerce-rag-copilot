from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile

from app.config import settings
from app.data.sample_documents import SAMPLE_DOCUMENTS
from app.schemas import DocumentSummary, ListDocumentsResponse
from app.schemas import (
    AgentRequest,
    AgentResponse,
    DocumentIngestRequest,
    DocumentIngestResponse,
    HealthResponse,
    SearchRequest,
    SearchResponse,
)
from app.services.agent import AgentService, KnowledgeLookupTool, ProductSearchTool
from app.services.answer_generator import (
    DeterministicAnswerGenerator,
    OpenAICompatibleAnswerGenerator,
)
from app.services.chunker import TextChunker
from app.services.document_parser import PlainTextDocumentParser
from app.services.embedder import OpenAICompatibleEmbedder, SimpleHashEmbedder
from app.services.rag import RAGService
from app.services.vector_store import InMemoryVectorStore, PgVectorStore


class ServiceContainer:
    def __init__(self) -> None:
        chunker = TextChunker()
        fallback_embedder = SimpleHashEmbedder(dim=settings.embedding_dim)
        embedder = self._build_embedder(fallback_embedder)
        vector_store = self._build_vector_store()
        rag_service = RAGService(
            chunker=chunker,
            embedder=embedder,
            vector_store=vector_store,
        )

        rag_service.initialize()
        self.rag_service = rag_service
        self.document_parser = PlainTextDocumentParser()
        self.agent_service = AgentService(
            rag_service=rag_service,
            product_search_tool=ProductSearchTool(),
            knowledge_lookup_tool=KnowledgeLookupTool(rag_service=rag_service),
            answer_generator=self._build_answer_generator(),
        )
        self.vector_backend = vector_store.backend_name

    def _build_embedder(self, fallback_embedder: SimpleHashEmbedder):
        if settings.embedding_provider == "openai_compatible" and settings.openai_api_key:
            self.embedding_provider_name = "openai_compatible"
            return OpenAICompatibleEmbedder(
                base_url=settings.openai_base_url,
                api_key=settings.openai_api_key,
                model=settings.openai_embedding_model,
                timeout_seconds=settings.request_timeout_seconds,
                fallback=fallback_embedder,
            )
        self.embedding_provider_name = "hash"
        return fallback_embedder

    def _build_vector_store(self):
        if settings.vector_backend == "pgvector":
            return PgVectorStore(
                dsn=settings.postgres_dsn,
                embedding_dim=settings.embedding_dim,
                connect_retries=settings.postgres_connect_retries,
                connect_retry_interval_seconds=settings.postgres_connect_retry_interval_seconds,
            )
        return InMemoryVectorStore()

    def _build_answer_generator(self):
        fallback = DeterministicAnswerGenerator()
        if settings.llm_provider == "openai_compatible" and settings.openai_api_key:
            self.llm_provider_name = "openai_compatible"
            return OpenAICompatibleAnswerGenerator(
                base_url=settings.openai_base_url,
                api_key=settings.openai_api_key,
                model=settings.openai_chat_model,
                timeout_seconds=settings.request_timeout_seconds,
                fallback=fallback,
            )
        self.llm_provider_name = fallback.mode
        return fallback

    def seed_documents(self) -> None:
        if not settings.seed_sample_data:
            return
        for item in SAMPLE_DOCUMENTS:
            self.rag_service.ingest_document(
                title=item["title"],
                text=item["text"],
                source=item["source"],
                tags=item["tags"],
            )


@asynccontextmanager
async def lifespan(app: FastAPI):
    container = ServiceContainer()
    container.seed_documents()
    app.state.container = container
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        vector_backend=app.state.container.vector_backend,
        embedding_provider=app.state.container.embedding_provider_name,
        llm_provider=app.state.container.llm_provider_name,
    )


@app.get("/api/documents", response_model=ListDocumentsResponse)
def list_documents() -> ListDocumentsResponse:
    documents: list[DocumentSummary] = app.state.container.rag_service.list_documents()
    return ListDocumentsResponse(documents=documents)


@app.post("/api/documents/ingest", response_model=DocumentIngestResponse)
def ingest_document(payload: DocumentIngestRequest) -> DocumentIngestResponse:
    document_id, chunk_count = app.state.container.rag_service.ingest_document(
        title=payload.title,
        text=payload.text,
        source=payload.source,
        tags=payload.tags,
    )
    return DocumentIngestResponse(
        document_id=document_id,
        title=payload.title,
        source=payload.source,
        chunk_count=chunk_count,
        backend=app.state.container.vector_backend,
    )


@app.post("/api/documents/upload", response_model=DocumentIngestResponse)
async def upload_document(
    file: UploadFile = File(...),
    source: str = Form(default="upload"),
    tags: str = Form(default=""),
) -> DocumentIngestResponse:
    filename = file.filename or "uploaded-document.txt"
    text = await file.read()
    try:
        parsed = app.state.container.document_parser.parse(filename=filename, content=text)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    title = Path(filename).stem or filename
    normalized_tags = [item.strip() for item in tags.split(",") if item.strip()]
    document_id, chunk_count = app.state.container.rag_service.ingest_document(
        title=title,
        text=parsed,
        source=f"{source}/{filename}",
        tags=normalized_tags,
    )
    return DocumentIngestResponse(
        document_id=document_id,
        title=title,
        source=f"{source}/{filename}",
        chunk_count=chunk_count,
        backend=app.state.container.vector_backend,
    )


@app.post("/api/search", response_model=SearchResponse)
def search(payload: SearchRequest) -> SearchResponse:
    chunks = app.state.container.rag_service.search(query=payload.query, top_k=payload.top_k)
    return SearchResponse(
        query=payload.query,
        chunks=chunks,
        backend=app.state.container.vector_backend,
    )


@app.post("/api/agent/ask", response_model=AgentResponse)
def ask_agent(payload: AgentRequest) -> AgentResponse:
    return app.state.container.agent_service.answer(query=payload.query, top_k=payload.top_k)
