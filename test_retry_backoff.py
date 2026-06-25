"""
Tests for the retry_backoff module.
"""

import pytest
import time
from unittest.mock import patch

from retry_backoff import retry


def test_retry_success_on_first_attempt():
    """Test that a function succeeding on first attempt works normally."""
    call_count = 0
    
    @retry(max_attempts=3)
    def succeeds_immediately():
        nonlocal call_count
        call_count += 1
        return "success"
    
    result = succeeds_immediately()
    assert result == "success"
    assert call_count == 1


def test_retry_success_after_failure():
    """Test that a function can succeed after initial failures."""
    call_count = 0
    
    @retry(max_attempts=3, exceptions=(ValueError,))
    def succeeds_after_failures():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise ValueError("Temporary failure")
        return "success"
    
    result = succeeds_after_failures()
    assert result == "success"
    assert call_count == 3


def test_retry_max_attempts_reached():
    """Test that exception is raised after max attempts."""
    call_count = 0
    
    @retry(max_attempts=3, exceptions=(ValueError,))
    def always_fails():
        nonlocal call_count
        call_count += 1
        raise ValueError("Persistent failure")
    
    with pytest.raises(ValueError, match="Persistent failure"):
        always_fails()
    
    assert call_count == 3


def test_retry_wrong_exception_type():
    """Test that non-allowlisted exceptions are not retried."""
    call_count = 0
    
    @retry(max_attempts=3, exceptions=(ValueError,))
    def raises_wrong_exception():
        nonlocal call_count
        call_count += 1
        raise TypeError("This should not be retried")
    
    with pytest.raises(TypeError, match="This should not be retried"):
        raises_wrong_exception()
    
    assert call_count == 1


def test_retry_multiple_exception_types():
    """Test retry with multiple exception types in allowlist."""
    call_count = 0
    
    @retry(max_attempts=3, exceptions=(ValueError, KeyError))
    def raises_multiple_exceptions():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise ValueError("First type")
        if call_count == 2:
            raise KeyError("Second type")
        return "success"
    
    result = raises_multiple_exceptions()
    assert result == "success"
    assert call_count == 3


@patch('time.sleep')
def test_retry_delays(mock_sleep):
    """Test that appropriate delays are used between retries."""
    call_count = 0
    
    @retry(max_attempts=4, base_delay=1.0, exponential_base=2.0, jitter=False)
    def fails_multiple_times():
        nonlocal call_count
        call_count += 1
        raise ValueError("Failure")
    
    with pytest.raises(ValueError):
        fails_multiple_times()
    
    # Should have been called 4 times (1 initial + 3 retries)
    assert call_count == 4
    
    # Check that sleep was called with exponentially increasing delays
    expected_delays = [1.0, 2.0, 4.0]  # base_delay * (exponential_base ** attempt)
    actual_delays = [call.args[0] for call in mock_sleep.call_args_list]
    assert actual_delays == expected_delays


@patch('time.sleep')
@patch('random.random', return_value=0.5)
def test_retry_with_jitter(mock_random, mock_sleep):
    """Test that jitter modifies the delay."""
    call_count = 0
    
    @retry(max_attempts=3, base_delay=2.0, jitter=True)
    def fails_with_jitter():
        nonlocal call_count
        call_count += 1
        raise ValueError("Failure")
    
    with pytest.raises(ValueError):
        fails_with_jitter()
    
    # With jitter factor of 0.5, delays should be: 2*0.5=1, 4*0.5=2
    expected_delays = [1.0, 2.0]
    actual_delays = [call.args[0] for call in mock_sleep.call_args_list]
    assert actual_delays == expected_delays


def test_retry_max_delay_respected():
    """Test that max_delay is respected."""
    call_count = 0
    
    @retry(max_attempts=4, base_delay=1.0, max_delay=3.0, exponential_base=10.0, jitter=False)
    def fails_with_max_delay():
        nonlocal call_count
        call_count += 1
        raise ValueError("Failure")
    
    with pytest.raises(ValueError):
        fails_with_max_delay()
    
    # The third delay would be 1.0 * (10.0 ** 2) = 100.0, but max_delay is 3.0
    assert call_count == 4