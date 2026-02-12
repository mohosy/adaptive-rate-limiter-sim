from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from .simulator import run_simulation


def _load_or_generate_arrivals(path: str, requests: int, duration_s: float, seed: int) -> list[float]:
    if path:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, list) or not all(isinstance(x, (int, float)) for x in data):
            raise ValueError("arrival file must be a JSON array of timestamps")
        return sorted(float(x) for x in data)

    rng = random.Random(seed)
    return sorted(rng.random() * duration_s for _ in range(requests))


def main() -> None:
    parser = argparse.ArgumentParser(description="Adaptive rate limiter simulator")
    parser.add_argument("--rate", type=float, default=20.0, help="Token refill rate per second")
    parser.add_argument("--burst", type=int, default=30, help="Bucket burst size")
    parser.add_argument("--window-cap", type=int, default=40, help="Hard cap within window")
    parser.add_argument("--window-s", type=float, default=1.0, help="Sliding window seconds")
    parser.add_argument("--requests", type=int, default=400, help="Synthetic request count")
    parser.add_argument("--duration-s", type=float, default=8.0, help="Synthetic request duration")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--arrival-file", default="", help="Optional JSON file with arrival timestamps")
    args = parser.parse_args()

    arrivals = _load_or_generate_arrivals(
        path=args.arrival_file,
        requests=args.requests,
        duration_s=args.duration_s,
        seed=args.seed,
    )

    stats = run_simulation(
        arrivals_s=arrivals,
        base_rate=args.rate,
        burst=args.burst,
        window_cap=args.window_cap,
        window_s=args.window_s,
    )

    print("Adaptive Rate Limiter Simulation")
    print("=" * 32)
    print(
        f"requests={stats.total} allowed={stats.allowed} rejected={stats.rejected} "
        f"(window={stats.window_rejects}, bucket={stats.bucket_rejects})"
    )
    if stats.total:
        print(f"allow_ratio={stats.allowed / stats.total:.3f}")


if __name__ == "__main__":
    main()
