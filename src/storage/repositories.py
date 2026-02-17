"""Repository pattern implementations for data access.

All repositories follow immutable patterns - they return new objects
rather than mutating existing ones.
"""

import sqlite3
from datetime import datetime, timedelta
from typing import Any

from src.storage.db import get_connection, transaction
from src.storage.models import Article, Post, Source
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    """Convert SQLite Row to dictionary."""
    return dict(row)


def _parse_datetime(value: str | None) -> datetime | None:
    """Parse datetime string from database."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None


class ArticleRepository:
    """Repository for article data access."""

    def __init__(self, db_path: str | None = None):
        """Initialize repository.

        Args:
            db_path: Path to database file. If None, uses default.
        """
        self.db_path = db_path

    def find_by_url(self, url: str) -> Article | None:
        """Find article by URL.

        Args:
            url: Article URL to search for.

        Returns:
            Article if found, None otherwise.
        """
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM articles WHERE url = ?", (url,))
            row = cursor.fetchone()
            if not row:
                return None
            return self._row_to_article(row)
        finally:
            conn.close()

    def find_by_status(self, status: str) -> list[Article]:
        """Find all articles with given status.

        Args:
            status: Status to filter by (e.g., 'pending', 'scored').

        Returns:
            List of articles with the given status.
        """
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM articles WHERE status = ?", (status,))
            rows = cursor.fetchall()
            return [self._row_to_article(row) for row in rows]
        finally:
            conn.close()

    def find_top_scored(self, limit: int, min_score: int) -> list[Article]:
        """Find top scored articles.

        Args:
            limit: Maximum number of articles to return.
            min_score: Minimum total score threshold.

        Returns:
            List of top scored articles, ordered by score descending.
        """
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM articles
                WHERE total_score >= ?
                ORDER BY total_score DESC
                LIMIT ?
                """,
                (min_score, limit),
            )
            rows = cursor.fetchall()
            return [self._row_to_article(row) for row in rows]
        finally:
            conn.close()

    def create(self, article: Article) -> Article:
        """Create a new article.

        Args:
            article: Article to create (id will be ignored).

        Returns:
            New Article instance with generated id.

        Raises:
            sqlite3.IntegrityError: If article with URL already exists.
        """
        with transaction(self.db_path) as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """
                INSERT INTO articles (
                    url, title, source, content, content_hash,
                    quality_score, relevance_score, educational_score,
                    practical_score, total_score, ai_summary, ai_reasoning,
                    status, fetched_at, scored_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    article.url,
                    article.title,
                    article.source,
                    article.content,
                    article.content_hash,
                    article.quality_score,
                    article.relevance_score,
                    article.educational_score,
                    article.practical_score,
                    article.total_score,
                    article.ai_summary,
                    article.ai_reasoning,
                    article.status,
                    article.fetched_at.isoformat() if article.fetched_at else None,
                    article.scored_at.isoformat() if article.scored_at else None,
                    now,
                    now,
                ),
            )
            article_id = cursor.lastrowid
            logger.info(f"Created article {article_id}: {article.title}")

        # Return new immutable instance with id
        return Article(
            id=article_id,
            url=article.url,
            title=article.title,
            source=article.source,
            content=article.content,
            content_hash=article.content_hash,
            quality_score=article.quality_score,
            relevance_score=article.relevance_score,
            educational_score=article.educational_score,
            practical_score=article.practical_score,
            total_score=article.total_score,
            ai_summary=article.ai_summary,
            ai_reasoning=article.ai_reasoning,
            status=article.status,
            fetched_at=article.fetched_at,
            scored_at=article.scored_at,
            created_at=_parse_datetime(now),
            updated_at=_parse_datetime(now),
        )

    def update(self, article: Article) -> Article:
        """Update an existing article.

        Args:
            article: Article with updated fields (must have id).

        Returns:
            New Article instance with updated timestamp.

        Raises:
            ValueError: If article has no id.
        """
        if article.id is None:
            raise ValueError("Cannot update article without id")

        with transaction(self.db_path) as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """
                UPDATE articles SET
                    url = ?, title = ?, source = ?, content = ?,
                    content_hash = ?, quality_score = ?, relevance_score = ?,
                    educational_score = ?, practical_score = ?, total_score = ?,
                    ai_summary = ?, ai_reasoning = ?, status = ?,
                    fetched_at = ?, scored_at = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    article.url,
                    article.title,
                    article.source,
                    article.content,
                    article.content_hash,
                    article.quality_score,
                    article.relevance_score,
                    article.educational_score,
                    article.practical_score,
                    article.total_score,
                    article.ai_summary,
                    article.ai_reasoning,
                    article.status,
                    article.fetched_at.isoformat() if article.fetched_at else None,
                    article.scored_at.isoformat() if article.scored_at else None,
                    now,
                    article.id,
                ),
            )
            logger.info(f"Updated article {article.id}: {article.title}")

        # Return new immutable instance with updated timestamp
        return Article(
            id=article.id,
            url=article.url,
            title=article.title,
            source=article.source,
            content=article.content,
            content_hash=article.content_hash,
            quality_score=article.quality_score,
            relevance_score=article.relevance_score,
            educational_score=article.educational_score,
            practical_score=article.practical_score,
            total_score=article.total_score,
            ai_summary=article.ai_summary,
            ai_reasoning=article.ai_reasoning,
            status=article.status,
            fetched_at=article.fetched_at,
            scored_at=article.scored_at,
            created_at=article.created_at,
            updated_at=_parse_datetime(now),
        )

    def exists_by_url(self, url: str) -> bool:
        """Check if article exists by URL.

        Args:
            url: Article URL to check.

        Returns:
            True if article exists, False otherwise.
        """
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM articles WHERE url = ?", (url,))
            return cursor.fetchone() is not None
        finally:
            conn.close()

    def _row_to_article(self, row: sqlite3.Row) -> Article:
        """Convert database row to Article instance.

        Args:
            row: SQLite row from articles table.

        Returns:
            Immutable Article instance.
        """
        return Article(
            id=row["id"],
            url=row["url"],
            title=row["title"],
            source=row["source"],
            content=row["content"],
            content_hash=row["content_hash"],
            quality_score=row["quality_score"],
            relevance_score=row["relevance_score"],
            educational_score=row["educational_score"],
            practical_score=row["practical_score"],
            total_score=row["total_score"],
            ai_summary=row["ai_summary"],
            ai_reasoning=row["ai_reasoning"],
            status=row["status"],
            fetched_at=_parse_datetime(row["fetched_at"]),
            scored_at=_parse_datetime(row["scored_at"]),
            created_at=_parse_datetime(row["created_at"]),
            updated_at=_parse_datetime(row["updated_at"]),
        )


