"""
Retry decorator with exponential backoff, jitter, and exception allowlist.

This module provides a decorator that automatically retries function calls
with exponential backoff and jitter when specified exceptions occur.
"""

import functools
import random
import time
from typing import Callable, Tuple, Type, Union


def _validate_params(
    max_attempts: int,
    base_delay: float,
    max_delay: float,
    exponential_base: float,
    jitter: bool,
) -> None:
    """Validate retry decorator parameters."""
    if not isinstance(max_attempts, int) or max_attempts < 1:
        raise ValueError(
            f"max_attempts must be a positive integer, got {max_attempts!r}"
        )
    if not isinstance(base_delay, (int, float)) or base_delay < 0:
        raise ValueError(
            f"base_delay must be non-negative, got {base_delay!r}"
        )
    if not isinstance(max_delay, (int, float)) or max_delay < 0:
        raise ValueError(
            f"max_delay must be non-negative, got {max_delay!r}"
        )
    if not isinstance(exponential_base, (int, float)) or exponential_base <= 0:
        raise ValueError(
            f"exponential_base must be positive, got {exponential_base!r}"
        )
    if base_delay > max_delay:
        raise ValueError(
            f"base_delay ({base_delay}) must not exceed max_delay ({max_delay})"
        )


def retry(
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    jitter: bool = True,
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = (Exception,),
) -> Callable:
    """
    Decorator that retries a function with exponential backoff and jitter.
    
    Args:
        max_attempts: Maximum number of attempts (including the initial call)
        base_delay: Initial delay between retries in seconds
        max_delay: Maximum delay between retries in seconds
        exponential_base: Base for exponential backoff calculation
        jitter: Whether to add random jitter to delay
        exceptions: Exception type or tuple of exception types to catch and retry on
        
    Returns:
        Decorated function that will retry on specified exceptions
        
    Example:
        @retry(max_attempts=3, exceptions=(ConnectionError, TimeoutError))
        def fetch_data():
            # May raise ConnectionError or TimeoutError
            pass
    """
    
    def decorator(func: Callable) -> Callable:
        # Validate parameters at decoration time
        _validate_params(
            max_attempts, base_delay, max_delay, exponential_base, jitter
        )

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e

                    # If this was the last attempt, re-raise the exception
                    if attempt == max_attempts - 1:
                        raise

                    # Calculate delay with exponential backoff
                    delay = min(
                        base_delay * (exponential_base ** attempt),
                        max_delay
                    )

                    # Add jitter if requested.
                    # random.uniform(0.5, 1.5) adds ±50% variance, keeping
                    # the delay within meaningful bounds (unlike random.random()
                    # which can return near-zero, defeating backoff).
                    if jitter:
                        delay *= random.uniform(0.5, 1.5)

                    # Sleep before retrying
                    time.sleep(delay)

            # This should never be reached due to the raise above
            raise last_exception

        return wrapper

    return decorator