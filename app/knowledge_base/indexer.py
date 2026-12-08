import json
import re
from pathlib import Path

from app.knowledge_base.database import KnowledgeBaseDatabase


class KnowledgeBaseIndexer:
    """Indexes assignment briefs, lecture notes and reference books."""

    def __init__(
        self,
        processed_directories=None,
        database=None
    ):
        self.processed_directories = processed_directories or [
            Path("Knowledge-Base/processed-documents"),
            Path("Knowledge-Base/processed-lecture-notes")
        ]

        self.database = database or KnowledgeBaseDatabase()

    def index_all_documents(self):
        """Find and index all processed documents."""

        metadata_files = []

        for directory in self.processed_directories:

            if directory.exists():
                metadata_files.extend(
                    directory.rglob("metadata.json")
                )
            else:
                print(f"Directory not found: {directory}")

        metadata_files = sorted(set(metadata_files))

        if not metadata_files:
            print("No metadata files found.")
            return

        successful = 0
        failed = 0

        print("\nKNOWLEDGE BASE INDEXING")
        print("=======================")
        print(f"Documents found: {len(metadata_files)}")

        for metadata_file in metadata_files:

            try:
                self.index_document(metadata_file)
                successful += 1

            except Exception as error:
                failed += 1
                print(f"\nFAILED: {metadata_file}")
                print(f"Reason: {error}")

        print("\nINDEXING SUMMARY")
        print("================")
        print(f"Successful documents: {successful}")
        print(f"Failed documents: {failed}")

        print("\nDATABASE STATISTICS")
        print("===================")

        info = self.database.get_database_info()

        for key, value in info.items():
            print(f"{key}: {value}")

    def identify_metadata(self, metadata, metadata_file):
        """Identify document category and unit."""

        original_name = metadata.get(
            "original_file_name",
            metadata_file.parent.name
        )

        original_path = metadata.get(
            "original_file_path",
            str(metadata_file.parent)
        )

        if metadata_file.is_relative_to(
            Path("Knowledge-Base/processed-documents")
        ):
            source_type = "assignment_brief"

        elif metadata.get("resource_type") == "Reference-Books":
            source_type = "reference_book"

        else:
            source_type = "lecture_note"

        unit = metadata.get("unit")

        if not unit:
            match = re.search(
                r"Unit\s*(\d+)",
                f"{original_name} {metadata.get('title', '')}",
                re.IGNORECASE
            )

            unit = f"Unit-{match.group(1)}" if match else None

        source_folder = metadata.get("source_folder")

        if not source_folder:
            source_folder = Path(original_path).parent.name

        return source_type, unit, source_folder

    def index_document(self, metadata_file):
        """Index one document and its sections."""

        with open(metadata_file, "r", encoding="utf-8") as file:
            metadata = json.load(file)

        original_name = metadata.get(
            "original_file_name",
            metadata_file.parent.name
        )

        original_path = metadata.get(
            "original_file_path",
            str(metadata_file.parent)
        )

        sections = metadata.get("sections", [])

        if not sections:
            raise ValueError("Document contains no extracted sections.")

        source_type, unit, source_folder = self.identify_metadata(
            metadata,
            metadata_file
        )

        # Prepare non-empty sections.
        prepared_sections = []

        for number, section in enumerate(sections, start=1):

            content = section.get("text", "").strip()

            if not content:
                continue

            prepared_sections.append({
                "number": number,
                "content": content,
                "location": section.get("location", "Unknown"),
                "element_type": section.get("element_type", "unknown")
            })

        if not prepared_sections:
            raise ValueError("Document contains no searchable text.")

        with self.database.get_connection() as connection:

            # Check whether this document was indexed previously.
            existing = connection.execute(
                """
                SELECT id, original_file_name
                FROM documents
                WHERE original_file_path = ?
                """,
                (original_path,)
            ).fetchone()

            # Remove old FTS entries before re-indexing.
            if existing:

                old_sections = connection.execute(
                    """
                    SELECT id, content, location
                    FROM sections
                    WHERE document_id = ?
                    """,
                    (existing["id"],)
                ).fetchall()

                for old_section in old_sections:

                    connection.execute(
                        """
                        INSERT INTO sections_fts(
                            sections_fts,
                            rowid,
                            content,
                            location,
                            original_file_name
                        )
                        VALUES ('delete', ?, ?, ?, ?)
                        """,
                        (
                            old_section["id"],
                            old_section["content"],
                            old_section["location"] or "",
                            existing["original_file_name"]
                        )
                    )

                connection.execute(
                    "DELETE FROM documents WHERE id = ?",
                    (existing["id"],)
                )

            # Insert document information.
            cursor = connection.execute(
                """
                INSERT INTO documents (
                    original_file_name,
                    original_file_path,
                    file_type,
                    title,
                    character_count,
                    section_count,
                    source_type,
                    unit,
                    source_folder
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    original_name,
                    original_path,
                    metadata.get("file_type"),
                    metadata.get("title"),
                    metadata.get("character_count", 0),
                    len(prepared_sections),
                    source_type,
                    unit,
                    source_folder
                )
            )

            document_id = cursor.lastrowid

            # Insert document sections and FTS entries.
            for section in prepared_sections:

                section_cursor = connection.execute(
                    """
                    INSERT INTO sections (
                        document_id,
                        section_number,
                        location,
                        element_type,
                        content
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        document_id,
                        section["number"],
                        section["location"],
                        section["element_type"],
                        section["content"]
                    )
                )

                section_id = section_cursor.lastrowid

                connection.execute(
                    """
                    INSERT INTO sections_fts (
                        rowid,
                        content,
                        location,
                        original_file_name
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        section_id,
                        section["content"],
                        section["location"],
                        original_name
                    )
                )

            # Record successful indexing.
            connection.execute(
                """
                INSERT INTO indexing_log (
                    document_id,
                    status,
                    message
                )
                VALUES (?, ?, ?)
                """,
                (
                    document_id,
                    "SUCCESS",
                    f"Indexed {len(prepared_sections)} sections."
                )
            )

        print(
            f"\nIndexed: {original_name} | "
            f"{source_type} | {unit or 'Unit unknown'}"
        )
        print(f"Sections: {len(prepared_sections)}")


if __name__ == "__main__":

    indexer = KnowledgeBaseIndexer()
    indexer.index_all_documents()