class PostRepository:
    """Repository for post data access."""

    def __init__(self, db_path: str | None = None):
        """Initialize repository.

        Args:
            db_path: Path to database file. If None, uses default.
        """
        self.db_path = db_path

    def create(self, post: Post) -> Post:
        """Create a new post.

        Args:
            post: Post to create (id will be ignored).

        Returns:
            New Post instance with generated id.
        """
        with transaction(self.db_path) as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """
                INSERT INTO posts (
                    thread_id, article_ids, posted_at, created_at
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    post.thread_id,
                    post.article_ids,
                    post.posted_at.isoformat() if post.posted_at else None,
                    now,
                ),
            )
            post_id = cursor.lastrowid
            logger.info(f"Created post {post_id} with thread_id {post.thread_id}")

        return Post(
            id=post_id,
            thread_id=post.thread_id,
            article_ids=post.article_ids,
            posted_at=post.posted_at,
            created_at=_parse_datetime(now),
        )

    def find_recent(self, days: int) -> list[Post]:
        """Find posts from the last N days.

        Args:
            days: Number of days to look back.

        Returns:
            List of recent posts.
        """
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cutoff = (datetime.now() - timedelta(days=days)).isoformat()
            cursor.execute(
                """
                SELECT * FROM posts
                WHERE created_at >= ?
                ORDER BY created_at DESC
                """,
                (cutoff,),
            )
            rows = cursor.fetchall()
            return [self._row_to_post(row) for row in rows]
        finally:
            conn.close()

    def _row_to_post(self, row: sqlite3.Row) -> Post:
        """Convert database row to Post instance.

        Args:
            row: SQLite row from posts table.

        Returns:
            Immutable Post instance.
        """
        return Post(
            id=row["id"],
            thread_id=row["thread_id"],
            article_ids=row["article_ids"],
            posted_at=_parse_datetime(row["posted_at"]),
            created_at=_parse_datetime(row["created_at"]),
        )


class SourceRepository:
    """Repository for source data access."""

    def __init__(self, db_path: str | None = None):
        """Initialize repository.

        Args:
            db_path: Path to database file. If None, uses default.
        """
        self.db_path = db_path

    def find_all_enabled(self) -> list[Source]:
        """Find all enabled sources.

        Returns:
            List of enabled sources.
        """
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM sources WHERE enabled = 1")
            rows = cursor.fetchall()
            return [self._row_to_source(row) for row in rows]
        finally:
            conn.close()

    def update_last_fetch(self, name: str) -> None:
        """Update last fetch timestamp for a source.

        Args:
            name: Source name to update.
        """
        with transaction(self.db_path) as conn:
            cursor = conn.cursor()
            now = datetime.now().isoformat()
            cursor.execute(
                """
                UPDATE sources SET
                    last_fetch_at = ?, updated_at = ?
                WHERE name = ?
                """,
                (now, now, name),
            )
            logger.info(f"Updated last_fetch_at for source {name}")

    def _row_to_source(self, row: sqlite3.Row) -> Source:
        """Convert database row to Source instance.

        Args:
            row: SQLite row from sources table.

        Returns:
            Immutable Source instance.
        """
        return Source(
            id=row["id"],
            name=row["name"],
            type=row["type"],
            config=row["config"],
            enabled=bool(row["enabled"]),
            last_fetch_at=_parse_datetime(row["last_fetch_at"]),
            created_at=_parse_datetime(row["created_at"]),
            updated_at=_parse_datetime(row["updated_at"]),
        )
