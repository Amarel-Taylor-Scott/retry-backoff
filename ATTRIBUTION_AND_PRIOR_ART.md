# Attribution and Prior Art

`retry-backoff` is released under the [MIT License](LICENSE) by Amarel Taylor Scott.

## Algorithmic & Systems Prior Art

- **Binary Exponential Backoff**: Originated in ALOHAnet (Abramson, 1970) and Ethernet CSMA/CD (Metcalfe & Boggs, 1976) for distributed collision avoidance.
- **Jittered Backoff for Cloud APIs**: Popularized in Marc Brooker's AWS Architecture Blog note *"Exponential Backoff And Jitter"* (2015), demonstrating why randomizing retry intervals mitigates thundering-herd retry storms.
- **Python Ecosystem Inspirations**: Established Python retry libraries such as `tenacity` and `backoff` inspired the decorator ergonomics; `retry-backoff` focuses strictly on a single-file, zero-dependency Python standard library implementation with eager decoration-time validation.

## Licensing

All code and documentation in this repository are original MIT-licensed work with zero third-party runtime dependencies.
