"""Automated unit tests for all Python simulators, analyzers, and invariant tools."""

from __future__ import annotations

import importlib.util
import json
import math
import random
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    import sys
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


class TestCurriculumSuite(unittest.TestCase):
    def test_invariants_checker(self):
        mod = load_module("check_invariants", "tools/check_invariants.py")
        self.assertEqual(mod.check_mcu_invariants(), [])
        self.assertEqual(mod.check_markdown_links(), [])

    def test_rms_edf_analyzer_lab03_and_overload(self):
        mod = load_module("rms_edf_analyzer", "tools/rms_edf_analyzer.py")
        report = mod.analyze_task_set(mod.DEFAULT_LAB03_TASKS)
        self.assertTrue(report["rms_rta_schedulable"])
        self.assertTrue(report["edf_schedulable"])
        self.assertLess(report["utilization"], 1.0)

        overloaded = [
            mod.Task("t1", period_ms=2.0, wcet_ms=1.5),
            mod.Task("t2", period_ms=3.0, wcet_ms=1.5),
        ]
        bad = mod.analyze_task_set(overloaded)
        self.assertFalse(bad["rms_rta_schedulable"])
        self.assertFalse(bad["edf_schedulable"])

    def test_dma_power_simulator(self):
        mod = load_module(
            "simulate_dma_power",
            "labs/lab-01-zero-cpu-dma-acquisition/scripts/simulate_dma_power.py",
        )
        rows = mod.simulate_modes(sample_rate_hz=10_000.0, half_buf_len=128)
        self.assertEqual(len(rows), 3)
        self.assertLess(rows[2]["wakeups_hz"], rows[1]["wakeups_hz"])
        self.assertLess(rows[2]["power_mw"], rows[0]["power_mw"])

    def test_fuzz_vectors_all_modes(self):
        mod = load_module(
            "generate_fuzz_vectors",
            "labs/lab-04-renode-automated-hil-ci/scripts/generate_fuzz_vectors.py",
        )
        rng = random.Random(99)
        for mode in mod.FAULT_MODES:
            for _ in range(50):
                frame, expected = mod.make_frame(rng, mode)
                self.assertEqual(mod.parse_frame(frame), expected, f"Failed on {mode}")

    def test_quantize_and_budget(self):
        mod = load_module(
            "quantize_and_budget",
            "labs/lab-05-sub-512kb-int8-inference/scripts/quantize_and_budget.py",
        )
        cfg = json.loads(
            (ROOT / "labs/lab-05-sub-512kb-int8-inference/config/model_budget.json").read_text(
                encoding="utf-8"
            )
        )
        fp32 = mod.analyze(cfg, 32, 32)
        int8 = mod.analyze(cfg, 8, 8)
        self.assertLess(int8["flash_kb"], fp32["flash_kb"])
        self.assertLess(int8["energy_uj"], fp32["energy_uj"])
        self.assertGreater(int8["sqnr_db"], 30.0)
        self.assertTrue(math.isinf(fp32["sqnr_db"]))

    def test_aegis_safety_shield_edge_cases(self):
        mod = load_module(
            "simulate_aegis",
            "labs/capstone-aegis-edge-node/scripts/simulate_aegis.py",
        )
        cfg = mod.ShieldConfig()
        u, ev = mod.filter_step(cfg, 1, 1, 2.0, 1.0, float("nan"))
        self.assertEqual(ev, "INVALID_INPUT")
        self.assertEqual(u, -4.0)

        u, ev = mod.filter_step(cfg, 1, 1, float("inf"), 0.0, 1.0)
        self.assertEqual(ev, "INVALID_INPUT")
        self.assertEqual(u, 0.0)

        u, ev = mod.filter_step(cfg, 20, 5, 2.0, 0.0, 3.0)
        self.assertEqual(ev, "WDT_TIMEOUT")
        self.assertEqual(u, 0.0)

        with tempfile.TemporaryDirectory() as tmp:
            out_csv = Path(tmp) / "traj.csv"
            res = mod.run_simulation(export_csv=out_csv)
            self.assertLessEqual(res["max_x"], cfg.x_max + 1e-2)
            self.assertTrue(out_csv.exists())
            self.assertGreater(len(out_csv.read_text(encoding="utf-8").splitlines()), 500)


if __name__ == "__main__":
    unittest.main()
