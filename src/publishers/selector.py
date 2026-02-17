"""Content selector for choosing top articles to publish.

Selects articles based on score, diversity, and configured limits.
"""

from collections import defaultdict

from src.config.config import get_config
from src.storage.models import Article
from src.utils.logger import get_logger

logger = get_logger()


class ContentSelector:
    """Selects top articles for publishing with diversity filters."""

    def __init__(self) -> None:
        """Initialize content selector with configuration."""
        config = get_config()
        self.top_n = config.publishing.top_n
        self.max_per_source = config.publishing.max_per_source
        self.min_score = config.scoring.min_score

    def select_top_articles(self, articles: list[Article]) -> list[Article]:
        """Select top N articles with diversity filters.

        Args:
            articles: List of scored articles to select from.

        Returns:
            List of selected articles sorted by score (highest first).

        Selection criteria:
            - Only articles with score >= min_score
            - Maximum of max_per_source articles per source
            - Top top_n articles overall
        """
        if not articles:
            logger.info("No articles to select from")
            return []

        # Filter by minimum score
        filtered = [
            article for article in articles
            if article.total_score is not None and article.total_score >= self.min_score
        ]

        if not filtered:
            logger.warning(
                f"No articles meet minimum score threshold of {self.min_score}"
            )
            return []

        # Sort by score (highest first)
        sorted_articles = sorted(
            filtered,
            key=lambda a: a.total_score or 0,
            reverse=True
        )

        # Apply diversity filters
        selected: list[Article] = []
        source_counts: dict[str, int] = defaultdict(int)

        for article in sorted_articles:
            # Stop if we have enough articles
            if len(selected) >= self.top_n:
                break

            # Check source diversity limit
            if source_counts[article.source] >= self.max_per_source:
                logger.debug(
                    f"Skipping article from {article.source} - "
                    f"max per source ({self.max_per_source}) reached"
                )
                continue

            # Add article and update counts
            selected.append(article)
            source_counts[article.source] += 1

        logger.info(
            f"Selected {len(selected)} articles from {len(source_counts)} sources"
        )

        return selected
