#!/usr/bin/env python3
"""Compute Flash weight footprint, peak SRAM tensor arena, MACs, and latency."""

import argparse
import json
import math
from pathlib import Path


def prod(vals):
    r = 1
    for v in vals:
        r *= v
    return r


def layer_stats(layer):
    ih, iw, ic = layer["in_shape"]
    oh, ow, oc = layer["out_shape"]
    kh, kw = layer["kernel"]
    ltype = layer["type"]

    if ltype == "conv2d":
        params = kh * kw * ic * oc + oc
        macs = oh * ow * oc * kh * kw * ic
    elif ltype == "dwconv2d":
        params = kh * kw * ic + ic
        macs = oh * ow * ic * kh * kw
    elif ltype == "fc":
        params = ic * oc + oc
        macs = ic * oc
    elif ltype == "pool":
        params = 0
        macs = ih * iw * ic
    else:
        raise ValueError(f"Unsupported layer type: {ltype}")

    in_elems = prod(layer["in_shape"])
    out_elems = prod(layer["out_shape"])
    return params, macs, in_elems, out_elems


def analyze(cfg, weight_bits: int, act_bits: int):
    total_params = 0
    total_macs = 0
    peak_act_bytes = 0

    for layer in cfg["layers"]:
        params, macs, in_e, out_e = layer_stats(layer)
        total_params += params
        total_macs += macs
        # Input and output activations must both remain live in tensor arena
        live_bytes = math.ceil((in_e + out_e) * act_bits / 8)
        peak_act_bytes = max(peak_act_bytes, live_bytes)

    flash_bytes = math.ceil(total_params * weight_bits / 8)
    latency_ms = (total_macs / cfg["effective_macs_per_sec"]) * 1000.0
    # Slight speedup estimate for INT8/INT4 SIMD/NPU vs FP32 scalar
    if act_bits == 32:
        latency_ms *= 4.0
    return {
        "params": total_params,
        "macs": total_macs,
        "flash_kb": flash_bytes / 1024.0,
        "peak_sram_kb": peak_act_bytes / 1024.0,
        "latency_ms": latency_ms,
    }


def main() -> None:
    default_cfg = Path(__file__).resolve().parent.parent / "config" / "model_budget.json"
    parser = argparse.ArgumentParser(description="Edge AI Flash/SRAM/MAC budget checker")
    parser.add_argument("--config", type=Path, default=default_cfg)
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    sram_avail = cfg["sram_total_kb"] - cfg["sram_reserved_system_kb"]
    flash_limit = cfg["flash_weight_budget_kb"]
    lat_limit = cfg["latency_budget_ms"]

    print(f"Model: {cfg['model_name']} | Target: {cfg['target_mcu']}")
    print(f"Budgets -> Flash <= {flash_limit} KB | Peak SRAM <= {sram_avail} KB | Latency <= {lat_limit} ms\n")
    print(f"{'Format':<12} {'Params':>10} {'MACs':>12} {'Flash(KB)':>11} {'SRAM(KB)':>10} {'Lat(ms)':>9} {'Status':>8}")
    print("-" * 78)

    int8_ok = False
    for label, wb, ab in [("FP32", 32, 32), ("INT8 (W8A8)", 8, 8), ("INT4 (W4A8)", 4, 8)]:
        res = analyze(cfg, wb, ab)
        ok = (
            res["flash_kb"] <= flash_limit
            and res["peak_sram_kb"] <= sram_avail
            and res["latency_ms"] <= lat_limit
        )
        if label.startswith("INT8"):
            int8_ok = ok
        status = "PASS" if ok else "FAIL"
        print(
            f"{label:<12} {res['params']:>10,} {res['macs']:>12,} "
            f"{res['flash_kb']:>11.2f} {res['peak_sram_kb']:>10.2f} {res['latency_ms']:>9.2f} {status:>8}"
        )

    assert int8_ok, "INT8 model failed to meet MCU memory/latency budget!"


if __name__ == "__main__":
    main()
