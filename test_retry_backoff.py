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
@patch('random.uniform', return_value=0.5)
def test_retry_with_jitter(mock_uniform, mock_sleep):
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


@patch('time.sleep')
def test_retry_max_delay_respected(mock_sleep):
    """Test that max_delay is respected and verified on sleep arguments."""
    call_count = 0
    
    @retry(max_attempts=4, base_delay=1.0, max_delay=3.0, exponential_base=10.0, jitter=False)
    def fails_with_max_delay():
        nonlocal call_count
        call_count += 1
        raise ValueError("Failure")
    
    with pytest.raises(ValueError):
        fails_with_max_delay()
    
    # The second and third delays would be 10.0 and 100.0, but max_delay is 3.0
    assert call_count == 4
    actual_delays = [call.args[0] for call in mock_sleep.call_args_list]
    assert actual_delays == [1.0, 3.0, 3.0]
    assert all(0.0 <= d <= 3.0 for d in actual_delays)


@patch('time.sleep')
@patch('random.uniform', return_value=1.5)
def test_retry_max_delay_respected_with_upper_jitter(mock_uniform, mock_sleep):
    """Test that upper-tail jitter (1.5x) never causes requested sleep to exceed max_delay."""
    call_count = 0

    @retry(max_attempts=4, base_delay=2.0, max_delay=3.0, exponential_base=2.0, jitter=True)
    def fails_with_upper_jitter():
        nonlocal call_count
        call_count += 1
        raise ValueError("Failure")

    with pytest.raises(ValueError):
        fails_with_upper_jitter()

    assert call_count == 4
    actual_delays = [call.args[0] for call in mock_sleep.call_args_list]
    assert actual_delays == [3.0, 3.0, 3.0]
    assert all(0.0 <= d <= 3.0 for d in actual_delays)


@patch('time.sleep')
def test_retry_extreme_attempt_no_overflow(mock_sleep):
    """Test that large attempt indices do not raise OverflowError before capping."""
    @retry(max_attempts=1100, base_delay=1.0, max_delay=5.0, exponential_base=2.0, jitter=True)
    def always_fails():
        raise ValueError("Failure")

    with pytest.raises(ValueError):
        always_fails()

    actual_delays = [call.args[0] for call in mock_sleep.call_args_list]
    assert len(actual_delays) == 1099
    assert all(0.0 <= d <= 5.0 for d in actual_delays)


class TestParameterValidation:
    """Tests for retry decorator parameter validation."""

    def test_max_attempts_must_be_positive_integer(self):
        """max_attempts must be a positive integer."""
        with pytest.raises(ValueError, match="max_attempts must be a positive integer"):
            @retry(max_attempts=0)
            def func(): pass

    def test_max_attempts_cannot_be_negative(self):
        """max_attempts cannot be negative."""
        with pytest.raises(ValueError, match="max_attempts must be a positive integer"):
            @retry(max_attempts=-1)
            def func(): pass

    def test_max_attempts_cannot_be_float(self):
        """max_attempts cannot be a float."""
        with pytest.raises(ValueError, match="max_attempts must be a positive integer"):
            @retry(max_attempts=3.0)
            def func(): pass

    def test_base_delay_must_be_non_negative(self):
        """base_delay must be non-negative."""
        with pytest.raises(ValueError, match="base_delay must be non-negative"):
            @retry(base_delay=-1.0)
            def func(): pass

    def test_max_delay_must_be_non_negative(self):
        """max_delay must be non-negative."""
        with pytest.raises(ValueError, match="max_delay must be non-negative"):
            @retry(max_delay=-1.0)
            def func(): pass

    def test_exponential_base_must_be_positive(self):
        """exponential_base must be positive."""
        with pytest.raises(ValueError, match="exponential_base must be positive"):
            @retry(exponential_base=0.0)
            def func(): pass

    def test_exponential_base_cannot_be_negative(self):
        """exponential_base cannot be negative."""
        with pytest.raises(ValueError, match="exponential_base must be positive"):
            @retry(exponential_base=-1.0)
            def func(): pass

    def test_base_delay_cannot_exceed_max_delay(self):
        """base_delay must not exceed max_delay."""
        with pytest.raises(ValueError, match="base_delay .* must not exceed max_delay"):
            @retry(base_delay=10.0, max_delay=5.0)
            def func(): pass

    def test_max_attempts_of_one_succeeds_immediately(self):
        """With max_attempts=1, function should be called exactly once if it succeeds."""
        call_count = 0

        @retry(max_attempts=1)
        def succeeds():
            nonlocal call_count
            call_count += 1
            return "success"

        result = succeeds()
        assert result == "success"
        assert call_count == 1

    def test_max_attempts_of_one_raises_immediately(self):
        """With max_attempts=1, exception is raised without retries."""
        call_count = 0

        @retry(max_attempts=1)
        def always_fails():
            nonlocal call_count
            call_count += 1
            raise ValueError("Fail")

        with pytest.raises(ValueError):
            always_fails()

        assert call_count == 1

    def test_zero_base_delay_with_zero_max_delay(self):
        """Zero base_delay and max_delay should be valid (fast retries)."""
        call_count = 0

        @retry(max_attempts=3, base_delay=0.0, max_delay=0.0, jitter=False)
        def fails_then_succeeds():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Fail")
            return "success"

        result = fails_then_succeeds()
        assert result == "success"
        assert call_count == 3

    def test_jitter_bounded_range(self):
        """Jitter should produce delays within ±50% of base, never zero."""
        import random
        original_random = random.uniform
        delays_seen = []

        def tracking_uniform(a, b):
            result = original_random(a, b)
            delays_seen.append(result)
            return result

        with patch('random.uniform', side_effect=tracking_uniform):
            call_count = 0

            @retry(max_attempts=4, base_delay=2.0, jitter=True, max_delay=100.0)
            def always_fails():
                nonlocal call_count
                call_count += 1
                raise ValueError("Failure")

            with pytest.raises(ValueError):
                always_fails()

        # With 3 retries, we should have seen 3 jitter values
        assert len(delays_seen) == 3

        # All jitter values should be in [0.5, 1.5]
        for jitter in delays_seen:
            assert 0.5 <= jitter <= 1.5, (
                f"Jitter value {jitter} is outside expected range [0.5, 1.5]"
            )