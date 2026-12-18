#!/usr/bin/env python3
"""Generate deterministic valid and fault-injected sensor frames for HIL fuzzing."""

import argparse
import random
from typing import Tuple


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
    if fault_mode == "stuck_low":
        return b"\x00\x00\x00\x00\x00", False
    if fault_mode == "stuck_high":
        return b"\xFF\xFF\xFF\xFF\xFF", False
    if fault_mode == "bad_sync":
        return bytes([0x55]) + payload[1:] + bytes([crc]), False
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
    args = parser.parse_args()

    rng = random.Random(args.seed)
    modes = ["valid", "bitflip_crc", "stuck_low", "stuck_high", "bad_sync"]
    counts = {m: 0 for m in modes}

    for _ in range(args.count):
        mode = rng.choice(modes)
        frame, expected = make_frame(rng, mode)
        actual = parse_frame(frame)
        assert actual == expected, f"Mismatch on mode={mode}: frame={frame.hex()}"
        counts[mode] += 1

    print(f"[OK] Verified {args.count} deterministic fuzz vectors (seed={args.seed}): {counts}")


if __name__ == "__main__":
    main()
