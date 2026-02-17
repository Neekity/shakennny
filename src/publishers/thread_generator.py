"""Thread generator for creating Twitter/X threads from articles.

Generates formatted tweets with proper length constraints.
"""

from datetime import datetime

from src.config.config import get_config
from src.storage.models import Article
from src.utils.logger import get_logger
from src.utils.text import truncate_text

logger = get_logger()

# Twitter/X character limit
TWEET_MAX_LENGTH = 280


class ThreadGenerator:
    """Generates Twitter/X threads from selected articles."""

    def __init__(self) -> None:
        """Initialize thread generator with configuration."""
        config = get_config()
        self.intro_template = config.prompts.thread_intro_template
        self.article_template = config.prompts.article_tweet_template
        self.outro_template = config.prompts.thread_outro_template

    def generate_thread(self, articles: list[Article]) -> list[str]:
        """Generate a Twitter/X thread from articles.

        Args:
            articles: List of articles to include in thread (should be sorted by score).

        Returns:
            List of tweet strings, each under 280 characters.

        Thread structure:
            1. Intro tweet
            2. One tweet per article
            3. Outro tweet
        """
        if not articles:
            logger.warning("No articles provided for thread generation")
            return []

        tweets: list[str] = []

        # Generate intro tweet
        intro = self._generate_intro(articles)
        tweets.append(intro)

        # Generate article tweets
        for rank, article in enumerate(articles, start=1):
            article_tweet = self._generate_article_tweet(article, rank)
            tweets.append(article_tweet)

        # Generate outro tweet
        outro = self._generate_outro()
        tweets.append(outro)

        logger.info(f"Generated thread with {len(tweets)} tweets")
        return tweets

    def _generate_intro(self, articles: list[Article]) -> str:
        """Generate intro tweet for the thread.

        Args:
            articles: List of articles in the thread.

        Returns:
            Intro tweet string under 280 characters.
        """
        # Get unique sources
        sources = sorted(set(article.source for article in articles))
        sources_str = ", ".join(sources)

        # Format intro using template
        intro = self.intro_template.format(
            date=datetime.now().strftime("%Y-%m-%d"),
            count=len(articles),
            sources=sources_str
        )

        # Ensure it fits in a tweet
        if len(intro) > TWEET_MAX_LENGTH:
            intro = truncate_text(intro, TWEET_MAX_LENGTH)
            logger.warning(f"Intro tweet truncated to {TWEET_MAX_LENGTH} characters")

        return intro

    def _generate_article_tweet(self, article: Article, rank: int) -> str:
        """Generate tweet for a single article.

        Args:
            article: Article to generate tweet for.
            rank: Article rank in the thread (1-indexed).

        Returns:
            Article tweet string under 280 characters.
        """
        # Use AI summary if available, otherwise truncate title
        summary = article.ai_summary or article.title

        # Format tweet using template
        tweet = self.article_template.format(
            rank=rank,
            title=article.title,
            summary=summary,
            url=article.url,
            score=article.total_score or 0,
            source=article.source
        )

        # Ensure it fits in a tweet
        if len(tweet) > TWEET_MAX_LENGTH:
            # Try with shorter summary
            max_summary_length = len(summary) - (len(tweet) - TWEET_MAX_LENGTH) - 10
            if max_summary_length > 20:
                short_summary = truncate_text(summary, max_summary_length)
                tweet = self.article_template.format(
                    rank=rank,
                    title=article.title,
                    summary=short_summary,
                    url=article.url,
                    score=article.total_score or 0,
                    source=article.source
                )

            # If still too long, truncate the whole tweet
            if len(tweet) > TWEET_MAX_LENGTH:
                tweet = truncate_text(tweet, TWEET_MAX_LENGTH)
                logger.warning(
                    f"Article tweet for '{article.title}' truncated to "
                    f"{TWEET_MAX_LENGTH} characters"
                )

        return tweet

    def _generate_outro(self) -> str:
        """Generate outro tweet for the thread.

        Returns:
            Outro tweet string under 280 characters.
        """
        outro = self.outro_template

        # Ensure it fits in a tweet
        if len(outro) > TWEET_MAX_LENGTH:
            outro = truncate_text(outro, TWEET_MAX_LENGTH)
            logger.warning(f"Outro tweet truncated to {TWEET_MAX_LENGTH} characters")

        return outro
