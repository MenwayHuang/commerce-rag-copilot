from __future__ import annotations

import re
from typing import Any

from app.data.sample_documents import SAMPLE_PRODUCTS
from app.schemas import AgentResponse, Citation, RetrievedChunk, ToolCall
from app.services.answer_generator import AnswerContext, AnswerGenerator
from app.services.rag import RAGService


class ProductSearchTool:
    def search(self, query: str) -> list[dict[str, Any]]:
        query_lower = query.lower()
        budget = self._extract_budget(query_lower)
        ranked: list[tuple[int, dict[str, Any]]] = []
        for product in SAMPLE_PRODUCTS:
            haystack = " ".join(
                [
                    product["sku"],
                    product["name"],
                    product["category"],
                    product["summary"],
                    " ".join(product.get("scene_tags", [])),
                ]
            ).lower()
            score = sum(1 for token in query_lower.split() if token in haystack)
            if budget is not None and product["price"] <= budget:
                score += 2
            elif budget is not None and product["price"] > budget:
                score -= 2

            if product["category"] in query_lower:
                score += 3

            if score > 0:
                ranked.append((score, product))

        ranked.sort(key=lambda item: (-item[0], item[1]["price"]))
        return [item[1] for item in ranked[:3]]

    @staticmethod
    def _extract_budget(query: str) -> int | None:
        matches = re.findall(r"(\d{2,5})", query)
        if not matches:
            return None
        return int(matches[0])


class KnowledgeLookupTool:
    def __init__(self, rag_service: RAGService) -> None:
        self.rag_service = rag_service

    def search(self, query: str, top_k: int) -> list[RetrievedChunk]:
        return self.rag_service.search(query=query, top_k=top_k)


class AgentService:
    def __init__(
        self,
        rag_service: RAGService,
        product_search_tool: ProductSearchTool,
        knowledge_lookup_tool: KnowledgeLookupTool,
        answer_generator: AnswerGenerator,
    ) -> None:
        self.rag_service = rag_service
        self.product_search_tool = product_search_tool
        self.knowledge_lookup_tool = knowledge_lookup_tool
        self.answer_generator = answer_generator

    def answer(self, query: str, top_k: int) -> AgentResponse:
        tool_calls: list[ToolCall] = []
        # Retrieval runs first so both policy answers and product advice stay grounded.
        retrieved = self.knowledge_lookup_tool.search(query=query, top_k=top_k)
        product_matches = self._maybe_search_products(query)
        if product_matches:
            summary = ", ".join(
                f"{item['name']} ({item['sku']}, {item['price']} CNY)" for item in product_matches
            )
            tool_calls.append(
                ToolCall(
                    name="search_products",
                    arguments={"query": query},
                    result_summary=summary,
                )
            )

        if self._looks_like_policy_query(query) and retrieved:
            tool_calls.append(
                ToolCall(
                    name="lookup_knowledge_base",
                    arguments={"query": query, "top_k": str(top_k)},
                    result_summary=", ".join(chunk.title for chunk in retrieved),
                )
            )

        answer = self.answer_generator.generate(
            AnswerContext(
                query=query,
                retrieved=retrieved,
                tool_calls=tool_calls,
                product_matches=product_matches,
            )
        )
        citations = [
            Citation(
                chunk_id=chunk.chunk_id,
                title=chunk.title,
                source=chunk.source,
                snippet=chunk.text[:140],
                score=chunk.score,
            )
            for chunk in retrieved
        ]
        return AgentResponse(
            answer=answer,
            tool_calls=tool_calls,
            citations=citations,
            retrieved_chunks=len(retrieved),
            answer_mode=self.answer_generator.mode,
        )

    def _maybe_search_products(self, query: str) -> list[dict[str, Any]]:
        hints = [
            "recommend",
            "price",
            "budget",
            "under",
            "buy",
            "keyboard",
            "headphone",
            "mouse",
            "laptop",
        ]
        query_lower = query.lower()
        if any(hint in query_lower for hint in hints):
            return self.product_search_tool.search(query)
        return []

    @staticmethod
    def _looks_like_policy_query(query: str) -> bool:
        query_lower = query.lower()
        hints = [
            "policy",
            "return",
            "refund",
            "shipment",
            "inventory",
            "coupon",
            "客服",
            "退货",
            "发货",
            "库存",
        ]
        return any(hint in query_lower for hint in hints)
