# Windows Setup

This guide is for learning and practicing on a Windows machine.

## Recommended Setup

- Python 3.11 or 3.12
- Git
- PowerShell
- Docker Desktop

## Option 1: run locally in mock mode

Open PowerShell in the project directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Then open:

- `http://127.0.0.1:8000/docs`

This is the easiest mode for learning request flow, RAG basics, and API usage.

## Option 2: run with Docker

Install Docker Desktop first, then:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Open:

- `http://127.0.0.1:8000/docs`

## Good Practice Order

1. start with `memory + mock`
2. switch to `pgvector + mock`
3. finally try `pgvector + openai_compatible`

## Common Problems

### PowerShell blocks script execution

Run PowerShell as administrator and allow local scripts:

```powershell
Set-ExecutionPolicy RemoteSigned
```

### Docker Desktop is slow

Start in local mock mode first. Use Docker only after you understand the app flow.

### Real model calls do not work

Check:

- `OPENAI_API_KEY`
- `OPENAI_BASE_URL`
- `OPENAI_CHAT_MODEL`
- `OPENAI_EMBEDDING_MODEL`

## What You Should Practice

- upload your own commerce policy documents
- change prompt and compare outputs
- change chunk size and observe retrieval quality
- compare `memory` and `pgvector`
- add your own tool, such as `search_order_status`
