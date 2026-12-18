# Modül 2: Modern Sistem Programlama (C++20 ve Embedded Rust)

> *"Erken optimizasyon, programlamadaki tüm kötülüklerin (veya en azından çoğunun) köküdür — ancak gömülü sistemlerde bellek düzenini bilmemek felaketin kendisidir."*
> — **Donald Knuth**'un uyarısının sistem programlama karşılığı

---

## Öğrenme Hedefleri

1. **Sıfır maliyetli soyutlamaları (zero-cost abstractions)** C++20 (`constexpr`, `std::span`, `concepts`) ve `no_std` Rust ile uygulamak.
2. Dinamik bellek tahsisi (`heap`) olmadan deterministik veri yapıları tasarlamak.
3. Kayan nokta birimi (FPU) olmayan veya güç kısıtlı işlemcilerde **sabit noktalı (fixed-point Q15/Q31)** aritmetik ve doygunluk (saturation) kullanmak.
4. ARM CMSIS-DSP / Helium (MVE) / NEON SIMD vektör komutlarıyla sinyal işleme çekirdeklerini hızlandırmak.

---

## 1. C++20 ile Güvenli Gömülü Soyutlamalar

Gömülü dünyada "C++ yavaştır ve şişkindir" efsanesi genellikle şu iki özelliğin kapatılmamasından kaynaklanır:
* `-fno-exceptions` (deterministik olmayan yığın çözme — stack unwinding — yok)
* `-fno-rtti` (çalışma zamanı tip bilgisi tablosu yok)

Bunlar kapatıldığında C++20, C ile aynı makine kodunu üretip çok daha güçlü derleme zamanı garantileri sunar:
* **`std::span<const int16_t>`:** İşaretçi + uzunluk çiftini tek güvenli tipte taşır; sınır hatasını azaltır.
* **`constexpr` / `consteval`:** FIR filtre katsayılarını veya sinüs arama tablolarını (LUT) çalışma zamanında değil **derleme zamanında** hesaplayıp Flash'a (`.rodata`) gömer.
* **Şablon Tabanlı HAL:** Sanal fonksiyon (`virtual` / vtable) dolaylı çağrı maliyeti olmadan donanım arayüzü soyutlar.

---

## 2. `no_std` Embedded Rust

Rust, çöp toplayıcı (GC) olmadan bellek güvenliğini ve veri yarışı (data race) yokluğunu **derleme zamanında** (borrow checker) garanti eder:
* **`#![no_std]`:** İşletim sistemi ve `std` kütüphanesi olmadan yalnızca `core` ile derleme.
* **Typestate Pattern:** Bir GPIO pinini veya SPI çevre birimini yapılandırmadan (ör. `Disabled` → `Enabled`) kullanmayı **derleme hatasına** dönüştürür.
* **`embedded-hal` & `embassy-rs`:** Tek bir sensör sürücüsünü STM32, nRF52, ESP32 veya RISC-V üzerinde sıfır değişiklikle çalıştırma.

---

## 3. Sabit Noktalı (Q15) Aritmetik ve SIMD

`Q15` formatı, `[-1.0, +0.999969]` aralığındaki sayıları 16-bit işaretli tamsayıda (`int16_t`) saklar:
* Ölçekleme faktörü: $2^{15} = 32768$.
* İki `Q15` sayının çarpımı `Q30` (`int32_t`) üretir; akümülatörde (`int32_t` veya `int64_t`) toplanır ve sonunda `>> 15` kaydırılıp `[-32768, 32767]` aralığına doygunlaştırılır (`SSAT`).
* **SIMD (Single Instruction, Multiple Data):** ARM Cortex-M4/M7'deki `__SMLAD` komutu tek saat çevriminde **iki** 16-bit çarpma-toplama (MAC) yapar; Cortex-M55 Helium (MVE) bunu **128-bit vektör** düzeyine (8× INT16) çıkarır.

---

## Derinlemesine Notlar ve Laboratuvar

* **Teknik Not:** [Çöp Toplayıcı (GC) Olmadan Bellek Güvenliği](notes/memory-safety-without-gc.md)
* **Uygulamalı Laboratuvar:** [Lab 02 — SIMD vs. Rust DSP Benchmark](../../labs/lab-02-simd-vs-rust-dsp-benchmark/README.md)
