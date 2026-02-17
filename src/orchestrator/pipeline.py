"""Orchestration pipeline for tech news curation system.

Coordinates the entire workflow from fetching articles to posting threads.
"""

import asyncio
from dataclasses import dataclass
from typing import Any

from src.config.config import get_config
from src.fetchers import (
    ArticleDict,
    DevToFetcher,
    HackerNewsFetcher,
    RedditFetcher,
    RSSFetcher,
)
from src.processors import ContentEnricher, Deduplicator, normalize_article
from src.publishers import ContentSelector, ThreadGenerator, XClient
from src.scoring import ArticleScorer
from src.storage.models import Article
from src.storage.repositories import ArticleRepository
from src.utils.logger import get_logger

logger = get_logger()


@dataclass(frozen=True)
class PipelineResult:
    """Immutable result of pipeline execution.

    Attributes:
        articles_fetched: Total number of articles fetched from all sources.
        articles_unique: Number of unique articles after deduplication.
        articles_scored: Number of articles successfully scored.
        articles_selected: Number of articles selected for publishing.
        thread_posted: Whether thread was successfully posted.
        thread_id: Twitter/X thread ID if posted.
        error: Error message if pipeline failed.
    """

    articles_fetched: int
    articles_unique: int
    articles_scored: int
    articles_selected: int
    thread_posted: bool
    thread_id: str | None = None
    error: str | None = None


