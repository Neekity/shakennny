"""Article scorer using Claude API.

Handles batch scoring of articles with database caching and progress tracking.
"""

import asyncio
from dataclasses import replace
from datetime import datetime, timedelta
from typing import Any

from src.config.config import get_config
from src.scoring.claude_client import ClaudeClient
from src.storage.models import Article
from src.storage.repositories import ArticleRepository
from src.utils.logger import get_logger

logger = get_logger()


class ArticleScorer:
    """Scores articles using Claude API with caching and batch processing.

    Attributes:
        client: Claude API client
        repository: Article repository for database access
        batch_size: Number of articles to process in parallel
        cache_days: Number of days to cache scores
    """

    def __init__(
        self,
        model: str | None = None,
        batch_size: int | None = None,
        cache_days: int | None = None,
        db_path: str | None = None,
    ) -> None:
        """Initialize article scorer.

        Args:
            model: Claude model to use (defaults to config).
            batch_size: Batch size for parallel processing (defaults to config).
            cache_days: Days to cache scores (defaults to config).
            db_path: Database path (defaults to config).
        """
        config = get_config()

        self.client = ClaudeClient(model=model or config.scoring.model)
        self.repository = ArticleRepository(db_path=db_path)
        self.batch_size = batch_size or config.scoring.batch_size
        self.cache_days = cache_days or config.scoring.cache_days
        self.scoring_prompt = config.prompts.scoring_prompt

        logger.info(
            f"Initialized ArticleScorer (batch_size={self.batch_size}, "
            f"cache_days={self.cache_days})"
        )

    async def score_articles(self, articles: list[Article]) -> list[Article]:
        """Score a list of articles with caching and batch processing.

        Args:
            articles: List of articles to score.

        Returns:
            List of new Article instances with scores populated.
            Articles are returned in the same order as input.
        """
        if not articles:
            logger.info("No articles to score")
            return []

        logger.info(f"Starting to score {len(articles)} articles")

        # Filter out already scored articles (cache check)
        articles_to_score = self._filter_cached_articles(articles)

        if not articles_to_score:
            logger.info("All articles already scored (cache hit)")
            return articles

        logger.info(
            f"Scoring {len(articles_to_score)} articles "
            f"({len(articles) - len(articles_to_score)} cached)"
        )

        # Process articles in batches
        scored_articles = []
        for i in range(0, len(articles_to_score), self.batch_size):
            batch = articles_to_score[i : i + self.batch_size]
            batch_num = i // self.batch_size + 1
            total_batches = (len(articles_to_score) + self.batch_size - 1) // self.batch_size

            logger.info(
                f"Processing batch {batch_num}/{total_batches} "
                f"({len(batch)} articles)"
            )

            # Score batch in parallel
            batch_results = await asyncio.gather(
                *[self._score_single_article(article) for article in batch],
                return_exceptions=True,
            )

            # Process results
            for article, result in zip(batch, batch_results):
                if isinstance(result, Exception):
                    logger.error(f"Failed to score article {article.title}: {result}")
                    scored_articles.append(article)
                else:
                    scored_articles.append(result)

        # Log summary
        usage_stats = self.client.get_usage_stats()
        logger.info(
            f"Scoring complete: {len(scored_articles)} articles processed, "
            f"{usage_stats['total_tokens']} tokens used, "
            f"${usage_stats['total_cost']:.4f} cost"
        )

        # Return all articles (cached + newly scored) in original order
        return self._merge_results(articles, scored_articles)

    def _filter_cached_articles(self, articles: list[Article]) -> list[Article]:
        """Filter out articles that are already scored and cached.

        Args:
            articles: List of articles to check.

        Returns:
            List of articles that need scoring.
        """
        if self.cache_days <= 0:
            return articles

        cutoff_date = datetime.now() - timedelta(days=self.cache_days)
        articles_to_score = []

        for article in articles:
            # Check if article has scores and was scored recently
            if (
                article.scored_at
                and article.scored_at > cutoff_date
                and article.total_score is not None
            ):
                logger.debug(f"Cache hit for article: {article.title}")
                continue

            articles_to_score.append(article)

        return articles_to_score

    async def _score_single_article(self, article: Article) -> Article:
        """Score a single article and save to database.

        Args:
            article: Article to score.

        Returns:
            New Article instance with scores populated.

        Raises:
            Exception: If scoring or database save fails.
        """
        try:
            # Call Claude API
            scores = await self.client.score_article(article, self.scoring_prompt)

            # Create new article with scores (immutable pattern)
            scored_article = replace(
                article,
                quality_score=scores["quality_score"],
                relevance_score=scores["relevance_score"],
                educational_score=scores["educational_score"],
                practical_score=scores["practical_score"],
                total_score=scores["total_score"],
                ai_summary=scores["summary"],
                ai_reasoning=scores["reasoning"],
                status="scored",
                scored_at=datetime.now(),
            )

            # Save to database
            if article.id:
                # Update existing article
                saved_article = self.repository.update(scored_article)
            else:
                # Create new article
                saved_article = self.repository.create(scored_article)

            logger.info(
                f"Scored and saved article: {article.title} "
                f"(score: {scores['total_score']}/100)"
            )

            return saved_article

        except Exception as e:
            logger.error(f"Error scoring article {article.title}: {e}")
            raise

    def _merge_results(
        self, original_articles: list[Article], scored_articles: list[Article]
    ) -> list[Article]:
        """Merge scored articles back with cached articles in original order.

        Args:
            original_articles: Original list of articles.
            scored_articles: List of newly scored articles.

        Returns:
            Complete list with all articles in original order.
        """
        # Create lookup by URL for scored articles
        scored_by_url = {article.url: article for article in scored_articles}

        # Build result maintaining original order
        result = []
        for article in original_articles:
            if article.url in scored_by_url:
                result.append(scored_by_url[article.url])
            else:
                # Article was cached, fetch from database
                cached = self.repository.find_by_url(article.url)
                result.append(cached if cached else article)

        return result
