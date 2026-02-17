"""Database connection management for SQLite.

Provides connection pooling and transaction context managers.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from src.utils.logger import get_logger

logger = get_logger(__name__)

# Default database path
DEFAULT_DB_PATH = "data/tech_news.db"


def get_connection(db_path: str | None = None) -> sqlite3.Connection:
    """Get a SQLite database connection.

    Args:
        db_path: Path to database file. If None, uses default path.

    Returns:
        SQLite connection with row factory enabled.

    Raises:
        sqlite3.Error: If connection fails.
    """
    path = db_path or DEFAULT_DB_PATH

    # Ensure parent directory exists
    Path(path).parent.mkdir(parents=True, exist_ok=True)

    try:
        conn = sqlite3.connect(path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        return conn
    except sqlite3.Error as e:
        logger.error(f"Failed to connect to database at {path}: {e}")
        raise


@contextmanager
def transaction(
    db_path: str | None = None,
) -> Generator[sqlite3.Connection, None, None]:
    """Context manager for database transactions.

    Automatically commits on success, rolls back on error.

    Args:
        db_path: Path to database file. If None, uses default path.

    Yields:
        SQLite connection within transaction context.

    Raises:
        sqlite3.Error: If transaction fails.

    Example:
        with transaction() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO articles ...")
    """
    conn = get_connection(db_path)
    try:
        yield conn
        conn.commit()
        logger.debug("Transaction committed successfully")
    except Exception as e:
        conn.rollback()
        logger.error(f"Transaction rolled back due to error: {e}")
        raise
    finally:
        conn.close()
