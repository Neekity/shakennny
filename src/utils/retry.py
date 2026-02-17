"""Retry decorator with exponential backoff."""

from functools import wraps
from typing import Any, Callable, Optional, Type, TypeVar

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
    before_sleep_log,
    after_log
)

from .logger import get_logger

logger = get_logger()

F = TypeVar('F', bound=Callable[..., Any])


def with_retry(
    max_attempts: int = 3,
    min_wait: float = 1.0,
    max_wait: float = 10.0,
    multiplier: float = 2.0,
    exception_types: Optional[tuple[Type[Exception], ...]] = None
) -> Callable[[F], F]:
    """
    Retry decorator with exponential backoff.

    Args:
        max_attempts: Maximum number of retry attempts
        min_wait: Minimum wait time in seconds
        max_wait: Maximum wait time in seconds
        multiplier: Exponential backoff multiplier
        exception_types: Tuple of exception types to retry on (None = all exceptions)

    Returns:
        Decorated function with retry logic

    Example:
        @with_retry(max_attempts=3, min_wait=1.0, max_wait=10.0)
        async def fetch_data():
            return await api_call()
    """
    retry_condition = (
        retry_if_exception_type(exception_types)
        if exception_types
        else retry_if_exception_type(Exception)
    )

    def decorator(func: F) -> F:
        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(
                multiplier=multiplier,
                min=min_wait,
                max=max_wait
            ),
            retry=retry_condition,
            before_sleep=before_sleep_log(logger, "WARNING"),
            after=after_log(logger, "INFO")
        )
        @wraps(func)
        async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
            return await func(*args, **kwargs)

        @retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(
                multiplier=multiplier,
                min=min_wait,
                max=max_wait
            ),
            retry=retry_condition,
            before_sleep=before_sleep_log(logger, "WARNING"),
            after=after_log(logger, "INFO")
        )
        @wraps(func)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            return func(*args, **kwargs)

        # Return appropriate wrapper based on function type
        import inspect
        if inspect.iscoroutinefunction(func):
            return async_wrapper  # type: ignore
        return sync_wrapper  # type: ignore

    return decorator  # type: ignore
