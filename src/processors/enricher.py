"""Article content enrichment processor.

Fetches full article content from URLs and enriches article objects.
"""

import asyncio
from typing import Any

import httpx
import trafilatura

from src.storage.models import Article
from src.utils.logger import get_logger
from src.utils.text import content_hash, html_to_text

logger = get_logger(__name__)


class ContentEnricher:
    """Enriches articles by fetching full content from URLs."""

    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0,
    ):
        """Initialize content enricher.

        Args:
            timeout: HTTP request timeout in seconds.
            max_retries: Maximum number of retry attempts.
            retry_delay: Delay between retries in seconds.
        """
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay

    async def enrich(self, article: Article) -> Article:
        """Enrich article with full content from URL.

        Fetches the article URL, extracts main content using trafilatura,
        and returns a new Article object with enriched content.

        Args:
            article: Article to enrich.

        Returns:
            New Article object with enriched content.
            If fetch fails, returns original article unchanged.

        Example:
            >>> enricher = ContentEnricher()
            >>> article = Article(url="https://example.com", title="Test", source="test")
            >>> enriched = await enricher.enrich(article)
            >>> enriched.content  # Contains full article text
        """
        try:
            # Fetch HTML content with retry logic
            html_content = await self._fetch_with_retry(article.url)
            if not html_content:
                logger.warning(f"Failed to fetch content for: {article.url}")
                return article

            # Extract main content using trafilatura
            extracted = trafilatura.extract(
                html_content,
                include_comments=False,
                include_tables=True,
                no_fallback=False,
            )

            if not extracted:
                logger.warning(f"Failed to extract content from: {article.url}")
                return article

            # Convert to plain text and clean
            plain_text = html_to_text(extracted)

            if not plain_text or len(plain_text) < 100:
                logger.warning(f"Extracted content too short for: {article.url}")
                return article

            # Generate new content hash
            new_hash = content_hash(plain_text)

            logger.info(f"Enriched article: {article.title} ({len(plain_text)} chars)")

            # Return new immutable Article with enriched content
            return Article(
                id=article.id,
                url=article.url,
                title=article.title,
                source=article.source,
                content=plain_text,
                content_hash=new_hash,
                quality_score=article.quality_score,
                relevance_score=article.relevance_score,
                educational_score=article.educational_score,
                practical_score=article.practical_score,
                total_score=article.total_score,
                ai_summary=article.ai_summary,
                ai_reasoning=article.ai_reasoning,
                status=article.status,
                fetched_at=article.fetched_at,
                scored_at=article.scored_at,
                created_at=article.created_at,
                updated_at=article.updated_at,
            )

        except Exception as e:
            logger.error(f"Error enriching article {article.url}: {e}")
            return article

    async def _fetch_with_retry(self, url: str) -> str | None:
        """Fetch URL content with retry logic.

        Args:
            url: URL to fetch.

        Returns:
            HTML content as string, or None if all retries fail.
        """
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            for attempt in range(self.max_retries):
                try:
                    response = await client.get(url)
                    response.raise_for_status()
                    return response.text

                except httpx.HTTPStatusError as e:
                    logger.warning(
                        f"HTTP error {e.response.status_code} fetching {url} "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )
                    if e.response.status_code in (404, 403, 401):
                        # Don't retry on client errors
                        return None

                except (httpx.RequestError, httpx.TimeoutException) as e:
                    logger.warning(
                        f"Request error fetching {url}: {e} "
                        f"(attempt {attempt + 1}/{self.max_retries})"
                    )

                # Wait before retry (except on last attempt)
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay * (attempt + 1))

        return None
