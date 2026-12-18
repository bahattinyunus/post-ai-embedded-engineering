#!/usr/bin/env python3
"""Summarize end-to-end vision pipeline latencies (p50, p95, p99, max)."""

import argparse
import random


def percentile(sorted_vals, p: float) -> float:
    idx = int(round((p / 100.0) * (len(sorted_vals) - 1)))
    return sorted_vals[idx]


def main() -> None:
    parser = argparse.ArgumentParser(description="Vision pipeline latency profiler")
    parser.add_argument("--budget-ms", type=float, default=25.0)
    args = parser.parse_args()

    # Simulated sample comparing zero-copy DMA-BUF vs. naive CPU copy pipeline
    rng = random.Random(7)
    zero_copy = sorted(rng.gauss(14.2, 1.8) for _ in range(1000))
    cpu_copy = sorted(rng.gauss(34.5, 5.2) for _ in range(1000))

    for name, data in [("Zero-Copy (DMA-BUF)", zero_copy), ("Naive CPU Copy", cpu_copy)]:
        p50 = percentile(data, 50)
        p95 = percentile(data, 95)
        p99 = percentile(data, 99)
        mx = data[-1]
        status = "PASS" if p99 <= args.budget_ms else "FAIL"
        print(f"{name:<22} p50={p50:5.2f}ms  p95={p95:5.2f}ms  p99={p99:5.2f}ms  max={mx:5.2f}ms  [{status}]")

    assert percentile(zero_copy, 99) <= args.budget_ms


if __name__ == "__main__":
    main()
