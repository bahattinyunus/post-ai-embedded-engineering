#!/usr/bin/env python3
"""RMS/EDF schedulability and exact Response Time Analysis (RTA) calculator.

Implements:
- Total CPU utilization U = sum(C_i / T_i)
- Liu & Layland (1973) sufficient RMS bound: U <= n * (2^(1/n) - 1)
- EDF schedulability condition: U <= 1.0 (implicit deadlines D_i == T_i)
- Exact fixed-point Response Time Analysis (Joseph & Pandya, 1986) for RMS
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


@dataclass(frozen=True)
class Task:
    name: str
    period_ms: float
    wcet_ms: float
    deadline_ms: float | None = None

    @property
    def deadline(self) -> float:
        return self.period_ms if self.deadline_ms is None else self.deadline_ms

    @property
    def utilization(self) -> float:
        return self.wcet_ms / self.period_ms


DEFAULT_LAB03_TASKS = [
    Task(name="imu_thread (1 kHz)", period_ms=1.0, wcet_ms=0.12),
    Task(name="fusion_thread (1 kHz)", period_ms=1.0, wcet_ms=0.28),
    Task(name="baro_thread (100 Hz)", period_ms=10.0, wcet_ms=0.45),
    Task(name="gps_thread (10 Hz)", period_ms=100.0, wcet_ms=1.20),
]


def liu_layland_bound(n: int) -> float:
    if n <= 0:
        return 1.0
    return n * (2.0 ** (1.0 / n) - 1.0)


def analyze_task_set(tasks: Iterable[Task]) -> dict:
    ordered = sorted(tasks, key=lambda t: (t.period_ms, t.deadline))
    n = len(ordered)
    total_u = sum(t.utilization for t in ordered)
    ll_bound = liu_layland_bound(n)

    results = []
    all_meet_deadline = True
    for idx, task in enumerate(ordered):
        higher = ordered[:idx]
        r = task.wcet_ms
        schedulable = True
        for _ in range(1000):
            interference = sum(math.ceil(r / hp.period_ms) * hp.wcet_ms for hp in higher)
            r_next = task.wcet_ms + interference
            if r_next > task.deadline + 1e-9:
                r = r_next
                schedulable = False
                break
            if abs(r_next - r) < 1e-9:
                r = r_next
                break
            r = r_next
        else:
            schedulable = False

        all_meet_deadline = all_meet_deadline and schedulable
        results.append(
            {
                "priority": idx + 1,
                "name": task.name,
                "period_ms": task.period_ms,
                "wcet_ms": task.wcet_ms,
                "deadline_ms": task.deadline,
                "wcrt_ms": r,
                "schedulable": schedulable,
            }
        )

    return {
        "tasks": results,
        "utilization": total_u,
        "liu_layland_bound": ll_bound,
        "edf_schedulable": total_u <= 1.0 + 1e-9,
        "rms_ll_guaranteed": total_u <= ll_bound + 1e-9,
        "rms_rta_schedulable": all_meet_deadline,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="RMS/EDF & Response Time Analysis calculator")
    parser.add_argument("--config", type=Path, default=None, help="Optional JSON task list")
    args = parser.parse_args()

    if args.config is not None:
        raw = json.loads(args.config.read_text(encoding="utf-8"))
        tasks = [Task(**item) for item in raw["tasks"]]
    else:
        tasks = DEFAULT_LAB03_TASKS

    report = analyze_task_set(tasks)
    print(f"Total Utilization (U)     : {report['utilization']:.4f} ({report['utilization']*100:.2f}%)")
    print(f"Liu & Layland RMS Bound   : {report['liu_layland_bound']:.4f} ({report['liu_layland_bound']*100:.2f}%)")
    print(f"EDF Schedulable (U <= 1)  : {'YES' if report['edf_schedulable'] else 'NO'}")
    print(f"RMS (L&L Sufficient Test) : {'PASS' if report['rms_ll_guaranteed'] else 'INCONCLUSIVE (check RTA)'}")
    print(f"RMS (Exact RTA Test)      : {'PASS' if report['rms_rta_schedulable'] else 'FAIL'}\n")

    print(f"{'Prio':>4}  {'Task':<24} {'T (ms)':>8} {'C (ms)':>8} {'R (ms)':>8} {'D (ms)':>8}  {'Status'}")
    print("-" * 74)
    for row in report["tasks"]:
        st = "PASS" if row["schedulable"] else "MISS"
        print(
            f"{row['priority']:>4}  {row['name']:<24} {row['period_ms']:>8.3f} "
            f"{row['wcet_ms']:>8.3f} {row['wcrt_ms']:>8.3f} {row['deadline_ms']:>8.3f}  {st}"
        )

    return 0 if report["rms_rta_schedulable"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
