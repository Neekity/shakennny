"""Claude API client for article scoring.

Handles communication with Anthropic's Claude API including rate limiting,
retry logic, and cost tracking.
"""

import json
from typing import Any

from anthropic import Anthropic, APIError, RateLimitError

from src.config.secrets import get_anthropic_key, get_anthropic_url
from src.storage.models import Article
from src.utils.logger import get_logger
from src.utils.rate_limiter import RateLimiter
from src.utils.retry import with_retry

logger = get_logger()


class ClaudeClient:
    """Client for interacting with Claude API.

    Attributes:
        model: Claude model identifier
        rate_limiter: Rate limiter for API calls
        total_input_tokens: Total input tokens used
        total_output_tokens: Total output tokens used
    """

    def __init__(self, model: str = "claude-3-5-sonnet-20241022") -> None:
        """Initialize Claude client.

        Args:
            model: Claude model to use for scoring.

        Raises:
            ValueError: If ANTHROPIC_API_KEY is not set.
        """
        self.model = model

        # Get API key and optional custom URL
        api_key = get_anthropic_key()
        api_url = get_anthropic_url()

        # Initialize client with custom URL if provided
        if api_url:
            self.client = Anthropic(api_key=api_key, base_url=api_url)
            logger.info(f"Initialized ClaudeClient with model {model} and custom URL {api_url}")
        else:
            self.client = Anthropic(api_key=api_key)
            logger.info(f"Initialized ClaudeClient with model {model}")

        # Anthropic rate limit: 50 requests per minute for tier 1
        self.rate_limiter = RateLimiter(rate=50.0 / 60.0, capacity=10)
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    @with_retry(
        max_attempts=3,
        min_wait=1.0,
        max_wait=10.0,
        exception_types=(APIError, RateLimitError),
    )
    async def score_article(self, article: Article, prompt: str) -> dict[str, Any]:
        """Score an article using Claude API.

        Args:
            article: Article to score.
            prompt: Scoring prompt template.

        Returns:
            Dictionary with scores and reasoning:
                - quality_score: int (0-25)
                - relevance_score: int (0-25)
                - educational_score: int (0-25)
                - practical_score: int (0-25)
                - total_score: int (0-100)
                - summary: str
                - reasoning: str

        Raises:
            APIError: If API call fails after retries.
            ValueError: If response cannot be parsed.
        """
        await self.rate_limiter.wait()

        # Format prompt with article data
        formatted_prompt = prompt.format(
            title=article.title,
            url=article.url,
            source=article.source,
            content=article.content or "No content available",
        )

        logger.info(f"Scoring article: {article.title}")

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": formatted_prompt}],
            )

            # Track token usage
            self.total_input_tokens += response.usage.input_tokens
            self.total_output_tokens += response.usage.output_tokens

            # Extract text content
            content_text = response.content[0].text

            # Parse JSON response
            result = self._parse_response(content_text)

            # Log cost
            cost = self._calculate_cost(
                response.usage.input_tokens, response.usage.output_tokens
            )
            logger.info(
                f"Scored article {article.title}: {result['total_score']}/100 "
                f"(tokens: {response.usage.input_tokens}+{response.usage.output_tokens}, "
                f"cost: ${cost:.4f})"
            )

            return result

        except APIError as e:
            logger.error(f"API error scoring article {article.title}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error scoring article {article.title}: {e}")
            raise

    def _parse_response(self, content: str) -> dict[str, Any]:
        """Parse JSON response from Claude.

        Args:
            content: Response text from Claude.

        Returns:
            Parsed scoring data.

        Raises:
            ValueError: If response cannot be parsed or is invalid.
        """
        try:
            # Try to extract JSON from markdown code blocks if present
            if "```json" in content:
                start = content.find("```json") + 7
                end = content.find("```", start)
                content = content[start:end].strip()
            elif "```" in content:
                start = content.find("```") + 3
                end = content.find("```", start)
                content = content[start:end].strip()

            data = json.loads(content)

            # Validate required fields
            required_fields = [
                "quality_score",
                "relevance_score",
                "educational_score",
                "practical_score",
                "total_score",
                "summary",
                "reasoning",
            ]
            for field in required_fields:
                if field not in data:
                    raise ValueError(f"Missing required field: {field}")

            # Validate score ranges
            for score_field in [
                "quality_score",
                "relevance_score",
                "educational_score",
                "practical_score",
            ]:
                score = data[score_field]
                if not isinstance(score, int) or score < 0 or score > 25:
                    raise ValueError(f"{score_field} must be between 0 and 25")

            total = data["total_score"]
            if not isinstance(total, int) or total < 0 or total > 100:
                raise ValueError("total_score must be between 0 and 100")

            return data

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {content}")
            raise ValueError(f"Invalid JSON response: {e}") from e
        except Exception as e:
            logger.error(f"Failed to validate response: {e}")
            raise

    def _calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate API call cost.

        Args:
            input_tokens: Number of input tokens.
            output_tokens: Number of output tokens.

        Returns:
            Cost in USD.
        """
        # Claude 3.5 Sonnet pricing (as of 2024)
        # $3 per million input tokens, $15 per million output tokens
        input_cost = (input_tokens / 1_000_000) * 3.0
        output_cost = (output_tokens / 1_000_000) * 15.0
        return input_cost + output_cost

    def get_total_cost(self) -> float:
        """Get total cost of all API calls.

        Returns:
            Total cost in USD.
        """
        return self._calculate_cost(self.total_input_tokens, self.total_output_tokens)

    def get_usage_stats(self) -> dict[str, Any]:
        """Get usage statistics.

        Returns:
            Dictionary with token usage and cost information.
        """
        return {
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "total_cost": self.get_total_cost(),
        }
