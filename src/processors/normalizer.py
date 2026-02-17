"""Article normalization processor.

Converts raw fetcher output to standardized Article objects.
"""

import html
import re
from datetime import datetime

from src.storage.models import Article
from src.utils.logger import get_logger
from src.utils.text import content_hash

logger = get_logger(__name__)


def normalize_article(article_dict: dict) -> Article:
    """Normalize raw article data to Article model.

    Args:
        article_dict: Raw article data from fetcher with keys:
            - url (required): Article URL
            - title (required): Article title
            - source (required): Source name
            - content (optional): Article content
            - fetched_at (optional): Fetch timestamp

    Returns:
        Normalized Article object with cleaned fields.

    Raises:
        ValueError: If required fields are missing or invalid.

    Example:
        >>> raw = {
        ...     "url": "https://example.com/article",
        ...     "title": "  Test &amp; Article  ",
        ...     "source": "example",
        ...     "content": "Some content"
        ... }
        >>> article = normalize_article(raw)
        >>> article.title
        'Test & Article'
    """
    # Validate required fields
    if not article_dict.get("url"):
        raise ValueError("Article URL is required")
    if not article_dict.get("title"):
        raise ValueError("Article title is required")
    if not article_dict.get("source"):
        raise ValueError("Article source is required")

    # Extract and clean fields
    url = _clean_text(article_dict["url"])
    title = _clean_text(article_dict["title"])
    source = _clean_text(article_dict["source"])
    content = _clean_text(article_dict.get("content", "")) if article_dict.get("content") else None

    # Parse fetched_at timestamp
    fetched_at = article_dict.get("fetched_at")
    if isinstance(fetched_at, str):
        try:
            fetched_at = datetime.fromisoformat(fetched_at)
        except (ValueError, TypeError):
            fetched_at = None
    elif not isinstance(fetched_at, datetime):
        fetched_at = None

    # Generate content hash if content exists
    hash_value = content_hash(content) if content else None

    logger.debug(f"Normalized article: {title} from {source}")

    return Article(
        url=url,
        title=title,
        source=source,
        content=content,
        content_hash=hash_value,
        fetched_at=fetched_at or datetime.now(),
        status="pending",
    )


def _clean_text(text: str) -> str:
    """Clean text by decoding HTML entities and normalizing whitespace.

    Args:
        text: Text to clean.

    Returns:
        Cleaned text.

    Example:
        >>> _clean_text("  Hello &amp; World  ")
        'Hello & World'
    """
    if not text:
        return ""

    # Decode HTML entities
    text = html.unescape(text)

    # Normalize whitespace
    text = re.sub(r"\s+", " ", text)

    # Strip leading/trailing whitespace
    return text.strip()
