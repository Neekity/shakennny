"""HackerNews fetcher implementation.

Fetches top stories from the HackerNews Firebase API,
filters by minimum score, and returns standardized article dicts.
"""

import asyncio
from typing import Any

import httpx

from src.utils import get_logger

from .base import ArticleDict, BaseFetcher

logger = get_logger()

HN_BASE_URL = "https://hacker-news.firebaseio.com/v0"
HN_TOP_STORIES_URL = f"{HN_BASE_URL}/topstories.json"
HN_ITEM_URL = f"{HN_BASE_URL}/item/{{item_id}}.json"


class HackerNewsFetcher(BaseFetcher):
    """Fetch top stories from HackerNews.

    Retrieves top story IDs, then fetches each item's details
    in parallel (respecting rate limits). Filters by min_score.
    """

    def __init__(self) -> None:
        """Initialize with HN-specific rate limit."""
        super().__init__(source_name="hackernews", requests_per_second=10.0)

    async def fetch(self) -> list[ArticleDict]:
        """Fetch top HN stories filtered by minimum score.

        Returns:
            List of article dicts from HackerNews.
        """
        if not self.config.enabled:
            logger.info("HackerNews source is disabled, skipping")
            return []

        max_items = self.config.max_items
        min_score = self.config.min_score or 0

        logger.info(
            "Fetching HackerNews top stories "
            f"(max_items={max_items}, min_score={min_score})"
        )

        async with httpx.AsyncClient(timeout=30.0) as client:
            story_ids = await self._fetch_top_story_ids(client, max_items)
            articles = await self._fetch_stories(client, story_ids, min_score)

        logger.info(f"HackerNews: fetched {len(articles)} articles")
        return articles

    async def _fetch_top_story_ids(
        self, client: httpx.AsyncClient, limit: int
    ) -> list[int]:
        """Fetch top story IDs from HN API.

        Args:
            client: httpx async client.
            limit: Max number of story IDs to return.

        Returns:
            List of story IDs.
        """
        try:
            data = await self._safe_get_json(client, HN_TOP_STORIES_URL)
            ids: list[int] = data[:limit] if data else []
            logger.debug(f"HackerNews: got {len(ids)} story IDs")
            return ids
        except httpx.HTTPError as exc:
            logger.error(f"Failed to fetch HN top stories: {exc}")
            return []

    async def _fetch_stories(
        self,
        client: httpx.AsyncClient,
        story_ids: list[int],
        min_score: int,
    ) -> list[ArticleDict]:
        """Fetch story details in parallel and filter by score.

        Args:
            client: httpx async client.
            story_ids: List of HN item IDs.
            min_score: Minimum score threshold.

        Returns:
            Filtered list of article dicts.
        """
        tasks = [self._fetch_item(client, sid) for sid in story_ids]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        articles: list[ArticleDict] = []
        for result in results:
            if isinstance(result, Exception):
                logger.warning(f"HackerNews item fetch failed: {result}")
                continue
            if result is None:
                continue
            if result.get("metadata", {}).get("score", 0) >= min_score:
                articles.append(result)

        return articles

    async def _fetch_item(
        self, client: httpx.AsyncClient, item_id: int
    ) -> ArticleDict | None:
        """Fetch a single HN item and convert to article dict.

        Args:
            client: httpx async client.
            item_id: HackerNews item ID.

        Returns:
            Article dict or None if item is unusable.
        """
        url = HN_ITEM_URL.format(item_id=item_id)
        try:
            item: dict[str, Any] = await self._safe_get_json(client, url)
        except httpx.HTTPError as exc:
            logger.warning(f"Failed to fetch HN item {item_id}: {exc}")
            return None

        if not item or item.get("type") != "story":
            return None

        article_url = item.get("url", f"https://news.ycombinator.com/item?id={item_id}")
        title = item.get("title", "")
        if not title:
            return None

        return self._build_article(
            url=article_url,
            title=title,
            source="HackerNews",
            metadata={
                "score": item.get("score", 0),
                "by": item.get("by", ""),
                "descendants": item.get("descendants", 0),
                "hn_id": item_id,
                "time": item.get("time", 0),
            },
        )
