# Commerce RAG Copilot

`Commerce RAG Copilot` is an interview-ready AI application demo for:

- AI application engineer
- RAG engineer
- Agent backend engineer
- intelligent agent platform backend engineer

The project is designed for a backend engineer who wants one GitHub repository
that can explain:

- Python AI backend development
- RAG end-to-end flow
- tool-based Agent workflow
- Docker deployment
- future production upgrades

## Why This Topic

A generic "enterprise chatbot" is too weak. A pure "shopping recommendation
demo" is too shallow.

This repo combines both:

- internal commerce knowledge base
- customer service and operations SOP retrieval
- shopping guide Agent with simple tool routing

That makes it much easier to connect with your existing experience in search,
backend services, reliability, and business systems.

## What The System Does

### Current capabilities

- ingest text knowledge manually through API
- upload `.txt` and `.md` files
- chunk documents into searchable units
- embed and retrieve relevant chunks
- search sample products
- route simple Agent queries through tools
- run in `memory` mode or `pgvector` mode
- run locally or with Docker

### Runtime modes

- `mock + memory`
  Best for learning and offline practice. No model API key is required.
- `mock + pgvector`
  Best for learning persistent vector storage and Docker workflows.
- `openai_compatible + pgvector`
  Best for a stronger interview story when you want real embeddings and real
  generated answers.

## Architecture

```mermaid
flowchart LR
    U["User"] --> API["FastAPI API"]
    API --> A["Agent Service"]
    API --> R["RAG Service"]
    A --> PT["Product Search Tool"]
    A --> KT["Knowledge Lookup Tool"]
    R --> CH["Chunker"]
    R --> EM["Embedder"]
    EM --> VS["Vector Store"]
    VS --> R
    A --> GEN["Answer Generator"]
    PT --> A
    KT --> A
    GEN --> API
```

## Repository Structure

```text
app/
  data/
    sample_documents.py
  services/
    agent.py
    answer_generator.py
    chunker.py
    document_parser.py
    embedder.py
    rag.py
    vector_store.py
  config.py
  main.py
  schemas.py
docs/
  concepts-and-roadmap.md
  role-map.md
  windows-setup.md
tests/
  test_api.py
Dockerfile
docker-compose.yml
pyproject.toml
```

## Key Concepts

### LLM application development

You are not training a foundation model. You are building a reliable product
around model capabilities.

### RAG

Retrieval-Augmented Generation:

1. ingest a document
2. chunk it
3. embed it
4. retrieve top-k context
5. optionally rerank
6. answer with citations

### Agent

An Agent is not magic. In this repo it means:

- decide whether the user is asking for product help, policy help, or both
- call the corresponding tools
- combine tool results and retrieved knowledge into a final answer

### Why Python first

Go is still valuable, but Python is the default choice for AI application work
because embeddings, evaluation, LLM orchestration, and document tooling are
heavily Python-first.

Your strongest long-term profile is:

`Python for AI logic + Go for production-grade backend engineering`

## Quick Start

### Option 1: local mock mode

This is the fastest way to learn the architecture.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
uvicorn app.main:app --reload
```

Open:

- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Option 2: Docker with pgvector

This is the best setup for GitHub demos and interview screenshots.

```bash
cp .env.example .env
docker compose up --build
```

Then open:

- [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

If you want persistent vector storage, set this in `.env`:

```env
VECTOR_BACKEND=pgvector
```

## Windows Setup

If you plan to learn on a Windows machine later, use:

- Python 3.11+
- PowerShell
- Docker Desktop

Detailed guide:

- [docs/windows-setup.md](docs/windows-setup.md)

## API Endpoints

### Health check

```bash
curl http://127.0.0.1:8000/health
```

### List documents

```bash
curl http://127.0.0.1:8000/api/documents
```

### Ingest a text document

```bash
curl -X POST http://127.0.0.1:8000/api/documents/ingest \
  -H 'Content-Type: application/json' \
  -d '{
    "title":"VIP Return Policy",
    "text":"VIP users can request a priority return review within 24 hours.",
    "source":"manual/policy",
    "tags":["policy","vip"]
  }'
```

### Upload a markdown file

```bash
curl -X POST http://127.0.0.1:8000/api/documents/upload \
  -F 'file=@./sample-policy.md' \
  -F 'source=upload' \
  -F 'tags=policy,customer-service'
```

### Search knowledge

```bash
curl -X POST http://127.0.0.1:8000/api/search \
  -H 'Content-Type: application/json' \
  -d '{"query":"return policy for headphones","top_k":3}'
```

### Ask the Agent

```bash
curl -X POST http://127.0.0.1:8000/api/agent/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":"recommend a quiet keyboard under 700 for office use","top_k":3}'
```

## Environment Variables

| Variable | Purpose |
| --- | --- |
| `VECTOR_BACKEND` | `memory` or `pgvector` |
| `POSTGRES_DSN` | database connection string for pgvector mode |
| `EMBEDDING_PROVIDER` | `hash` or `openai_compatible` |
| `LLM_PROVIDER` | `mock` or `openai_compatible` |
| `OPENAI_BASE_URL` | base URL for an OpenAI-compatible API |
| `OPENAI_API_KEY` | API key for real embeddings and answers |
| `OPENAI_CHAT_MODEL` | chat model name |
| `OPENAI_EMBEDDING_MODEL` | embedding model name |
| `SEED_SAMPLE_DATA` | whether to preload demo knowledge |

## Suggested Learning Path

### Week 1

- understand the request flow in [app/main.py](app/main.py)
- trace document ingestion in [app/services/rag.py](app/services/rag.py)
- trace product routing in [app/services/agent.py](app/services/agent.py)

### Week 2

- switch from `memory` to `pgvector`
- upload your own commerce SOP documents
- adjust chunk size and overlap

### Week 3

- turn on a real embedding provider
- turn on a real answer generator
- compare output quality against mock mode

### Week 4

- add rerank
- add Redis cache
- prepare 20 to 30 evaluation queries
- write your resume bullets and interview story

## What To Tell Interviewers

You can describe this project as:

`A commerce knowledge base and shopping guide Agent system built with FastAPI, supporting document ingestion, vector retrieval, tool-based agent routing, and optional pgvector persistence.`

## Roadmap

- add rerank service
- add Redis cache
- add structured logging and trace ids
- add role-based document filtering
- add evaluation dataset and score reporting
- add streaming answer output
