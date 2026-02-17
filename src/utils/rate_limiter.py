"""Rate limiter using token bucket algorithm."""

import asyncio
import time
from threading import Lock
from typing import Optional


class RateLimiter:
    """
    Thread-safe rate limiter using token bucket algorithm.

    Attributes:
        rate: Maximum requests per second
        capacity: Maximum tokens in bucket
    """

    def __init__(self, rate: float, capacity: Optional[int] = None) -> None:
        """
        Initialize rate limiter.

        Args:
            rate: Requests per second allowed
            capacity: Maximum burst size (defaults to rate)
        """
        self.rate = rate
        self.capacity = capacity or int(rate)
        self._tokens = float(self.capacity)
        self._last_update = time.monotonic()
        self._lock = Lock()

    def _refill(self) -> None:
        """Refill tokens based on elapsed time."""
        now = time.monotonic()
        elapsed = now - self._last_update
        self._tokens = min(
            self.capacity,
            self._tokens + elapsed * self.rate
        )
        self._last_update = now

    async def wait(self) -> None:
        """
        Wait until a token is available.

        This method will block until rate limit allows the request.
        """
        while True:
            with self._lock:
                self._refill()
                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return

                # Calculate wait time
                wait_time = (1.0 - self._tokens) / self.rate

            await asyncio.sleep(wait_time)

    def try_acquire(self) -> bool:
        """
        Try to acquire a token without waiting.

        Returns:
            True if token acquired, False otherwise
        """
        with self._lock:
            self._refill()
            if self._tokens >= 1.0:
                self._tokens -= 1.0
                return True
            return False
