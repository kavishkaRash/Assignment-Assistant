class ContextBuilder:
    """Builds relevant, balanced and deduplicated AI context."""

    SOURCE_PRIORITY = {
        "assignment_brief": 1,
        "lecture_note": 2,
        "reference_book": 3
    }

    MIN_KEYWORD_COVERAGE = 0.10

    def __init__(
        self,
        max_context_chars=14000,
        max_section_chars=2500,
        max_sections_per_document=8
    ):
        self.max_context_chars = max_context_chars
        self.max_section_chars = max_section_chars
        self.max_sections_per_document = max_sections_per_document

    def _is_usable(self, result):
        content = (result.get("content") or "").strip()

        if not content:
            return False

        coverage = result.get("keyword_coverage", 0)

        # Keep legacy results that do not contain coverage metadata.
        if "keyword_coverage" not in result:
            return True

        return coverage >= self.MIN_KEYWORD_COVERAGE

    def _sort_results(self, results):
        return sorted(
            results,
            key=lambda item: (
                -item.get("keyword_coverage", 0),
                self.SOURCE_PRIORITY.get(
                    item.get("source_type"), 4
                ),
                item.get("relevance", 0)
            )
        )

    def build_context(self, results):
        """Build context using relevance before source priority."""

        if not results:
            return "No relevant documents were found in the knowledge base."

        sorted_results = self._sort_results(
            [
                result for result in results
                if self._is_usable(result)
            ]
        )

        context_parts = []
        seen_content = set()
        document_counts = {}
        total_chars = 0

        for result in sorted_results:
            content = (result.get("content") or "").strip()

            normalised_content = " ".join(
                content.lower().split()
            )

            if normalised_content in seen_content:
                continue

            document_name = result.get(
                "original_file_name",
                "Unknown document"
            )

            document_id = result.get(
                "document_id",
                document_name
            )

            count = document_counts.get(document_id, 0)

            if count >= self.max_sections_per_document:
                continue

            content = content[:self.max_section_chars]

            section = (
                f"[SOURCE: {document_name}]\n"
                f"[SOURCE TYPE: {result.get('source_type', 'unknown')}]\n"
                f"[UNIT: {result.get('unit') or 'Shared material'}]\n"
                f"[SECTION NUMBER: {result.get('section_number', 'Unknown')}]\n"
                f"[LOCATION: {result.get('location', 'Unknown location')}]\n"
                f"[KEYWORD COVERAGE: {result.get('keyword_coverage', 0):.2f}]\n"
                f"CONTENT:\n{content}"
            )

            separator = "\n\n---\n\n" if context_parts else ""
            required_chars = len(separator) + len(section)

            if total_chars + required_chars > self.max_context_chars:
                continue

            context_parts.append(section)
            total_chars += required_chars

            seen_content.add(normalised_content)
            document_counts[document_id] = count + 1

        if not context_parts:
            return "No sufficiently relevant content was found in the retrieved documents."

        return "\n\n---\n\n".join(context_parts)

    def get_selected_results(self, results):
        """Return results that meet the context relevance filter."""

        return [
            result for result in self._sort_results(results)
            if self._is_usable(result)
        ]
