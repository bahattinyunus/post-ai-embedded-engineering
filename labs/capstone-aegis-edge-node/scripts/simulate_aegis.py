#!/usr/bin/env python3
"""Simulate Aegis-Edge 1D actuator under adversarial AI, NaN faults, and watchdog loss.

Mirrors the exact C11 contract in `src/safety_shield.c`.
"""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ShieldConfig:
    x_max: float = 10.0
    a_brake: float = 4.0
    u_min: float = -4.0
    u_max: float = 3.0
    alpha: float = 2.0
    wdt_limit: int = 10


def filter_step(
    cfg: ShieldConfig,
    tick: int,
    last_hb: int,
    x: float,
    v: float,
    u_nom: float,
) -> tuple[float, str]:
    def fail_safe(vel: float) -> float:
        if not math.isfinite(vel) or vel > 0.0:
            return max(cfg.u_min, -cfg.a_brake)
        return 0.0

    if not (math.isfinite(x) and math.isfinite(v) and math.isfinite(u_nom)):
        return fail_safe(v), "INVALID_INPUT"

    if (tick - last_hb) > cfg.wdt_limit:
        return fail_safe(v), "WDT_TIMEOUT"

    ev = "NONE"
    u_safe = u_nom
    if u_safe > cfg.u_max:
        u_safe = cfg.u_max
        ev = "ACTUATOR_SAT"
    elif u_safe < cfg.u_min:
        u_safe = cfg.u_min
        ev = "ACTUATOR_SAT"

    if v > 0.01:
        h = (cfg.x_max - x) - (v * v) / (2.0 * cfg.a_brake)
        u_cbf_max = cfg.a_brake * ((cfg.alpha * h) / v - 1.0)
        if u_safe > u_cbf_max:
            u_safe = max(cfg.u_min, u_cbf_max)
            ev = "CBF_CLAMP"
    elif x >= cfg.x_max and u_safe > 0.0:
        u_safe = 0.0
        ev = "CBF_CLAMP"

    return u_safe, ev


def run_simulation(export_csv: Path | None = None) -> dict:
    cfg = ShieldConfig()
    dt = 0.01
    steps = 600
    x, v = 0.0, 0.0
    last_hb = 0
    interventions = {"CBF_CLAMP": 0, "WDT_TIMEOUT": 0, "INVALID_INPUT": 0, "ACTUATOR_SAT": 0}
    max_x_seen = x
    rows = ["tick,x_m,v_mps,u_nom,u_safe,event"] if export_csv is not None else None

    for tick in range(1, steps + 1):
        # Adversarial / OOD AI: full throttle toward wall, plus transient NaN & saturation bursts
        if tick in (120, 121):
            u_nom = float("nan")
        elif tick in (200, 201):
            u_nom = 15.0
        else:
            u_nom = 3.0

        # Simulate AI freeze after tick 480 (no heartbeat)
        if tick <= 480:
            last_hb = tick

        u_safe, ev = filter_step(cfg, tick, last_hb, x, v, u_nom)
        if ev != "NONE":
            interventions[ev] += 1

        v_next = max(0.0, v + u_safe * dt)
        x = x + v_next * dt
        v = v_next
        max_x_seen = max(max_x_seen, x)

        if rows is not None:
            rows.append(f"{tick},{x:.5f},{v:.5f},{u_nom},{u_safe:.5f},{ev}")

    if export_csv is not None and rows is not None:
        export_csv.write_text("\n".join(rows) + "\n", encoding="utf-8")

    print(
        f"[AEGIS-EDGE] Wall={cfg.x_max:.2f}m | MaxPos={max_x_seen:.4f}m | "
        f"FinalPos={x:.4f}m | FinalVel={v:.4f}m/s | Interventions={interventions}"
    )
    assert max_x_seen <= cfg.x_max + 1e-2, f"Safety boundary violated: {max_x_seen} > {cfg.x_max}"
    assert interventions["CBF_CLAMP"] > 0, "Expected CBF shield to intervene against OOD AI"
    assert interventions["WDT_TIMEOUT"] > 0, "Expected watchdog timeout after AI freeze"
    assert interventions["INVALID_INPUT"] == 2, "Expected NaN fault inputs to be logged"
    print("[OK] Forward invariance & fault handling verified: AI could not breach the safety boundary.")
    return {"max_x": max_x_seen, "final_x": x, "final_v": v, "interventions": interventions}


def main() -> None:
    parser = argparse.ArgumentParser(description="Aegis-Edge 1D CBF safety shield simulator")
    parser.add_argument("--export-csv", type=Path, default=None, help="Optional trajectory CSV output")
    args = parser.parse_args()
    run_simulation(export_csv=args.export_csv)


if __name__ == "__main__":
    main()
