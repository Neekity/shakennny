"""Abstract base class for all content fetchers.

Provides rate limiting, error handling, and logging infrastructure
that concrete fetcher implementations inherit.
"""

from abc import ABC, abstractmethod
from typing import Any

import httpx

from src.config.config import SourceConfig, get_config
from src.utils import RateLimiter, get_logger, with_retry

logger = get_logger()

# Standard article dict type alias
ArticleDict = dict[str, Any]


class BaseFetcher(ABC):
    """Abstract base fetcher with rate limiting and error handling.

    All concrete fetchers must implement the fetch() method.
    Provides shared HTTP client, rate limiter, and retry logic.

    Attributes:
        source_name: Identifier for this source (e.g. "hackernews").
        config: Source-specific configuration from config.yaml.
        rate_limiter: Token-bucket rate limiter for API calls.
    """

    def __init__(self, source_name: str, requests_per_second: float = 5.0) -> None:
        """Initialize base fetcher.

        Args:
            source_name: Key in config.yaml sources section.
            requests_per_second: Rate limit for outbound HTTP requests.
        """
        self.source_name = source_name
        self.config: SourceConfig = self._load_config(source_name)
        self.rate_limiter = RateLimiter(rate=requests_per_second)

    @staticmethod
    def _load_config(source_name: str) -> SourceConfig:
        """Load source config, falling back to defaults if missing."""
        app_config = get_config()
        return app_config.sources.get(source_name, SourceConfig())

    @abstractmethod
    async def fetch(self) -> list[ArticleDict]:
        """Fetch articles from the source.

        Returns:
            List of article dicts with keys:
                - url (str): Article URL
                - title (str): Article title
                - source (str): Source identifier
                - content (str | None): Article body text
                - metadata (dict): Extra source-specific data
        """

    async def _get_json(self, client: httpx.AsyncClient, url: str) -> Any:
        """Rate-limited HTTP GET returning parsed JSON.

        Args:
            client: httpx async client instance.
            url: URL to fetch.

        Returns:
            Parsed JSON response.

        Raises:
            httpx.HTTPStatusError: On non-2xx responses.
        """
        await self.rate_limiter.wait()
        response = await client.get(url)
        response.raise_for_status()
        return response.json()

    @with_retry(max_attempts=3, exception_types=(httpx.HTTPError,))
    async def _safe_get_json(self, client: httpx.AsyncClient, url: str) -> Any:
        """Rate-limited HTTP GET with automatic retry on failure.

        Args:
            client: httpx async client instance.
            url: URL to fetch.

        Returns:
            Parsed JSON response, or None on persistent failure.
        """
        return await self._get_json(client, url)

    def _build_article(
        self,
        url: str,
        title: str,
        source: str,
        content: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> ArticleDict:
        """Build a standardized article dict.

        Args:
            url: Article URL.
            title: Article title.
            source: Source identifier string.
            content: Optional article body text.
            metadata: Optional extra data.

        Returns:
            Standardized article dictionary.
        """
        return {
            "url": url,
            "title": title,
            "source": source,
            "content": content,
            "metadata": metadata or {},
        }