class CurationPipeline:
    """Orchestrates the entire tech news curation pipeline.

    Pipeline stages:
        1. Fetch articles from all enabled sources (parallel)
        2. Normalize articles to standard format
        3. Deduplicate articles
        4. Enrich articles with full content
        5. Score articles using AI
        6. Select top articles
        7. Generate thread
        8. Post to X/Twitter
    """

    def __init__(self, db_path: str | None = None) -> None:
        """Initialize pipeline with all components.

        Args:
            db_path: Optional database path override.
        """
        self.config = get_config()
        self.repository = ArticleRepository(db_path=db_path)

        # Initialize fetchers
        self.fetchers = self._initialize_fetchers()

        # Initialize processors
        self.deduplicator = Deduplicator(repository=self.repository)
        self.enricher = ContentEnricher()

        # Initialize scorer
        self.scorer = ArticleScorer(db_path=db_path)

        # Initialize publishers
        self.selector = ContentSelector()
        self.thread_generator = ThreadGenerator()
        self.x_client = XClient()

        logger.info("CurationPipeline initialized successfully")

    def _initialize_fetchers(self) -> dict[str, Any]:
        """Initialize all enabled fetchers based on configuration.

        Returns:
            Dictionary mapping source names to fetcher instances.
        """
        fetchers = {}

        # HackerNews fetcher
        if self.config.sources.get("hackernews", {}).enabled:
            fetchers["hackernews"] = HackerNewsFetcher()
            logger.info("Initialized HackerNews fetcher")

        # Dev.to fetcher
        if self.config.sources.get("devto", {}).enabled:
            fetchers["devto"] = DevToFetcher()
            logger.info("Initialized Dev.to fetcher")

        # Reddit fetcher
        if self.config.sources.get("reddit", {}).enabled:
            fetchers["reddit"] = RedditFetcher()
            logger.info("Initialized Reddit fetcher")

        # RSS fetcher
        if self.config.sources.get("rss", {}).enabled:
            fetchers["rss"] = RSSFetcher()
            logger.info("Initialized RSS fetcher")

        if not fetchers:
            logger.warning("No fetchers enabled in configuration")

        return fetchers

    async def run(self) -> PipelineResult:
        """Execute the complete curation pipeline.

        Returns:
            PipelineResult with execution summary and statistics.
        """
        try:
            logger.info("=" * 60)
            logger.info("Starting curation pipeline")
            logger.info("=" * 60)

            # Stage 1: Fetch articles from all sources (parallel)
            raw_articles = await self._fetch_articles()
            if not raw_articles:
                logger.warning("No articles fetched from any source")
                return PipelineResult(
                    articles_fetched=0,
                    articles_unique=0,
                    articles_scored=0,
                    articles_selected=0,
                    thread_posted=False,
                    error="No articles fetched",
                )

            # Stage 2: Normalize articles
            normalized_articles = self._normalize_articles(raw_articles)

            # Stage 3: Deduplicate articles
            unique_articles = self.deduplicator.deduplicate(normalized_articles)
            if not unique_articles:
                logger.warning("No unique articles after deduplication")
                return PipelineResult(
                    articles_fetched=len(raw_articles),
                    articles_unique=0,
                    articles_scored=0,
                    articles_selected=0,
                    thread_posted=False,
                    error="No unique articles",
                )

            # Stage 4: Enrich articles with full content (parallel)
            enriched_articles = await self._enrich_articles(unique_articles)

            # Stage 5: Score articles using AI
            scored_articles = await self.scorer.score_articles(enriched_articles)

            # Stage 6: Select top articles
            selected_articles = self.selector.select_top_articles(scored_articles)
            if not selected_articles:
                logger.warning("No articles selected for publishing")
                return PipelineResult(
                    articles_fetched=len(raw_articles),
                    articles_unique=len(unique_articles),
                    articles_scored=len(scored_articles),
                    articles_selected=0,
                    thread_posted=False,
                    error="No articles met selection criteria",
                )

            # Stage 7: Generate thread
            thread_tweets = self.thread_generator.generate_thread(selected_articles)

            # Stage 8: Post to X/Twitter
            thread_id = self.x_client.post_thread(thread_tweets)

            logger.info("=" * 60)
            logger.info("Pipeline completed successfully")
            logger.info(f"Thread posted: https://twitter.com/i/web/status/{thread_id}")
            logger.info("=" * 60)

            return PipelineResult(
                articles_fetched=len(raw_articles),
                articles_unique=len(unique_articles),
                articles_scored=len(scored_articles),
                articles_selected=len(selected_articles),
                thread_posted=True,
                thread_id=thread_id,
            )

        except Exception as e:
            logger.error(f"Pipeline failed with error: {e}", exc_info=True)
            return PipelineResult(
                articles_fetched=0,
                articles_unique=0,
                articles_scored=0,
                articles_selected=0,
                thread_posted=False,
                error=str(e),
            )

    async def _fetch_articles(self) -> list[ArticleDict]:
        """Fetch articles from all enabled sources in parallel.

        Returns:
            List of raw article dictionaries from all sources.
        """
        logger.info("Stage 1: Fetching articles from all sources")

        if not self.fetchers:
            logger.warning("No fetchers available")
            return []

        # Fetch from all sources in parallel
        fetch_tasks = [
            self._fetch_from_source(name, fetcher)
            for name, fetcher in self.fetchers.items()
        ]

        results = await asyncio.gather(*fetch_tasks, return_exceptions=True)

        # Collect all articles
        all_articles: list[ArticleDict] = []
        for source_name, result in zip(self.fetchers.keys(), results):
            if isinstance(result, Exception):
                logger.error(f"Failed to fetch from {source_name}: {result}")
            elif isinstance(result, list):
                all_articles.extend(result)
                logger.info(f"Fetched {len(result)} articles from {source_name}")

        logger.info(f"Total articles fetched: {len(all_articles)}")
        return all_articles

    async def _fetch_from_source(
        self, source_name: str, fetcher: Any
    ) -> list[ArticleDict]:
        """Fetch articles from a single source with error handling.

        Args:
            source_name: Name of the source.
            fetcher: Fetcher instance.

        Returns:
            List of article dictionaries, empty list on error.
        """
        try:
            articles = await fetcher.fetch()
            return articles
        except Exception as e:
            logger.error(f"Error fetching from {source_name}: {e}")
            return []

    def _normalize_articles(self, raw_articles: list[ArticleDict]) -> list[Article]:
        """Normalize raw article dictionaries to Article objects.

        Args:
            raw_articles: List of raw article dictionaries.

        Returns:
            List of normalized Article objects.
        """
        logger.info("Stage 2: Normalizing articles")

        normalized: list[Article] = []
        for raw_article in raw_articles:
            try:
                article = normalize_article(raw_article)
                normalized.append(article)
            except Exception as e:
                logger.error(
                    f"Failed to normalize article {raw_article.get('url', 'unknown')}: {e}"
                )

        logger.info(f"Normalized {len(normalized)}/{len(raw_articles)} articles")
        return normalized

    async def _enrich_articles(self, articles: list[Article]) -> list[Article]:
        """Enrich articles with full content in parallel.

        Args:
            articles: List of articles to enrich.

        Returns:
            List of enriched articles.
        """
        logger.info("Stage 4: Enriching articles with full content")

        # Enrich all articles in parallel
        enrich_tasks = [self.enricher.enrich(article) for article in articles]
        enriched_articles = await asyncio.gather(*enrich_tasks, return_exceptions=True)

        # Process results
        result: list[Article] = []
        for article, enriched in zip(articles, enriched_articles):
            if isinstance(enriched, Exception):
                logger.error(f"Failed to enrich article {article.url}: {enriched}")
                result.append(article)  # Use original article
            else:
                result.append(enriched)

        logger.info(f"Enriched {len(result)} articles")
        return result

