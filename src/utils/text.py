"""Text processing utilities."""

import hashlib
import re
from html.parser import HTMLParser
from typing import Optional

from rapidfuzz import fuzz


class HTMLTextExtractor(HTMLParser):
    """Extract plain text from HTML."""

    def __init__(self) -> None:
        """Initialize HTML parser."""
        super().__init__()
        self.text_parts: list[str] = []

    def handle_data(self, data: str) -> None:
        """Handle text data."""
        self.text_parts.append(data)

    def get_text(self) -> str:
        """Get extracted text."""
        return "".join(self.text_parts)


def text_similarity(text1: str, text2: str) -> float:
    """
    Calculate similarity between two texts using token sort ratio.

    Args:
        text1: First text
        text2: Second text

    Returns:
        Similarity score between 0.0 and 1.0

    Example:
        >>> text_similarity("Hello World", "World Hello")
        1.0
        >>> text_similarity("Python", "Java")
        0.0
    """
    if not text1 or not text2:
        return 0.0

    # Normalize texts
    normalized1 = text1.lower().strip()
    normalized2 = text2.lower().strip()

    # Use token sort ratio for word order independence
    score = fuzz.token_sort_ratio(normalized1, normalized2)
    return score / 100.0


def content_hash(text: str) -> str:
    """
    Generate SHA256 hash of text content.

    Args:
        text: Text to hash

    Returns:
        Hexadecimal hash string

    Example:
        >>> content_hash("Hello World")
        'a591a6d40bf420404a011733cfb7b190d62c65bf0bcda32b57b277d9ad9f146e'
    """
    normalized = text.strip().lower()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def truncate_text(text: str, max_length: int = 280, suffix: str = "...") -> str:
    """
    Truncate text to maximum length, preserving word boundaries.

    Args:
        text: Text to truncate
        max_length: Maximum length including suffix
        suffix: Suffix to append when truncated

    Returns:
        Truncated text

    Example:
        >>> truncate_text("This is a long sentence", max_length=15)
        'This is a...'
    """
    if len(text) <= max_length:
        return text

    # Account for suffix length
    target_length = max_length - len(suffix)

    # Find last space before target length
    truncated = text[:target_length].rsplit(" ", 1)[0]
    return truncated + suffix


def html_to_text(html: str) -> str:
    """
    Convert HTML to plain text.

    Args:
        html: HTML string

    Returns:
        Plain text with HTML tags removed

    Example:
        >>> html_to_text("<p>Hello <b>World</b></p>")
        'Hello World'
    """
    parser = HTMLTextExtractor()
    parser.feed(html)
    text = parser.get_text()

    # Clean up whitespace
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_url(url: str) -> str:
    """
    Normalize URL for comparison.

    Args:
        url: URL to normalize

    Returns:
        Normalized URL

    Example:
        >>> normalize_url("https://example.com/path?utm_source=twitter")
        'https://example.com/path'
    """
    # Remove common tracking parameters
    url = re.sub(r"[?&](utm_[^&]+|ref=[^&]+)", "", url)

    # Remove trailing slash
    url = url.rstrip("/")

    # Remove fragment
    url = url.split("#")[0]

    return url
