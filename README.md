# adaptive-rate-limiter-sim

A compact systems project that simulates an adaptive API rate limiter using two mechanisms:

- Token bucket for smoothing and burst handling
- Sliding window log for hard safety limits

## Why this project

- Demonstrates practical traffic-control logic used in API gateways.
- Includes deterministic test coverage and a CLI you can demo live.
- Small codebase with clear design and measurable outcomes.

## Quick start

```bash
cd /Users/mo/Downloads/adaptive-rate-limiter-sim
PYTHONPATH=src python3 -m adaptive_rate_limiter.cli --requests 500 --duration-s 10
```

## Example output

```text
Adaptive Rate Limiter Simulation
================================
requests=500 allowed=228 rejected=272 (window=93, bucket=179)
allow_ratio=0.456
```

## Run tests

```bash
cd /Users/mo/Downloads/adaptive-rate-limiter-sim
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Project layout

- `src/adaptive_rate_limiter/limiter.py`: token bucket, sliding window, adaptive combiner
- `src/adaptive_rate_limiter/simulator.py`: workload simulation and stats
- `src/adaptive_rate_limiter/cli.py`: demo interface
- `tests/test_limiter.py`: correctness tests
