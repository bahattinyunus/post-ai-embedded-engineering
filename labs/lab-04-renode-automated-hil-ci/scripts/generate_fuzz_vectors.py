#!/usr/bin/env python3
"""Generate deterministic valid and fault-injected sensor frames for HIL fuzzing."""

from __future__ import annotations

import argparse
import random
from pathlib import Path
from typing import Tuple

FAULT_MODES = [
    "valid",
    "bitflip_crc",
    "bitflip_payload",
    "stuck_low",
    "stuck_high",
    "bad_sync",
    "truncated",
]


def crc8_maxim(data: bytes) -> int:
    crc = 0x00
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x01:
                crc = (crc >> 1) ^ 0x8C
            else:
                crc >>= 1
    return crc


def make_frame(rng: random.Random, fault_mode: str) -> Tuple[bytes, bool]:
    """Return (frame_bytes, expected_valid)."""
    payload = bytes([0xAA, rng.randrange(256), rng.randrange(256), rng.randrange(256)])
    crc = crc8_maxim(payload)

    if fault_mode == "valid":
        return payload + bytes([crc]), True
    if fault_mode == "bitflip_crc":
        return payload + bytes([crc ^ 0x01]), False
    if fault_mode == "bitflip_payload":
        idx = rng.choice([1, 2, 3])
        corrupted = bytearray(payload)
        corrupted[idx] ^= 1 << rng.randrange(8)
        return bytes(corrupted) + bytes([crc]), False
    if fault_mode == "stuck_low":
        return b"\x00\x00\x00\x00\x00", False
    if fault_mode == "stuck_high":
        return b"\xFF\xFF\xFF\xFF\xFF", False
    if fault_mode == "bad_sync":
        return bytes([0x55]) + payload[1:] + bytes([crc]), False
    if fault_mode == "truncated":
        cut = rng.choice([0, 1, 2, 3, 4])
        return (payload + bytes([crc]))[:cut], False
    raise ValueError(f"Unknown fault mode: {fault_mode}")


def parse_frame(frame: bytes) -> bool:
    """Reference deterministic parser matching expected MCU driver contract."""
    if len(frame) != 5 or frame[0] != 0xAA:
        return False
    return crc8_maxim(frame[:4]) == frame[4]


def main() -> None:
    parser = argparse.ArgumentParser(description="HIL fault-injection vector generator")
    parser.add_argument("--count", type=int, default=1000, help="Number of frames")
    parser.add_argument("--seed", type=int, default=42, help="Deterministic RNG seed")
    parser.add_argument("--output", type=Path, default=None, help="Optional CSV output path")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    counts = {m: 0 for m in FAULT_MODES}
    lines = ["mode,expected_valid,hex"] if args.output is not None else None

    for _ in range(args.count):
        mode = rng.choice(FAULT_MODES)
        frame, expected = make_frame(rng, mode)
        actual = parse_frame(frame)
        assert actual == expected, f"Mismatch on mode={mode}: frame={frame.hex()}"
        counts[mode] += 1
        if lines is not None:
            lines.append(f"{mode},{int(expected)},{frame.hex()}")

    if args.output is not None and lines is not None:
        args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"[OK] Verified {args.count} deterministic fuzz vectors (seed={args.seed}): {counts}")


if __name__ == "__main__":
    main()
