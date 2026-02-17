"""RSS feed fetcher implementation.

Fetches and parses RSS/Atom feeds using feedparser,
extracts article data from feed entries.
"""

import asyncio
from typing import Any

import feedparser

from src.utils import get_logger, html_to_text

from .base import ArticleDict, BaseFetcher

logger = get_logger()


class RSSFetcher(BaseFetcher):
    """Fetch articles from RSS/Atom feeds.

    Parses configured feed URLs using feedparser (synchronous library),
    running in a thread executor to stay async-compatible.
    """

    def __init__(self) -> None:
        """Initialize with RSS-specific config."""
        super().__init__(source_name="rss", requests_per_second=3.0)

    async def fetch(self) -> list[ArticleDict]:
        """Fetch articles from all configured RSS feeds.

        Returns:
            List of article dicts from RSS feeds.
        """
        if not self.config.enabled:
            logger.info("RSS source is disabled, skipping")
            return []

        feeds = self.config.feeds or []
        if not feeds:
            logger.warning("RSS: no feeds configured")
            return []

        logger.info(f"Fetching RSS feeds ({len(feeds)} feeds configured)")

        # feedparser is synchronous; run in executor
        loop = asyncio.get_event_loop()
        tasks = [
            loop.run_in_executor(None, self._parse_feed, feed)
            for feed in feeds
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles: list[ArticleDict] = []
        for result in results:
            if isinstance(result, Exception):
                logger.warning(f"RSS feed parse failed: {result}")
                continue
            articles.extend(result)

        logger.info(f"RSS: fetched {len(articles)} articles")
        return articles

    def _parse_feed(self, feed_config: dict[str, str]) -> list[ArticleDict]:
        """Parse a single RSS/Atom feed.

        Args:
            feed_config: Dict with 'url' and 'name' keys.

        Returns:
            List of article dicts from this feed.
        """
        url = feed_config.get("url", "")
        name = feed_config.get("name", url)

        if not url:
            logger.warning(f"RSS feed '{name}' has no URL, skipping")
            return []

        try:
            parsed = feedparser.parse(url)
        except Exception as exc:
            logger.error(f"Failed to parse RSS feed '{name}' ({url}): {exc}")
            return []

        if parsed.bozo and not parsed.entries:
            logger.warning(
                f"RSS feed '{name}' returned errors: {parsed.bozo_exception}"
            )
            return []

        max_items = self.config.max_items
        articles: list[ArticleDict] = []

        for entry in parsed.entries[:max_items]:
            article = self._parse_entry(entry, name)
            if article:
                articles.append(article)

        logger.debug(f"RSS '{name}': got {len(articles)} entries")
        return articles

    def _parse_entry(
        self, entry: Any, feed_name: str
    ) -> ArticleDict | None:
        """Parse a single feed entry into an article dict.

        Args:
            entry: feedparser entry object.
            feed_name: Human-readable feed name for source field.

        Returns:
            Article dict or None if entry is unusable.
        """
        link = entry.get("link", "")
        title = entry.get("title", "")
        if not link or not title:
            return None

        # Extract content: prefer content field, fall back to summary
        content = self._extract_content(entry)

        # Extract published date
        published = entry.get("published", entry.get("updated", ""))

        return self._build_article(
            url=link,
            title=title,
            source=f"RSS/{feed_name}",
            content=content,
            metadata={
                "feed_name": feed_name,
                "published": published,
                "author": entry.get("author", ""),
                "tags": [
                    tag.get("term", "") for tag in entry.get("tags", [])
                ],
            },
        )

    @staticmethod
    def _extract_content(entry: Any) -> str | None:
        """Extract and clean content from a feed entry.

        Args:
            entry: feedparser entry object.

        Returns:
            Plain text content or None.
        """
        # Try structured content first
        content_list = entry.get("content", [])
        if content_list:
            raw = content_list[0].get("value", "")
            if raw:
                return html_to_text(raw)

        # Fall back to summary
        summary = entry.get("summary", "")
        if summary:
            return html_to_text(summary)

        return None
