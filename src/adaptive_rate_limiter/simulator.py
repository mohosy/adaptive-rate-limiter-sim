from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .limiter import AdaptiveLimiter


@dataclass
class SimulationStats:
    total: int
    allowed: int
    rejected: int
    window_rejects: int
    bucket_rejects: int


def run_simulation(
    arrivals_s: Iterable[float],
    base_rate: float,
    burst: int,
    window_cap: int,
    window_s: float,
) -> SimulationStats:
    limiter = AdaptiveLimiter(
        base_rate=base_rate,
        burst=burst,
        window_cap=window_cap,
        window_s=window_s,
    )

    total = 0
    allowed = 0
    window_rejects = 0
    bucket_rejects = 0

    for t in arrivals_s:
        total += 1
        decision = limiter.allow(t)
        if decision.allowed:
            allowed += 1
            continue

        if decision.reason == "window_reject":
            window_rejects += 1
        else:
            bucket_rejects += 1

    rejected = total - allowed
    return SimulationStats(total, allowed, rejected, window_rejects, bucket_rejects)
