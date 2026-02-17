#!/usr/bin/env python3
"""Initialize the SQLite database with required tables."""

import os
import sqlite3
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def init_database(db_path: str) -> None:
    """Initialize database with required tables.

    Args:
        db_path: Path to SQLite database file
    """
    # Create data directory if it doesn't exist
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create articles table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            source TEXT NOT NULL,
            content TEXT,
            content_hash TEXT,
            quality_score INTEGER,
            relevance_score INTEGER,
            educational_score INTEGER,
            practical_score INTEGER,
            total_score INTEGER,
            ai_summary TEXT,
            ai_reasoning TEXT,
            status TEXT DEFAULT 'pending',
            fetched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            scored_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create index on URL for faster lookups
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_articles_url
        ON articles(url)
    """)

    # Create index on status for filtering
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_articles_status
        ON articles(status)
    """)

    # Create index on total_score for ranking
    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_articles_total_score
        ON articles(total_score DESC)
    """)

    # Create posts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            thread_id TEXT UNIQUE,
            article_ids TEXT NOT NULL,
            posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Create sources table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            type TEXT NOT NULL,
            config TEXT,
            enabled BOOLEAN DEFAULT 1,
            last_fetch_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

    print(f"Database initialized successfully at {db_path}")


if __name__ == "__main__":
    # Get database path from environment or use default
    db_path = os.getenv("DATABASE_PATH", "data/tech_news.db")
    init_database(db_path)
