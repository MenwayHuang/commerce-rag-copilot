from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from typing import Protocol

import httpx


class Embedder(Protocol):
    def embed(self, text: str) -> list[float]: ...


class SimpleHashEmbedder:
    """Local deterministic embedder for bootstrapping the project.

    Replace this with a real embedding model in phase 2.
    """

    def __init__(self, dim: int = 128) -> None:
        self.dim = dim

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dim
        for token in self._tokens(text):
            bucket = self._bucket(token)
            vector[bucket] += 1.0

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    def _tokens(self, text: str) -> list[str]:
        normalized = unicodedata.normalize("NFKC", text.lower())
        ascii_tokens = re.findall(r"[a-z0-9_]+", normalized)
        compact = "".join(ch for ch in normalized if not ch.isspace())
        bigrams = [compact[i : i + 2] for i in range(max(0, len(compact) - 1))]
        return ascii_tokens + bigrams

    def _bucket(self, token: str) -> int:
        digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
        return int(digest[:8], 16) % self.dim


class OpenAICompatibleEmbedder:
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout_seconds: float,
        fallback: SimpleHashEmbedder,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.fallback = fallback

    def embed(self, text: str) -> list[float]:
        payload = {"model": self.model, "input": text}
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    f"{self.base_url}/embeddings",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
                data = response.json()
        except Exception:
            return self.fallback.embed(text)

        embedding = data.get("data", [{}])[0].get("embedding")
        if not embedding:
            return self.fallback.embed(text)
        return [float(value) for value in embedding]
