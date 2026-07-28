"""
Database Connection Manager for SQLite with WAL Mode and Transaction Support.
"""

import sqlite3
from typing import Any, List, Optional, Tuple, Dict
from pathlib import Path
from config.app_config import DATABASE_PATH, BASE_DIR
from utils.exceptions import DatabaseException
from utils.logger import get_logger

logger = get_logger()

class DatabaseManager:
    """Manages SQLite connections, schema initialization, and transactional queries."""

    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path

    def get_connection(self) -> sqlite3.Connection:
        """Creates and returns a configured sqlite3 Connection with row factory."""
        try:
            conn = sqlite3.connect(self.db_path, timeout=20.0)
            conn.row_factory = sqlite3.Row
            # Enable PRAGMAs for SQLite durability and speed
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            return conn
        except sqlite3.Error as e:
            logger.error(f"Failed to connect to database at {self.db_path}: {e}")
            raise DatabaseException(f"Database connection error: {str(e)}")

    def initialize_database(self) -> None:
        """Executes the DDL schema script to initialize all tables and indexes."""
        schema_path = BASE_DIR / "database" / "schema.sql"
        if not schema_path.exists():
            raise DatabaseException(f"Schema file not found at {schema_path}")

        try:
            with open(schema_path, "r", encoding="utf-8") as f:
                schema_script = f.read()

            with self.get_connection() as conn:
                conn.executescript(schema_script)
                conn.commit()
            logger.info("Database schema initialized successfully.")
        except Exception as e:
            logger.error(f"Failed to initialize database schema: {e}")
            raise DatabaseException(f"Schema initialization error: {str(e)}")

    def execute_query(self, query: str, params: Tuple[Any, ...] = ()) -> List[sqlite3.Row]:
        """Executes a SELECT query and returns rows as sqlite3.Row list."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                return cursor.fetchall()
        except sqlite3.Error as e:
            logger.error(f"Query Execution Error: {query} | Params: {params} | Error: {e}")
            raise DatabaseException(f"Database query failed: {str(e)}")

    def execute_one(self, query: str, params: Tuple[Any, ...] = ()) -> Optional[sqlite3.Row]:
        """Executes a SELECT query and returns a single row or None."""
        rows = self.execute_query(query, params)
        return rows[0] if rows else None

    def execute_non_query(self, query: str, params: Tuple[Any, ...] = ()) -> int:
        """Executes an INSERT, UPDATE, or DELETE query and returns lastrowid or rowcount."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params)
                conn.commit()
                return cursor.lastrowid if cursor.lastrowid else cursor.rowcount
        except sqlite3.IntegrityError as e:
            logger.warning(f"Database integrity conflict: {e}")
            raise DatabaseException(f"Data integrity constraint failed: {str(e)}")
        except sqlite3.Error as e:
            logger.error(f"Execution Error: {query} | Params: {params} | Error: {e}")
            raise DatabaseException(f"Database update failed: {str(e)}")

    def execute_transaction(self, queries_with_params: List[Tuple[str, Tuple[Any, ...]]]) -> bool:
        """Executes multiple queries within a single atomic transaction."""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("BEGIN TRANSACTION;")
            for query, params in queries_with_params:
                cursor.execute(query, params)
            conn.commit()
            return True
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Transaction failed and was rolled back: {e}")
            raise DatabaseException(f"Transaction failed: {str(e)}")
        finally:
            if conn:
                conn.close()

# Global database manager instance
db_manager = DatabaseManager()
