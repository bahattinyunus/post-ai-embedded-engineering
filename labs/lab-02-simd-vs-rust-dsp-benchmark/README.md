# Lab 02: Skaler C vs. SIMD C++20 vs. `no_std` Embedded Rust DSP Benchmark

**İlgili Modül:** [Modül 2 — Modern Sistem Programlama (C++20 ve Embedded Rust)](../../modules/02-modern-systems-programming/README.md)

## Amaç

Aynı **sabit noktalı (Q15) FIR dijital filtreleme** algoritmasını üç farklı yaklaşımla yazıp:
1. CPU çevrim (cycle) sayısını (`DWT->CYCCNT`),
2. İkili dosya boyutunu (`.text` — `arm-none-eabi-size` / `cargo-bloat`),
3. Bellek güvenliği ve dinamik bellek kullanımını (`0 byte`)
karşılaştırmak.

## Dosyalar

* [c/fir_scalar.h](c/fir_scalar.h) & [c/fir_scalar.c](c/fir_scalar.c): Standart ANSI/C11 skaler Q15 FIR çekirdeği.
* [cpp/fir_simd.hpp](cpp/fir_simd.hpp): C++20 (`std::span`, `constexpr`) + ARM Cortex-M DSP (`__SMLAD`) / skaler fallback FIR çekirdeği.
* [tests/test_fir_equivalence.cpp](tests/test_fir_equivalence.cpp): C11 ve C++20 Q15 FIR çıktılarının bit düzeyinde (doygunluk ve 0-tap dahil) eşdeğerliğini doğrulayan host testi.
* [rust/Cargo.toml](rust/Cargo.toml) & [rust/src/lib.rs](rust/src/lib.rs): `#![no_std]`, sıfır-heap, taşma/doygunluk güvenli Q15 FIR kütüphanesi (host birim testli).

## Örnek Karşılaştırma Tablosu (Kendi Ölçümünüzü Doldurun)

| Uygulama | Derleyici Bayrakları | 256 Örnek × 32 Tap (Cycles) | `.text` (Bytes) | Heap |
| :--- | :--- | :---: | :---: | :---: |
| Skaler C11 | `-O3 -mcpu=cortex-m7` | `...` | `...` | `0` |
| SIMD C++20 (`__SMLAD`) | `-O3 -fno-exceptions -fno-rtti` | `...` | `...` | `0` |
| `no_std` Rust | `--release` (`opt-level = 3`) | `...` | `...` | `0` |
