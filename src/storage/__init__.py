"""Storage layer for the tech news curation system.

Provides database access through repository pattern with immutable models.
"""

from src.storage.db import get_connection, transaction
from src.storage.models import Article, Post, Source
from src.storage.repositories import (
    ArticleRepository,
    PostRepository,
    SourceRepository,
)

__all__ = [
    "get_connection",
    "transaction",
    "Article",
    "Post",
    "Source",
    "ArticleRepository",
    "PostRepository",
    "SourceRepository",
]
