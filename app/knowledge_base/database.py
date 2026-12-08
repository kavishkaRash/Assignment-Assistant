import sqlite3
from pathlib import Path


class KnowledgeBaseDatabase:
    """Manages the SQLite database for the Assignment Assistant."""

    def __init__(
        self,
        database_path="Knowledge-Base/database/assignment_assistant.db"
    ):
        self.database_path = Path(database_path)
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

        self.initialize_database()

    def get_connection(self):
        """Create and return a SQLite database connection."""

        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        return connection

    def initialize_database(self):
        """Create tables and safely migrate existing database."""

        with self.get_connection() as connection:

            # Store document information.
            connection.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    original_file_name TEXT NOT NULL,
                    original_file_path TEXT,
                    file_type TEXT,
                    title TEXT,
                    character_count INTEGER DEFAULT 0,
                    section_count INTEGER DEFAULT 0,
                    source_type TEXT DEFAULT 'assignment_brief',
                    unit TEXT,
                    source_folder TEXT,
                    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(original_file_path)
                )
            """)

            # Safely add new columns to existing databases.
            existing_columns = {
                row["name"]
                for row in connection.execute(
                    "PRAGMA table_info(documents)"
                ).fetchall()
            }

            migrations = {
                "source_type": (
                    "ALTER TABLE documents "
                    "ADD COLUMN source_type TEXT "
                    "DEFAULT 'assignment_brief'"
                ),
                "unit": (
                    "ALTER TABLE documents "
                    "ADD COLUMN unit TEXT"
                ),
                "source_folder": (
                    "ALTER TABLE documents "
                    "ADD COLUMN source_folder TEXT"
                )
            }

            for column, migration_sql in migrations.items():

                if column not in existing_columns:
                    connection.execute(migration_sql)
                    print(f"Database migration: added {column}")

            # Store individual document sections.
            connection.execute("""
                CREATE TABLE IF NOT EXISTS sections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER NOT NULL,
                    section_number INTEGER NOT NULL,
                    location TEXT,
                    element_type TEXT,
                    content TEXT NOT NULL,
                    FOREIGN KEY(document_id)
                        REFERENCES documents(id)
                        ON DELETE CASCADE,
                    UNIQUE(document_id, section_number)
                )
            """)

            # Full-text search index.
            connection.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS sections_fts
                USING fts5(
                    content,
                    location,
                    original_file_name,
                    content='',
                    tokenize='unicode61'
                )
            """)

            # Track indexed documents.
            connection.execute("""
                CREATE TABLE IF NOT EXISTS indexing_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    status TEXT NOT NULL,
                    message TEXT,
                    indexed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(document_id)
                        REFERENCES documents(id)
                        ON DELETE SET NULL
                )
            """)

            connection.commit()

    def get_database_info(self):
        """Return basic database statistics."""

        with self.get_connection() as connection:

            document_count = connection.execute(
                "SELECT COUNT(*) FROM documents"
            ).fetchone()[0]

            section_count = connection.execute(
                "SELECT COUNT(*) FROM sections"
            ).fetchone()[0]

            return {
                "database_path": str(self.database_path),
                "documents": document_count,
                "sections": section_count
            }


if __name__ == "__main__":

    database = KnowledgeBaseDatabase()

    print("\nKNOWLEDGE BASE DATABASE")
    print("=======================")

    info = database.get_database_info()

    for key, value in info.items():
        print(f"{key}: {value}")

    print("\nDatabase initialized successfully!")
