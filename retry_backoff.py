"""
Retry decorator with exponential backoff, jitter, and exception allowlist.

This module provides a decorator that automatically retries function calls
with exponential backoff and jitter when specified exceptions occur.
"""

import functools
import random
import time
from typing import Callable, Tuple, Type, Union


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
                    
                    # Add jitter if requested
                    if jitter:
                        delay *= random.random()
                    
                    # Sleep before retrying
                    time.sleep(delay)
            
            # This should never be reached due to the raise above
            raise last_exception
        
        return wrapper
    
    return decorator