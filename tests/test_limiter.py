from __future__ import annotations

import unittest

from adaptive_rate_limiter.limiter import AdaptiveLimiter, SlidingWindowLog, TokenBucket
from adaptive_rate_limiter.simulator import run_simulation


class LimiterTests(unittest.TestCase):
    def test_token_bucket_exhausts_and_recovers(self):
        bucket = TokenBucket(rate_per_sec=2.0, burst=2)
        self.assertTrue(bucket.allow(0.0).allowed)
        self.assertTrue(bucket.allow(0.0).allowed)
        self.assertFalse(bucket.allow(0.0).allowed)
        self.assertTrue(bucket.allow(0.5).allowed)

    def test_sliding_window_hard_cap(self):
        win = SlidingWindowLog(capacity=2, window_s=1.0)
        self.assertTrue(win.allow(0.0))
        self.assertTrue(win.allow(0.1))
        self.assertFalse(win.allow(0.2))
        self.assertTrue(win.allow(1.1))

    def test_adaptive_limiter_applies_window_and_bucket(self):
        limiter = AdaptiveLimiter(base_rate=100.0, burst=100, window_cap=2, window_s=1.0)
        self.assertTrue(limiter.allow(0.0).allowed)
        self.assertTrue(limiter.allow(0.1).allowed)
        third = limiter.allow(0.2)
        self.assertFalse(third.allowed)
        self.assertEqual(third.reason, "window_reject")

    def test_simulation_stats_consistent(self):
        arrivals = [0.0] * 20
        stats = run_simulation(arrivals, base_rate=1.0, burst=2, window_cap=50, window_s=1.0)
        self.assertEqual(stats.total, 20)
        self.assertEqual(stats.allowed + stats.rejected, 20)


if __name__ == "__main__":
    unittest.main()
