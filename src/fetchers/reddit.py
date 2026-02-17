"""Reddit fetcher implementation.

Fetches posts from configured subreddits using PRAW (Python Reddit API Wrapper),
filters by minimum upvotes, and returns standardized article dicts.
"""

import asyncio
from typing import Any

from src.config.secrets import get_reddit_keys
from src.utils import get_logger

from .base import ArticleDict, BaseFetcher

logger = get_logger()


class RedditFetcher(BaseFetcher):
    """Fetch top posts from Reddit subreddits.

    Uses PRAW for authenticated Reddit API access.
    Runs synchronous PRAW calls in a thread executor to stay async.
    """

    def __init__(self) -> None:
        """Initialize with Reddit-specific config."""
        super().__init__(source_name="reddit", requests_per_second=2.0)

    async def fetch(self) -> list[ArticleDict]:
        """Fetch Reddit posts filtered by minimum upvotes.

        Returns:
            List of article dicts from Reddit.
        """
        if not self.config.enabled:
            logger.info("Reddit source is disabled, skipping")
            return []

        subreddits = self.config.subreddits or []
        if not subreddits:
            logger.warning("Reddit: no subreddits configured")
            return []

        min_upvotes = self.config.min_upvotes or 0
        max_items = self.config.max_items

        logger.info(
            f"Fetching Reddit posts (subreddits={subreddits}, "
            f"min_upvotes={min_upvotes}, max_items={max_items})"
        )

        # PRAW is synchronous; run in executor
        loop = asyncio.get_event_loop()
        articles = await loop.run_in_executor(
            None, self._fetch_sync, subreddits, min_upvotes, max_items
        )

        logger.info(f"Reddit: fetched {len(articles)} articles")
        return articles

    def _fetch_sync(
        self,
        subreddits: list[str],
        min_upvotes: int,
        max_items: int,
    ) -> list[ArticleDict]:
        """Synchronous fetch using PRAW.

        Args:
            subreddits: List of subreddit names.
            min_upvotes: Minimum upvote threshold.
            max_items: Max posts per subreddit.

        Returns:
            List of article dicts.
        """
        try:
            import praw
        except ImportError:
            logger.error("PRAW not installed. Run: pip install praw")
            return []

        try:
            keys = get_reddit_keys()
        except ValueError as exc:
            logger.error(f"Reddit credentials not configured: {exc}")
            return []

        reddit = praw.Reddit(
            client_id=keys.client_id,
            client_secret=keys.client_secret,
            user_agent=keys.user_agent,
        )

        articles: list[ArticleDict] = []

        for sub_name in subreddits:
            try:
                sub_articles = self._fetch_subreddit(
                    reddit, sub_name, min_upvotes, max_items
                )
                articles.extend(sub_articles)
            except Exception as exc:
                logger.error(f"Failed to fetch r/{sub_name}: {exc}")

        return articles

    def _fetch_subreddit(
        self,
        reddit: Any,
        sub_name: str,
        min_upvotes: int,
        max_items: int,
    ) -> list[ArticleDict]:
        """Fetch posts from a single subreddit.

        Args:
            reddit: Authenticated PRAW Reddit instance.
            sub_name: Subreddit name (without r/ prefix).
            min_upvotes: Minimum upvote threshold.
            max_items: Max posts to fetch.

        Returns:
            Filtered list of article dicts.
        """
        subreddit = reddit.subreddit(sub_name)
        articles: list[ArticleDict] = []

        for post in subreddit.hot(limit=max_items):
            if post.stickied:
                continue
            if post.score < min_upvotes:
                continue

            url = post.url
            title = post.title
            if not url or not title:
                continue

            # Use selftext as content for text posts
            content = post.selftext if post.is_self else None

            articles.append(
                self._build_article(
                    url=url,
                    title=title,
                    source=f"Reddit/{sub_name}",
                    content=content,
                    metadata={
                        "score": post.score,
                        "num_comments": post.num_comments,
                        "author": str(post.author) if post.author else "",
                        "created_utc": post.created_utc,
                        "subreddit": sub_name,
                        "is_self": post.is_self,
                        "permalink": f"https://reddit.com{post.permalink}",
                    },
                )
            )

        logger.debug(f"Reddit r/{sub_name}: got {len(articles)} posts")
        return articles
