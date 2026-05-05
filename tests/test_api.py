from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture()
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "vector_backend" in payload


def test_list_seeded_documents(client: TestClient) -> None:
    response = client.get("/api/documents")
    assert response.status_code == 200
    payload = response.json()
    assert payload["documents"]


def test_ingest_and_search_document(client: TestClient) -> None:
    ingest_response = client.post(
        "/api/documents/ingest",
        json={
            "title": "VIP Return Policy",
            "text": "VIP customers can request priority return review within 24 hours.",
            "source": "test/manual",
            "tags": ["policy", "vip"],
        },
    )
    assert ingest_response.status_code == 200

    search_response = client.post(
        "/api/search",
        json={"query": "priority return review", "top_k": 3},
    )
    assert search_response.status_code == 200
    payload = search_response.json()
    assert payload["chunks"]


def test_upload_document(client: TestClient) -> None:
    response = client.post(
        "/api/documents/upload",
        files={"file": ("faq.md", b"Shipping FAQ\n\nOrders usually leave the warehouse in 24 hours.")},
        data={"source": "upload", "tags": "faq,shipping"},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["title"] == "faq"


def test_agent_answer(client: TestClient) -> None:
    response = client.post(
        "/api/agent/ask",
        json={"query": "recommend a quiet keyboard under 700 for office use", "top_k": 3},
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["answer"]
    assert payload["retrieved_chunks"] >= 0
