---
name: retry-backoff
description: Pure-stdlib Python retry decorator with exponential backoff, bounded jitter, exception filtering, and deterministic resilience integration for 0-100 analog confidence agent pipelines (70% default usable floor).
---

# retry-backoff

Use this skill when adding dependency-free exponential backoff and jitter around transient network, API, or agent tool invocations in Python without pulling third-party retry libraries.

## Core Symbol & Parameters

- `retry(max_attempts=3, base_delay=1.0, max_delay=60.0, exponential_base=2.0, jitter=True, exceptions=(Exception,))` in `retry_backoff.py`
- Validates parameters eagerly at decoration time via `_validate_params` so invalid retry budgets fail immediately before runtime execution.
- Applies bounded `±50%` multiplicative jitter (`random.uniform(0.5, 1.5)`) to avoid thundering-herd retries while keeping backoff delays meaningful.

## 0-100 Analog Confidence Calibration

When wrapping agent tool calls or remote MCP probes, track retry exhaustion as a continuous `0-100` analog reliability signal (`confidence_0_100`, `signal_strength_0_100`, `freshness_0_100`, `contention_0_100`) against the **`70%` (`70/100`) Default Usable Confidence** floor:

- First-attempt success preserves baseline confidence (`>= 70/100`).
- Transient retries degrade freshness and operational confidence continuously rather than collapsing to binary pass/fail.
- Exhausted retry budgets halt downstream side effects fail-closed until confidence recovers above the active workload threshold.

## Verification Workflow

```bash
python3 -m py_compile retry_backoff.py test_retry_backoff.py
python3 -m pytest -q test_retry_backoff.py
```

## Related Ecosystem

- Free Zero-API Computer-Use Onboarding & Pre-Click 70% Confidence Co-Pilot: https://teleionlabs.com/computer-use
- Local documentation index: [README.md](README.md), [llms.txt](llms.txt), [ATTRIBUTION_AND_PRIOR_ART.md](ATTRIBUTION_AND_PRIOR_ART.md)
