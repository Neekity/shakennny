"""Dev.to fetcher implementation.

Fetches articles from the Dev.to public API,
filters by configured tags and minimum reactions.
"""

from typing import Any

import httpx

from src.utils import get_logger

from .base import ArticleDict, BaseFetcher

logger = get_logger()

DEVTO_API_URL = "https://dev.to/api/articles"


class DevToFetcher(BaseFetcher):
    """Fetch articles from Dev.to.

    Queries the Dev.to API per configured tag, deduplicates by ID,
    and filters by minimum positive reaction count.
    """

    def __init__(self) -> None:
        """Initialize with Dev.to-specific rate limit."""
        super().__init__(source_name="devto", requests_per_second=5.0)

    async def fetch(self) -> list[ArticleDict]:
        """Fetch Dev.to articles filtered by tags and reactions.

        Returns:
            List of article dicts from Dev.to.
        """
        if not self.config.enabled:
            logger.info("Dev.to source is disabled, skipping")
            return []

        tags = self.config.tags or []
        max_items = self.config.max_items
        min_reactions = self.config.min_score or 0

        logger.info(
            f"Fetching Dev.to articles (tags={tags}, "
            f"max_items={max_items}, min_reactions={min_reactions})"
        )

        seen_ids: set[int] = set()
        articles: list[ArticleDict] = []

        async with httpx.AsyncClient(timeout=30.0) as client:
            if tags:
                for tag in tags:
                    tag_articles = await self._fetch_by_tag(
                        client, tag, max_items, min_reactions
                    )
                    for article in tag_articles:
                        article_id = article["metadata"]["devto_id"]
                        if article_id not in seen_ids:
                            seen_ids.add(article_id)
                            articles.append(article)
            else:
                articles = await self._fetch_by_tag(
                    client, None, max_items, min_reactions
                )

        logger.info(f"Dev.to: fetched {len(articles)} articles")
        return articles

    async def _fetch_by_tag(
        self,
        client: httpx.AsyncClient,
        tag: str | None,
        per_page: int,
        min_reactions: int,
    ) -> list[ArticleDict]:
        """Fetch articles for a single tag.

        Args:
            client: httpx async client.
            tag: Dev.to tag to filter by, or None for all.
            per_page: Number of articles to request.
            min_reactions: Minimum positive_reactions_count.

        Returns:
            Filtered list of article dicts.
        """
        params: dict[str, Any] = {"per_page": per_page}
        if tag:
            params["tag"] = tag

        try:
            data: list[dict[str, Any]] = await self._safe_get_json(
                client, f"{DEVTO_API_URL}?{_encode_params(params)}"
            )
        except httpx.HTTPError as exc:
            logger.error(f"Failed to fetch Dev.to articles for tag={tag}: {exc}")
            return []

        if not data:
            return []

        articles: list[ArticleDict] = []
        for item in data:
            reactions = item.get("positive_reactions_count", 0)
            if reactions < min_reactions:
                continue

            url = item.get("url", "")
            title = item.get("title", "")
            if not url or not title:
                continue

            articles.append(
                self._build_article(
                    url=url,
                    title=title,
                    source="DevTo",
                    content=item.get("description"),
                    metadata={
                        "devto_id": item.get("id", 0),
                        "positive_reactions_count": reactions,
                        "comments_count": item.get("comments_count", 0),
                        "published_at": item.get("published_at", ""),
                        "tag_list": item.get("tag_list", []),
                        "user": item.get("user", {}).get("username", ""),
                        "reading_time_minutes": item.get("reading_time_minutes", 0),
                    },
                )
            )

        return articles


def _encode_params(params: dict[str, Any]) -> str:
    """Encode query parameters to URL string.

    Args:
        params: Dictionary of query parameters.

    Returns:
        URL-encoded query string.
    """
    parts = [f"{k}={v}" for k, v in params.items() if v is not None]
    return "&".join(parts)
