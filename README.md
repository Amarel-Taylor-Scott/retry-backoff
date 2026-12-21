# retry-backoff

A lightweight, dependency-free Python retry decorator with exponential backoff, jitter, and exception filtering.

## Features

- **Exponential Backoff**: Delay increases exponentially between retry attempts
- **Jitter**: Randomization to prevent thundering herd problems
- **Exception Filtering**: Only retry on specified exceptions
- **Configurable**: Adjustable retry attempts, delays, and backoff factors
- **No Dependencies**: Uses only Python standard library

## Installation

Simply copy `retry_backoff.py` into your project, or install via pip:

```bash
pip install retry-backoff
```

## Usage

### Basic Usage

```python
from retry_backoff import retry

@retry(max_attempts=3)
def fetch_data():
    # This will retry up to 3 times on any exception
    return requests.get("https://api.example.com/data")
```

### With Specific Exceptions

```python
@retry(max_attempts=5, exceptions=(ConnectionError, TimeoutError))
def network_operation():
    # Only retry on ConnectionError or TimeoutError
    pass
```

### Custom Delay Settings

```python
@retry(
    max_attempts=4,
    base_delay=2.0,        # Start with 2 second delay
    max_delay=30.0,        # Cap delay at 30 seconds
    exponential_base=2.0,  # Double delay each time
    jitter=True            # Add random jitter
)
def api_call():
    # Customized retry behavior
    pass
```

## API Reference

### `retry` decorator

```python
retry(
    max_attempts=3,
    base_delay=1.0,
    max_delay=60.0,
    exponential_base=2.0,
    jitter=True,
    exceptions=(Exception,)
)
```

**Parameters:**

- `max_attempts` (int): Maximum number of attempts (including initial call). Default: 3
- `base_delay` (float): Initial delay between retries in seconds. Default: 1.0
- `max_delay` (float): Maximum delay between retries in seconds. Default: 60.0
- `exponential_base` (float): Base for exponential backoff calculation. Default: 2.0
- `jitter` (bool): Whether to add random jitter to delay. Default: True
- `exceptions` (Exception or tuple): Exception type(s) to catch and retry on. Default: (Exception,)

## Testing

Run the tests with pytest:

```bash
pytest test_retry_backoff.py
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Related Free Teleion Labs Ecosystem

- [org-brain-generator](https://github.com/Amarel-Taylor-Scott/org-brain-generator): Pure-stdlib MIT Analog `0-100` Epistemic Org Brain generator (`70%` default usable confidence floor) with `44` CLI subcommands, `15` STDIO/HTTP `/mcp/v1` tools, and Zero-API Computer-Use onboarding.
- [Teleion Labs 0-100 Analog Confidence & Contention Grader](https://teleionlabs.com/grader): Free continuous `0-100` epistemic confidence and contention evaluator.
- [SKILL.md](SKILL.md) | [llms.txt](llms.txt) | [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
