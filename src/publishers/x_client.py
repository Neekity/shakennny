"""Twitter/X API client for posting threads.

Uses tweepy library to interact with Twitter/X API v2.
"""

import time
from typing import Optional

import tweepy

from src.config.secrets import get_twitter_keys
from src.utils.logger import get_logger
from src.utils.retry import with_retry

logger = get_logger()


class XClient:
    """Twitter/X API client for posting threads."""

    def __init__(self) -> None:
        """Initialize Twitter/X client with API credentials.

        Raises:
            ValueError: If Twitter API credentials are not configured.
        """
        keys = get_twitter_keys()

        # Initialize tweepy client with OAuth 1.0a User Context
        self.client = tweepy.Client(
            consumer_key=keys.api_key,
            consumer_secret=keys.api_secret,
            access_token=keys.access_token,
            access_token_secret=keys.access_token_secret,
            bearer_token=keys.bearer_token,
            wait_on_rate_limit=True
        )

        logger.info("Twitter/X client initialized successfully")

    @with_retry(
        max_attempts=3,
        min_wait=2.0,
        max_wait=30.0,
        exception_types=(tweepy.TweepyException, ConnectionError, TimeoutError)
    )
    def post_thread(self, tweets: list[str]) -> str:
        """Post a thread of tweets.

        Args:
            tweets: List of tweet strings to post as a thread.

        Returns:
            Thread ID (ID of the first tweet).

        Raises:
            tweepy.TweepyException: If Twitter API call fails.
            ValueError: If tweets list is empty.
        """
        if not tweets:
            raise ValueError("Cannot post empty thread")

        logger.info(f"Posting thread with {len(tweets)} tweets")

        thread_id: Optional[str] = None
        previous_tweet_id: Optional[str] = None

        for i, tweet_text in enumerate(tweets, start=1):
            try:
                # Post tweet (reply to previous if not first tweet)
                response = self.client.create_tweet(
                    text=tweet_text,
                    in_reply_to_tweet_id=previous_tweet_id
                )

                tweet_id = response.data["id"]
                logger.info(f"Posted tweet {i}/{len(tweets)}: {tweet_id}")

                # Store first tweet ID as thread ID
                if i == 1:
                    thread_id = tweet_id

                # Update previous tweet ID for next iteration
                previous_tweet_id = tweet_id

                # Rate limiting: wait between tweets to avoid hitting limits
                if i < len(tweets):
                    time.sleep(1.5)

            except tweepy.TweepyException as e:
                logger.error(f"Failed to post tweet {i}/{len(tweets)}: {e}")
                raise

        if not thread_id:
            raise RuntimeError("Thread ID not set after posting")

        logger.info(f"Thread posted successfully. Thread ID: {thread_id}")
        return thread_id

    def verify_credentials(self) -> bool:
        """Verify Twitter API credentials are valid.

        Returns:
            True if credentials are valid, False otherwise.
        """
        try:
            user = self.client.get_me()
            if user and user.data:
                logger.info(f"Credentials verified for user: @{user.data.username}")
                return True
            return False
        except tweepy.TweepyException as e:
            logger.error(f"Failed to verify credentials: {e}")
            return False
