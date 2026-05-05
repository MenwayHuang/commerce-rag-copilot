from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app: str
    vector_backend: str
    embedding_provider: str
    llm_provider: str


class DocumentIngestRequest(BaseModel):
    title: str = Field(..., min_length=1)
    text: str = Field(..., min_length=1)
    source: str = Field(default="manual")
    tags: list[str] = Field(default_factory=list)


class DocumentIngestResponse(BaseModel):
    document_id: str
    title: str
    source: str
    chunk_count: int
    backend: str


class DocumentSummary(BaseModel):
    document_id: str
    title: str
    source: str
    tags: list[str]
    chunk_count: int


class ListDocumentsResponse(BaseModel):
    documents: list[DocumentSummary]


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=4, ge=1, le=10)


class RetrievedChunk(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    source: str
    text: str
    tags: list[str]
    score: float


class SearchResponse(BaseModel):
    query: str
    chunks: list[RetrievedChunk]
    backend: str


class ToolCall(BaseModel):
    name: str
    arguments: dict[str, str]
    result_summary: str


class Citation(BaseModel):
    chunk_id: str
    title: str
    source: str
    snippet: str
    score: float


class AgentRequest(BaseModel):
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=4, ge=1, le=10)


class AgentResponse(BaseModel):
    answer: str
    tool_calls: list[ToolCall]
    citations: list[Citation]
    retrieved_chunks: int
    answer_mode: str
