import re
from typing import Any

from app.knowledge_base.retriever import KnowledgeBaseRetriever
from app.knowledge_base.context_builder import ContextBuilder


class KnowledgeSearchTool:
    """
    Provides read-only access to the local Assignment Assistant
    knowledge base.
    """

    def __init__(self):
        self.retriever = KnowledgeBaseRetriever()
        self.context_builder = ContextBuilder()

    def search(
        self,
        query: str,
        unit: str | None = None,
        limit: int = 8
    ) -> dict[str, Any]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("A valid search query is required.")

        if limit < 1 or limit > 20:
            raise ValueError("Search limit must be between 1 and 20.")

        # Automatically detect unit if not explicitly provided.
        if unit is None:
            match = re.search(
                r"\bunit[\s_-]*(\d{1,2})\b",
                query,
                re.IGNORECASE
            )

            if match:
                unit = f"Unit-{match.group(1)}"

        # Search existing SQLite knowledge base.
        results = self.retriever.search(
            query=query,
            limit=limit,
            unit=unit
        )

        selected_results = self.context_builder.get_selected_results(
            results
        )

        context = self.context_builder.build_context(
            selected_results
        )

        sources = [
            {
                "document": item.get("original_file_name"),
                "source_type": item.get("source_type"),
                "unit": item.get("unit"),
                "location": item.get("location"),
                "section_id": item.get("section_id")
            }
            for item in selected_results
        ]

        return {
            "query": query,
            "unit": unit,
            "total_results": len(selected_results),
            "context": context,
            "sources": sources,
            "evidence": selected_results
        }