#!/usr/bin/env python3
"""Enforce AGENTS.md invariants and repository link integrity.

Checks:
1. Zero dynamic memory allocation in MCU code (Modules 1-5 & Capstone).
2. Zero direct vendor HAL includes in portable algorithm kernels.
3. Cache-line alignment on `.dma_buffer` declarations.
4. Valid relative Markdown links and image paths across the entire repo.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

MCU_CODE_DIRS = [
    ROOT / "labs" / "lab-01-zero-cpu-dma-acquisition" / "src",
    ROOT / "labs" / "lab-02-simd-vs-rust-dsp-benchmark" / "c",
    ROOT / "labs" / "lab-02-simd-vs-rust-dsp-benchmark" / "cpp",
    ROOT / "labs" / "lab-02-simd-vs-rust-dsp-benchmark" / "rust" / "src",
    ROOT / "labs" / "lab-03-zephyr-sensor-fusion-kernel" / "src",
    ROOT / "labs" / "capstone-aegis-edge-node" / "src",
]

C_CPP_HEAP_RE = re.compile(r"\b(malloc|calloc|realloc|free|new|delete)\s*(\(|\[)")
RUST_HEAP_RE = re.compile(r"\b(alloc::|Vec::new|Box::new|String::from)\b")
VENDOR_HAL_RE = re.compile(
    r'#\s*include\s*[<"](stm32[a-z0-9_]*_hal\.h|nrfx_[a-z0-9_]*\.h|esp_[a-z0-9_]*\.h|driver/[a-z0-9_]*\.h)[>"]'
)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def strip_c_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r"//.*", "", text)
    return text


def check_mcu_invariants() -> list[str]:
    errors: list[str] = []
    for d in MCU_CODE_DIRS:
        if not d.exists():
            continue
        for path in sorted(d.rglob("*")):
            if not path.is_file():
                continue
            raw = path.read_text(encoding="utf-8")
            rel = path.relative_to(ROOT).as_posix()
            if path.suffix in {".c", ".h", ".cpp", ".hpp"}:
                cleaned = strip_c_comments(raw)
                for m in C_CPP_HEAP_RE.finditer(cleaned):
                    errors.append(f"[HEAP] {rel}: forbidden dynamic allocation token '{m.group(1)}'")
                for m in VENDOR_HAL_RE.finditer(cleaned):
                    errors.append(f"[HAL] {rel}: direct vendor HAL include '{m.group(1)}'")
                if 'section(".dma_buffer")' in cleaned and "aligned(" not in cleaned:
                    errors.append(f"[DMA] {rel}: .dma_buffer section missing explicit aligned(...) attribute")
            elif path.suffix == ".rs":
                cleaned = strip_c_comments(raw)
                for m in RUST_HEAP_RE.finditer(cleaned):
                    errors.append(f"[HEAP] {rel}: forbidden Rust heap token '{m.group(1)}'")
    return errors


def check_markdown_links() -> list[str]:
    errors: list[str] = []
    for md in sorted(ROOT.rglob("*.md")):
        if ".git" in md.parts:
            continue
        content = md.read_text(encoding="utf-8")
        # Ignore fenced code blocks
        content = re.sub(r"```.*?```", "", content, flags=re.DOTALL)
        rel_md = md.relative_to(ROOT).as_posix()
        for m in MD_LINK_RE.finditer(content):
            target = m.group(1).strip()
            if not target or target.startswith(("#", "http://", "https://", "mailto:", "file://")):
                continue
            # Strip optional title and anchor
            target_path = target.split()[0].split("#")[0]
            if not target_path:
                continue
            resolved = (md.parent / unquote(target_path)).resolve()
            if not resolved.exists():
                errors.append(f"[LINK] {rel_md}: broken relative target '{target}'")
    return errors


def main() -> int:
    errors = []
    errors.extend(check_mcu_invariants())
    errors.extend(check_markdown_links())

    if errors:
        print(f"[FAIL] Found {len(errors)} invariant violation(s):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("[OK] All AGENTS.md invariants (zero-heap, vendor-HAL isolation, DMA alignment, Markdown links) passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
