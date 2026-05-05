# Concepts and 30-Day Roadmap

## Project Positioning

Build one project that proves:

- you can build an AI application service in Python
- you understand RAG end to end
- you can design a simple agent workflow
- you can explain how to productionize it later

## What To Learn

### 1. FastAPI

Learn:

- routing
- request and response models
- file or text ingestion
- app startup
- dependency injection

Why:

This is the fastest path to a credible Python AI backend service.

### 2. RAG

Learn:

- chunking
- embeddings
- vector retrieval
- metadata filters
- rerank
- answer with citations

Why:

RAG is one of the most common requirements in AI application JDs.

### 3. Agent workflow

Learn:

- tool calling
- routing by intent
- memory basics
- multi-step task orchestration

Why:

Many AI application roles now expect RAG plus Agent, not RAG alone.

### 4. Storage stack

Learn:

- PostgreSQL
- pgvector
- Redis

Why:

This stack is practical, common in hiring, and easy to connect to your backend
experience.

### 5. Evaluation and observability

Learn:

- evaluation set
- latency measurement
- basic logging
- trace_id
- failure analysis

Why:

This is the difference between a demo and an engineerable system.

## 30-Day Schedule

### Week 1

Goal:

Build a minimal backend and understand the RAG pipeline.

Tasks:

- run the FastAPI project
- read the code paths for `ingest`, `search`, and `agent`
- learn what chunking and embedding do
- replace sample questions with your own

### Week 2

Goal:

Make the project look like a real RAG system.

Tasks:

- add PostgreSQL + pgvector
- persist chunks and embeddings
- add metadata filtering by document type
- improve chunk splitting

### Week 3

Goal:

Make the agent workflow richer.

Tasks:

- add a real product search tool
- add policy lookup tool
- add query rewrite
- add rerank

### Week 4

Goal:

Make it resume-ready and interview-ready.

Tasks:

- add Docker-based local deployment
- write README architecture notes
- prepare 20 to 30 evaluation questions
- summarize technical highlights and tradeoffs

## Interview Story

When explaining the project, tell the story in this order:

1. business problem
2. system architecture
3. retrieval pipeline
4. agent workflow
5. engineering constraints
6. future production upgrades

## Resume Angle

Name suggestion:

`E-commerce knowledge base and shopping guide Agent`

What it proves:

- Python AI backend development
- RAG implementation
- retrieval quality thinking
- tool calling workflow design
- business-oriented AI productization

