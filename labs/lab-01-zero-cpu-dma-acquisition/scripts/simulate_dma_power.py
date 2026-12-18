#!/usr/bin/env python3
"""Compare CPU duty cycle and estimated power for Polling vs. IRQ vs. Ping-Pong DMA + WFI."""

from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class McuProfile:
    name: str
    clock_mhz: float
    active_mw: float
    sleep_mw: float
    dma_active_mw: float


CORTEX_M4_PROFILE = McuProfile(
    name="Cortex-M4F @ 80 MHz (typical STM32L4)",
    clock_mhz=80.0,
    active_mw=26.4,   # ~100 uA/MHz @ 3.3 V
    sleep_mw=4.6,     # ~1.4 mA WFI sleep @ 3.3 V
    dma_active_mw=0.12,  # ~36 uA average burst DMA controller overhead
)


def simulate_modes(
    sample_rate_hz: float = 10_000.0,
    half_buf_len: int = 128,
    profile: McuProfile = CORTEX_M4_PROFILE,
) -> list[dict]:
    cycles_per_sec = profile.clock_mhz * 1e6

    # 1. Busy-wait polling: CPU 100% active
    poll_duty = 1.0
    poll_mw = profile.active_mw

    # 2. Per-sample IRQ: ~45 cycles IRQ entry/exit + 40 cycles sample work
    irq_wakeups = sample_rate_hz
    irq_cycles = irq_wakeups * 85.0
    irq_duty = min(1.0, irq_cycles / cycles_per_sec)
    irq_mw = irq_duty * profile.active_mw + (1.0 - irq_duty) * profile.sleep_mw

    # 3. Ping-Pong DMA + WFI: wake only once per half buffer
    #    ~45 cycles IRQ + ~12 cycles/sample RMS + ~200 cycles cache/publish overhead
    dma_wakeups = sample_rate_hz / half_buf_len
    dma_cycles = dma_wakeups * (45.0 + half_buf_len * 12.0 + 200.0)
    dma_duty = min(1.0, dma_cycles / cycles_per_sec)
    dma_mw = (
        dma_duty * profile.active_mw
        + (1.0 - dma_duty) * profile.sleep_mw
        + profile.dma_active_mw
    )

    return [
        {"mode": "Busy-Wait Polling", "wakeups_hz": 0.0, "duty_pct": poll_duty * 100.0, "power_mw": poll_mw},
        {"mode": "Per-Sample IRQ + WFI", "wakeups_hz": irq_wakeups, "duty_pct": irq_duty * 100.0, "power_mw": irq_mw},
        {"mode": "Ping-Pong DMA + WFI", "wakeups_hz": dma_wakeups, "duty_pct": dma_duty * 100.0, "power_mw": dma_mw},
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Lab 01 DMA power and wakeup simulator")
    parser.add_argument("--rate-hz", type=float, default=10_000.0)
    parser.add_argument("--half-buf", type=int, default=128)
    args = parser.parse_args()

    rows = simulate_modes(args.rate_hz, args.half_buf)
    print(f"Profile: {CORTEX_M4_PROFILE.name} | Fs={args.rate_hz:.0f} Hz | HalfBuf={args.half_buf}\n")
    print(f"{'Mode':<24} {'Wakeups/s':>12} {'CPU Duty %':>12} {'Est. Power (mW)':>16}")
    print("-" * 68)
    for r in rows:
        print(f"{r['mode']:<24} {r['wakeups_hz']:>12.1f} {r['duty_pct']:>11.3f}% {r['power_mw']:>16.2f}")

    irq_w = rows[1]["wakeups_hz"]
    dma_w = rows[2]["wakeups_hz"]
    print(f"\n[OK] DMA reduces CPU wakeups by {irq_w / dma_w:.1f}x ({irq_w:.0f} -> {dma_w:.1f} Hz).")
    assert rows[2]["power_mw"] < rows[0]["power_mw"]
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
