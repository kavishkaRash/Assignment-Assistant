import re

from app.knowledge_base.database import KnowledgeBaseDatabase


class KnowledgeBaseRetriever:
    """Searches the knowledge base using weighted keywords and BM25."""

    STOPWORDS = {
        "a", "an", "the", "is", "are", "was", "were", "be", "been",
        "being", "do", "does", "did", "what", "when", "where", "why",
        "how", "who", "which", "this", "that", "these", "those",
        "and", "or", "but", "if", "then", "than", "of", "in", "on",
        "at", "to", "for", "from", "with", "by", "about", "as",
        "into", "through", "during", "before", "after", "above",
        "below", "between", "under", "over", "it", "its", "i",
        "we", "you", "they", "he", "she", "them", "their",
        "my", "our", "your", "me", "us", "can", "could", "should",
        "would", "will", "shall", "may", "might", "must",
        "explain", "describe", "discuss", "tell", "give", "show",
        "please", "need", "want", "help"
    }

    # Words that identify metadata rather than the actual subject.
    METADATA_KEYWORDS = {
        "unit", "assignment", "level", "pearson", "btec"
    }

    # Generic words receive less importance than specific subject terms.
    LOW_WEIGHT_KEYWORDS = {
        "date", "final", "exact", "information", "details",
        "requirement", "requirements", "document", "documents"
    }

    def __init__(self, database=None):
        self.database = database or KnowledgeBaseDatabase()

    def extract_keywords(self, query):
        words = re.findall(r"[A-Za-z0-9_]+", query.lower())

        keywords = []

        for word in words:
            if word in self.STOPWORDS:
                continue

            if word in self.METADATA_KEYWORDS:
                continue

            if word.isdigit() or len(word) <= 1:
                continue

            if word not in keywords:
                keywords.append(word)

        return keywords

    def get_keyword_weight(self, word):
        if word in self.LOW_WEIGHT_KEYWORDS:
            return 0.5

        return 1.0

    def build_search_query(self, query, operator="OR"):
        unique_words = self.extract_keywords(query)

        if not unique_words:
            return ""

        return f" {operator} ".join(
            f'"{word}"' for word in unique_words
        )

    def _execute_search(
        self,
        fts_query,
        limit,
        unit=None,
        source_types=None
    ):
        if not fts_query:
            return []

        sql = """
            SELECT
                s.id AS section_id,
                s.content,
                s.location,
                s.section_number,
                d.id AS document_id,
                d.original_file_name,
                d.title,
                d.source_type,
                d.unit,
                d.source_folder,
                bm25(sections_fts) AS relevance
            FROM sections_fts
            JOIN sections s
                ON s.id = sections_fts.rowid
            JOIN documents d
                ON d.id = s.document_id
            WHERE sections_fts MATCH ?
        """

        params = [fts_query]

        if unit:
            sql += " AND d.unit = ?"
            params.append(unit)

        if source_types:
            placeholders = ", ".join(
                "?" for _ in source_types
            )
            sql += f" AND d.source_type IN ({placeholders})"
            params.extend(source_types)

        sql += """
            ORDER BY bm25(sections_fts)
            LIMIT ?
        """

        params.append(max(1, min(int(limit), 100)))

        with self.database.get_connection() as conn:
            rows = conn.execute(sql, params).fetchall()

        return [dict(row) for row in rows]

    def search(
        self,
        query,
        limit=5,
        unit=None,
        source_types=None
    ):
        """
        Retrieve sections using weighted keyword coverage and BM25.
        """

        safe_limit = max(1, min(int(limit), 20))

        keywords = self.extract_keywords(query)

        if not keywords:
            return []

        or_query = self.build_search_query(
            query,
            operator="OR"
        )

        results = self._execute_search(
            or_query,
            100,
            unit,
            source_types
        )

        if not results:
            return []

        total_weight = sum(
            self.get_keyword_weight(word)
            for word in keywords
        )

        for result in results:
            content = (
                result.get("content") or ""
            ).lower()

            matched_keywords = [
                word
                for word in keywords
                if re.search(
                    r"\b" + re.escape(word) + r"\b",
                    content
                )
            ]

            matched_weight = sum(
                self.get_keyword_weight(word)
                for word in matched_keywords
            )

            result["matched_keywords"] = matched_keywords

            result["keyword_coverage"] = (
                matched_weight / total_weight
                if total_weight
                else 0
            )

            result["matched_keyword_count"] = len(
                matched_keywords
            )

        results.sort(
            key=lambda item: (
                -item["keyword_coverage"],
                item["relevance"]
            )
        )

        return results[:safe_limit]
