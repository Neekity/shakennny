"""Secrets management for tech news curation system.

Loads secrets from environment variables with validation.
"""

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv


@dataclass(frozen=True)
class TwitterKeys:
    """Twitter API credentials."""

    api_key: str
    api_secret: str
    access_token: str
    access_token_secret: str
    bearer_token: str


@dataclass(frozen=True)
class RedditKeys:
    """Reddit API credentials."""

    client_id: str
    client_secret: str
    user_agent: str


def _get_required_env(key: str) -> str:
    """Get required environment variable or raise clear error.

    Args:
        key: Environment variable name.

    Returns:
        Environment variable value.

    Raises:
        ValueError: If environment variable is not set.
    """
    value = os.getenv(key)
    if not value:
        raise ValueError(
            f"Required environment variable '{key}' is not set. "
            f"Please add it to your .env file or set it in your environment."
        )
    return value


@lru_cache(maxsize=1)
def _load_env() -> None:
    """Load environment variables from .env file (cached)."""
    load_dotenv()


def get_anthropic_key() -> str:
    """Get Anthropic API key from environment.

    Returns:
        Anthropic API key.

    Raises:
        ValueError: If ANTHROPIC_API_KEY is not set.
    """
    _load_env()
    return _get_required_env("ANTHROPIC_API_KEY")


def get_anthropic_url() -> str | None:
    """Get Anthropic API URL from environment (optional).

    Returns:
        Anthropic API URL if set, None otherwise.
    """
    _load_env()
    return os.getenv("ANTHROPIC_API_URL")


def get_twitter_keys() -> TwitterKeys:
    """Get Twitter API credentials from environment.

    Returns:
        TwitterKeys object with all credentials.

    Raises:
        ValueError: If any required Twitter credentials are missing.
    """
    _load_env()
    return TwitterKeys(
        api_key=_get_required_env("TWITTER_API_KEY"),
        api_secret=_get_required_env("TWITTER_API_SECRET"),
        access_token=_get_required_env("TWITTER_ACCESS_TOKEN"),
        access_token_secret=_get_required_env("TWITTER_ACCESS_TOKEN_SECRET"),
        bearer_token=_get_required_env("TWITTER_BEARER_TOKEN"),
    )


def get_reddit_keys() -> RedditKeys:
    """Get Reddit API credentials from environment.

    Returns:
        RedditKeys object with all credentials.

    Raises:
        ValueError: If any required Reddit credentials are missing.
    """
    _load_env()
    return RedditKeys(
        client_id=_get_required_env("REDDIT_CLIENT_ID"),
        client_secret=_get_required_env("REDDIT_CLIENT_SECRET"),
        user_agent=_get_required_env("REDDIT_USER_AGENT"),
    )
