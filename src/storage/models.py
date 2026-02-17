"""Data models for the tech news curation system.

All models are immutable (frozen dataclasses) to prevent accidental mutations.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Article:
    """Immutable article model matching database schema."""

    url: str
    title: str
    source: str
    content: str | None = None
    content_hash: str | None = None
    quality_score: int | None = None
    relevance_score: int | None = None
    educational_score: int | None = None
    practical_score: int | None = None
    total_score: int | None = None
    ai_summary: str | None = None
    ai_reasoning: str | None = None
    status: str = "pending"
    fetched_at: datetime | None = None
    scored_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    id: int | None = None


@dataclass(frozen=True)
class Post:
    """Immutable post model for published content."""

    article_ids: str
    thread_id: str | None = None
    posted_at: datetime | None = None
    created_at: datetime | None = None
    id: int | None = None


@dataclass(frozen=True)
class Source:
    """Immutable source model for content sources."""

    name: str
    type: str
    config: str | None = None
    enabled: bool = True
    last_fetch_at: datetime | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    id: int | None = None
