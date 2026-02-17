"""Article deduplication processor.

Identifies and filters duplicate articles using multiple strategies.
"""

from src.config.config import get_config
from src.storage.models import Article
from src.storage.repositories import ArticleRepository
from src.utils.logger import get_logger
from src.utils.text import content_hash, normalize_url, text_similarity

logger = get_logger(__name__)


class Deduplicator:
    """Deduplicates articles using URL, title, and content matching."""

    def __init__(self, repository: ArticleRepository | None = None):
        """Initialize deduplicator.

        Args:
            repository: Article repository for database checks.
                       If None, creates a new instance.
        """
        self.repository = repository or ArticleRepository()
        self.config = get_config().deduplication

    def deduplicate(self, articles: list[Article]) -> list[Article]:
        """Remove duplicate articles from list.

        Checks for duplicates using:
        1. Exact URL match (normalized)
        2. Title similarity above threshold
        3. Content hash match

        Also queries database to check if article already exists.

        Args:
            articles: List of articles to deduplicate.

        Returns:
            List of unique articles only.

        Example:
            >>> dedup = Deduplicator()
            >>> articles = [article1, article2, article2]  # article2 is duplicate
            >>> unique = dedup.deduplicate(articles)
            >>> len(unique)
            2
        """
        if not articles:
            return []

        unique_articles: list[Article] = []
        seen_urls: set[str] = set()
        seen_hashes: set[str] = set()

        for article in articles:
            # Check if duplicate
            if self._is_duplicate(article, unique_articles, seen_urls, seen_hashes):
                logger.info(f"Duplicate detected: {article.title} ({article.url})")
                continue

            # Check database
            if self.config.url_match:
                normalized = normalize_url(article.url)
                if self.repository.exists_by_url(normalized):
                    logger.info(f"Article already in database: {article.title}")
                    continue

            # Add to unique list
            unique_articles.append(article)
            seen_urls.add(normalize_url(article.url))
            if article.content_hash:
                seen_hashes.add(article.content_hash)

        logger.info(f"Deduplicated {len(articles)} articles to {len(unique_articles)} unique")
        return unique_articles

    def _is_duplicate(
        self,
        article: Article,
        existing: list[Article],
        seen_urls: set[str],
        seen_hashes: set[str],
    ) -> bool:
        """Check if article is duplicate of existing articles.

        Args:
            article: Article to check.
            existing: List of existing unique articles.
            seen_urls: Set of normalized URLs already seen.
            seen_hashes: Set of content hashes already seen.

        Returns:
            True if duplicate, False otherwise.
        """
        # Check URL match
        if self.config.url_match:
            normalized = normalize_url(article.url)
            if normalized in seen_urls:
                return True

        # Check content hash match
        if self.config.content_hash and article.content_hash:
            if article.content_hash in seen_hashes:
                return True

        # Check title similarity
        threshold = self.config.title_similarity_threshold
        for existing_article in existing:
            similarity = text_similarity(article.title, existing_article.title)
            if similarity >= threshold:
                logger.debug(
                    f"Title similarity {similarity:.2f} >= {threshold:.2f}: "
                    f"'{article.title}' vs '{existing_article.title}'"
                )
                return True

        return False
