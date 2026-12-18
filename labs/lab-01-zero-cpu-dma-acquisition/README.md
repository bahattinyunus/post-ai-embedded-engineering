# Lab 01: Zero-CPU DMA + Timer Veri Toplama

**İlgili Modül:** [Modül 1 — Modern Bilgisayar Mimarisi ve Donanım Fiziği](../../modules/01-computer-architecture-physics/README.md)

## Amaç

CPU çekirdeğini mümkün olduğunca **uyku modunda (`WFI`)** tutarak, yalnızca donanım zamanlayıcısı (`TIM`), ADC ve çift tamponlu (**ping-pong / circular DMA**) denetleyici üzerinden **10 kHz** hızında deterministik sensör verisi toplamak; polling yaklaşımıyla CPU kullanımı ve güç tüketimini (mW) karşılaştırmak.

## Mimari

![Zero-CPU DMA Ping-Pong Acquisition](../../assets/images/zero-cpu-dma-architecture.jpg)

```text
TIM2 TRGO (10 kHz) ──▶ ADC1 Dönüşüm ──▶ DMA1 Stream0 (Circular)
                                             │
                      ┌──────────────────────┴──────────────────────┐
                      ▼                                             ▼
            Buffer A [0..127]                              Buffer B [128..255]
           (Half-Transfer IRQ)                            (Transfer-Complete IRQ)
                      │                                             │
                      └──────────────▶ CPU WFI'dan uyanır ◀─────────┘
                                      (D-Cache Invalidate + İşle)
```

## Dosyalar

* [src/main.c](src/main.c): STM32/Cortex-M tarzı, donanım kancaları (hooks) soyutlanmış çift tamponlu DMA iskeleti (sıfır dinamik bellek, 32-byte önbellek hizalı tampon, yarışmasız `WFI` uyku döngüsü ve tamsayı `isqrt64` tabanlı RMS hesabı).
* [scripts/simulate_dma_power.py](scripts/simulate_dma_power.py): Polling vs. örnek başına IRQ vs. Ping-Pong DMA + WFI uyanma frekansı ve güç tüketimi simülatörü.
* [CMakeLists.txt](CMakeLists.txt): Host/cross-compile için CMake yapılandırması.

## Deney Adımları

1. `src/main.c` içindeki `hal_init_*` ve `hal_invalidate_dcache` kancalarını hedef kartınıza (ör. STM32 NUCLEO-H743ZI2 veya F446RE) bağlayın.
2. **Temel Ölçüm (Polling):** Aynı 10 kHz örneklemeyi `while` döngüsüyle çalıştırıp PPK2 veya ampermetre ile ortalama akımı kaydedin.
3. **DMA + WFI Ölçümü:** Çift tamponlu DMA + `__WFI()` modunu çalıştırın.
4. İşleme bloğunun başında/sonunda bir GPIO pinini toggle edip mantık analizöründe **CPU aktif görev döngüsünü (duty cycle)** ölçün.

## Kabul Kriterleri (Kanıt Tablosu)

| Metrik | Hedef | Ölçülen |
| :--- | :--- | :--- |
| Örnekleme Frekansı | `10.0 kHz` (jitter `< 1 µs`) | `...` |
| CPU Aktif Süresi (Duty Cycle) | `< %10` | `...` |
| Dinamik Bellek (`malloc`) | `0 byte` | `0 byte` |
| Önbellek Hizalama (`DMA_BUF`) | `32 byte` (`alignas(32)`) | `...` |
