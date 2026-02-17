"""Fetcher modules for tech news curation system.

Provides fetchers for HackerNews, Dev.to, Reddit, and RSS feeds.
"""

from .base import ArticleDict, BaseFetcher
from .devto import DevToFetcher
from .hackernews import HackerNewsFetcher
from .reddit import RedditFetcher
from .rss import RSSFetcher

__all__ = [
    "ArticleDict",
    "BaseFetcher",
    "DevToFetcher",
    "HackerNewsFetcher",
    "RedditFetcher",
    "RSSFetcher",
]
