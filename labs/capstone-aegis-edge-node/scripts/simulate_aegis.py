#!/usr/bin/env python3
"""Simulate Aegis-Edge 1D actuator under an adversarial/OOD AI command and watchdog loss."""

import math


def run_simulation():
    dt = 0.01          # 100 Hz control loop
    steps = 600        # 6 seconds
    x_max = 10.0       # Hard wall at 10.0 m
    a_brake = 4.0      # Max braking deceleration (m/s^2)
    u_min, u_max = -a_brake, 3.0
    alpha = 2.0        # CBF decay rate
    wdt_limit = 10     # 100 ms heartbeat timeout

    x, v = 0.0, 0.0
    last_hb = 0
    interventions = {"CBF_CLAMP": 0, "WDT_TIMEOUT": 0}
    max_x_seen = x

    for tick in range(1, steps + 1):
        # Adversarial / OOD AI: keeps commanding full throttle toward the wall!
        u_nom = 3.0
        # Simulate AI freeze after tick 480 (no heartbeat)
        if tick <= 480:
            last_hb = tick

        if (tick - last_hb) > wdt_limit:
            u_safe = -a_brake if v > 0.0 else 0.0
            interventions["WDT_TIMEOUT"] += 1
        else:
            u_safe = max(u_min, min(u_max, u_nom if math.isfinite(u_nom) else -a_brake))
            if v > 0.01:
                h = (x_max - x) - (v * v) / (2.0 * a_brake)
                u_cbf_max = a_brake * ((alpha * h) / v - 1.0)
                if u_safe > u_cbf_max:
                    u_safe = max(u_min, u_cbf_max)
                    interventions["CBF_CLAMP"] += 1
            elif x >= x_max and u_safe > 0.0:
                u_safe = 0.0
                interventions["CBF_CLAMP"] += 1

        # Semi-implicit Euler plant dynamics (no reverse past rest under brake)
        v_next = max(0.0, v + u_safe * dt)
        x = x + v_next * dt
        v = v_next
        max_x_seen = max(max_x_seen, x)

    print(
        f"[AEGIS-EDGE] Wall={x_max:.2f}m | MaxPos={max_x_seen:.4f}m | "
        f"FinalPos={x:.4f}m | FinalVel={v:.4f}m/s | Interventions={interventions}"
    )
    assert max_x_seen <= x_max + 1e-2, f"Safety boundary violated: {max_x_seen} > {x_max}"
    assert interventions["CBF_CLAMP"] > 0, "Expected CBF shield to intervene against OOD AI"
    assert interventions["WDT_TIMEOUT"] > 0, "Expected watchdog timeout after AI freeze"
    print("[OK] Forward invariance verified: AI could not breach the safety boundary.")


if __name__ == "__main__":
    run_simulation()
