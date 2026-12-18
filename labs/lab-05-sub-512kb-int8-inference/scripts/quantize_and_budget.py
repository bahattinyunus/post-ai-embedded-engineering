#!/usr/bin/env python3
"""Compute Flash weight footprint, peak SRAM tensor arena, MACs, latency,
Horowitz 45nm CMOS energy estimate, and symmetric INT8 SQNR.
"""

from __future__ import annotations

import argparse
import json
import math
import random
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


def symmetric_quant_sqnr_db(bits: int, seed: int = 123, n: int = 4096) -> float:
    """Measure Signal-to-Quantization-Noise Ratio (dB) on synthetic Gaussian weights."""
    rng = random.Random(seed)
    weights = [rng.gauss(0.0, 0.25) for _ in range(n)]
    qmax = (1 << (bits - 1)) - 1
    max_abs = max(abs(w) for w in weights) or 1e-12
    scale = max_abs / qmax

    sig_pow = 0.0
    err_pow = 0.0
    for w in weights:
        q = max(-qmax, min(qmax, int(round(w / scale))))
        w_hat = q * scale
        sig_pow += w * w
        err = w - w_hat
        err_pow += err * err
    return 10.0 * math.log10(sig_pow / max(err_pow, 1e-18))


def estimate_energy_uj(params: int, macs: int, weight_bits: int, act_bits: int) -> float:
    """Rough 45nm CMOS energy estimate based on Horowitz (ISSCC 2014).

    Assumes FP32 weights fetched from off-chip DRAM (640 pJ / 32-bit word) and
    INT8/INT4 weights resident in on-chip 1 MB SRAM (50 pJ / 32-bit word).
    """
    words_32 = math.ceil((params * weight_bits) / 32.0)
    if act_bits == 32:
        mem_pj = words_32 * 640.0
        compute_pj = macs * (3.7 + 0.9)  # FP32 mul + add
    else:
        mem_pj = words_32 * 50.0
        compute_pj = macs * (0.2 + 0.03)  # INT8 mul + add
    return (mem_pj + compute_pj) * 1e-6  # pJ -> uJ


def analyze(cfg, weight_bits: int, act_bits: int):
    total_params = 0
    total_macs = 0
    peak_act_bytes = 0
    per_layer = []

    for layer in cfg["layers"]:
        params, macs, in_e, out_e = layer_stats(layer)
        total_params += params
        total_macs += macs
        live_bytes = math.ceil((in_e + out_e) * act_bits / 8)
        peak_act_bytes = max(peak_act_bytes, live_bytes)
        per_layer.append(
            {
                "name": layer["name"],
                "type": layer["type"],
                "params": params,
                "macs": macs,
                "live_kb": live_bytes / 1024.0,
            }
        )

    flash_bytes = math.ceil(total_params * weight_bits / 8)
    latency_ms = (total_macs / cfg["effective_macs_per_sec"]) * 1000.0
    if act_bits == 32:
        latency_ms *= 4.0
    energy_uj = estimate_energy_uj(total_params, total_macs, weight_bits, act_bits)
    sqnr = float("inf") if weight_bits >= 32 else symmetric_quant_sqnr_db(weight_bits)
    return {
        "params": total_params,
        "macs": total_macs,
        "flash_kb": flash_bytes / 1024.0,
        "peak_sram_kb": peak_act_bytes / 1024.0,
        "latency_ms": latency_ms,
        "energy_uj": energy_uj,
        "sqnr_db": sqnr,
        "per_layer": per_layer,
    }


def main() -> None:
    default_cfg = Path(__file__).resolve().parent.parent / "config" / "model_budget.json"
    parser = argparse.ArgumentParser(description="Edge AI Flash/SRAM/MAC/Energy budget checker")
    parser.add_argument("--config", type=Path, default=default_cfg)
    parser.add_argument("--verbose", action="store_true", help="Print per-layer INT8 breakdown")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    sram_avail = cfg["sram_total_kb"] - cfg["sram_reserved_system_kb"]
    flash_limit = cfg["flash_weight_budget_kb"]
    lat_limit = cfg["latency_budget_ms"]

    print(f"Model: {cfg['model_name']} | Target: {cfg['target_mcu']}")
    print(f"Budgets -> Flash <= {flash_limit} KB | Peak SRAM <= {sram_avail} KB | Latency <= {lat_limit} ms\n")
    print(
        f"{'Format':<12} {'Params':>9} {'MACs':>10} {'Flash(KB)':>10} "
        f"{'SRAM(KB)':>9} {'Lat(ms)':>8} {'E(uJ)':>8} {'SQNR(dB)':>9} {'Status':>7}"
    )
    print("-" * 92)

    int8_res = None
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
            int8_res = res
        sqnr_str = "inf" if math.isinf(res["sqnr_db"]) else f"{res['sqnr_db']:.2f}"
        status = "PASS" if ok else "FAIL"
        print(
            f"{label:<12} {res['params']:>9,} {res['macs']:>10,} "
            f"{res['flash_kb']:>10.2f} {res['peak_sram_kb']:>9.2f} "
            f"{res['latency_ms']:>8.2f} {res['energy_uj']:>8.3f} {sqnr_str:>9} {status:>7}"
        )

    if args.verbose and int8_res is not None:
        print("\nPer-Layer INT8 Activation & MAC Breakdown:")
        print(f"{'Layer':<12} {'Type':<10} {'Params':>9} {'MACs':>10} {'LiveSRAM(KB)':>13}")
        print("-" * 58)
        for l in int8_res["per_layer"]:
            print(f"{l['name']:<12} {l['type']:<10} {l['params']:>9,} {l['macs']:>10,} {l['live_kb']:>13.2f}")

    assert int8_ok, "INT8 model failed to meet MCU memory/latency budget!"


if __name__ == "__main__":
    main()
