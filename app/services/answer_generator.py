from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

import httpx

from app.schemas import RetrievedChunk, ToolCall


@dataclass
class AnswerContext:
    query: str
    retrieved: list[RetrievedChunk]
    tool_calls: list[ToolCall]
    product_matches: list[dict[str, Any]]


class AnswerGenerator(Protocol):
    def generate(self, context: AnswerContext) -> str: ...

    @property
    def mode(self) -> str: ...


class DeterministicAnswerGenerator:
    @property
    def mode(self) -> str:
        return "deterministic"

    def generate(self, context: AnswerContext) -> str:
        lines = ["Short answer:"]

        if context.product_matches:
            best_match = context.product_matches[0]
            lines.append(
                f"The strongest product candidate is {best_match['name']} at "
                f"{best_match['price']} CNY because it matches the request and "
                f"fits the current ranking rules."
            )
        elif context.retrieved:
            lines.append(
                "The answer is grounded in the highest-scoring knowledge chunks "
                "listed below."
            )
        else:
            lines.append("No strong supporting evidence was found yet.")

        if context.product_matches:
            lines.extend(["", "Recommended products:"])
            for item in context.product_matches:
                lines.append(
                    f"- {item['name']} ({item['sku']}): {item['price']} CNY. {item['summary']}"
                )

        if context.retrieved:
            lines.extend(["", "Supporting knowledge:"])
            for chunk in context.retrieved:
                lines.append(f"- {chunk.title}: {chunk.text}")

        if context.tool_calls:
            lines.extend(["", "Tool calls used:"])
            for call in context.tool_calls:
                lines.append(f"- {call.name}: {call.result_summary}")

        lines.extend(
            [
                "",
                "Interview note: switch this generator to a real LLM in provider mode, "
                "then compare answer quality, latency, and cost.",
            ]
        )
        return "\n".join(lines)


class OpenAICompatibleAnswerGenerator:
    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout_seconds: float,
        fallback: AnswerGenerator,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.fallback = fallback

    @property
    def mode(self) -> str:
        return "openai_compatible"

    def generate(self, context: AnswerContext) -> str:
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "You are an e-commerce knowledge assistant. Answer only from the "
                        "provided tools and retrieved knowledge. If evidence is weak, say so."
                    ),
                },
                {
                    "role": "user",
                    "content": self._build_prompt(context),
                },
            ],
        }

        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
                data = response.json()
        except Exception:
            return self.fallback.generate(context)

        content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
        return content or self.fallback.generate(context)

    def _build_prompt(self, context: AnswerContext) -> str:
        tool_summary = "\n".join(
            f"- {call.name}: {call.result_summary}" for call in context.tool_calls
        ) or "- no tool calls"
        product_summary = "\n".join(
            f"- {item['name']} ({item['sku']}): {item['price']} CNY. {item['summary']}"
            for item in context.product_matches
        ) or "- no product matches"
        chunk_summary = "\n".join(
            f"- [{chunk.chunk_id}] {chunk.title}: {chunk.text}" for chunk in context.retrieved
        ) or "- no retrieved chunks"

        return (
            f"Question:\n{context.query}\n\n"
            f"Tool results:\n{tool_summary}\n\n"
            f"Product matches:\n{product_summary}\n\n"
            f"Retrieved knowledge:\n{chunk_summary}\n\n"
            "Write a concise answer with evidence and short practical guidance."
        )
