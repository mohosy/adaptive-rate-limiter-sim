from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque


@dataclass
class Decision:
    allowed: bool
    reason: str
    tokens_after: float


class TokenBucket:
    def __init__(self, rate_per_sec: float, burst: int) -> None:
        if rate_per_sec <= 0:
            raise ValueError("rate_per_sec must be > 0")
        if burst <= 0:
            raise ValueError("burst must be > 0")

        self.rate_per_sec = rate_per_sec
        self.burst = burst
        self.tokens = float(burst)
        self.last_t = 0.0

    def allow(self, now_s: float, cost: float = 1.0) -> Decision:
        if cost <= 0:
            raise ValueError("cost must be > 0")

        elapsed = max(0.0, now_s - self.last_t)
        self.last_t = now_s

        self.tokens = min(float(self.burst), self.tokens + elapsed * self.rate_per_sec)

        if self.tokens >= cost:
            self.tokens -= cost
            return Decision(True, "token_bucket_allow", round(self.tokens, 4))

        return Decision(False, "token_bucket_reject", round(self.tokens, 4))


class SlidingWindowLog:
    def __init__(self, capacity: int, window_s: float) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be > 0")
        if window_s <= 0:
            raise ValueError("window_s must be > 0")

        self.capacity = capacity
        self.window_s = window_s
        self._hits: Deque[float] = deque()

    def allow(self, now_s: float) -> bool:
        cutoff = now_s - self.window_s
        while self._hits and self._hits[0] <= cutoff:
            self._hits.popleft()

        if len(self._hits) >= self.capacity:
            return False

        self._hits.append(now_s)
        return True


class AdaptiveLimiter:
    """Combines token bucket smoothness with hard safety cap from sliding window."""

    def __init__(self, base_rate: float, burst: int, window_cap: int, window_s: float) -> None:
        self.bucket = TokenBucket(rate_per_sec=base_rate, burst=burst)
        self.window = SlidingWindowLog(capacity=window_cap, window_s=window_s)

    def allow(self, now_s: float) -> Decision:
        bucket_decision = self.bucket.allow(now_s)
        if not bucket_decision.allowed:
            return bucket_decision

        if self.window.allow(now_s):
            return bucket_decision

        # Rollback token when hard window limit rejects.
        self.bucket.tokens = min(float(self.bucket.burst), self.bucket.tokens + 1.0)
        return Decision(False, "window_reject", round(self.bucket.tokens, 4))
