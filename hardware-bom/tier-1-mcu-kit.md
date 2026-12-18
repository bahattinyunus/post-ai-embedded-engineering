# Tier 1: Ev Laboratuvarı MCU ve Ölçüm Kiti (Modül 1–5 & 7)

> *"Yapay zeka sürücü kodunu yazabilir; ama SPI saat hattındaki yansımayı ve uyku modundaki 2 mA'lik kaçağı yalnızca ölçüm aletiyle görürsünüz."*

Bu kit, Modül 1'den Modül 5'e kadar tüm mikrodenetleyici (MCU), RTOS, Embedded Rust ve TinyML laboratuvarlarını gerçekleştirmek için önerilen **düşük maliyetli, yüksek öğreticilikte** donanım listesidir.

---

## 1. Ana Geliştirme Kartları (Birini Seçin)

| Rol | Önerilen Kart | Mimari & Bellek | Neden Bu Kart? | Yaklaşık Bütçe (USD) |
| :--- | :--- | :--- | :--- | :--- |
| **Birincil (Önerilen)** | **STM32 NUCLEO-H743ZI2** veya **NUCLEO-U575ZI-Q** | Cortex-M7 (480 MHz, 1 MB SRAM) veya Cortex-M33 (160 MHz, 786 KB SRAM) | D-Cache, DMA, MPU, düşük güç modları ve Zephyr + Rust desteği mükemmeldir. | \$25 – \$35 |
| **Rust & Zephyr Alternatifi** | **Nordic nRF52840-DK** veya **nRF5340-DK** | Cortex-M4F / Çift Cortex-M33 | `embassy-rs` ve Zephyr RTOS ekosisteminin altın standardı; dahili J-Link hata ayıklayıcı. | \$45 – \$55 |
| **Bütçe Dostu Başlangıç** | **STM32 NUCLEO-F446RE** veya **ESP32-S3-DevKitC** | Cortex-M4F (128 KB SRAM) / Xtensa LX7 (AI SIMD, 512 KB SRAM) | Lab 01–04 ve küçük INT8 modeller için erişilebilir başlangıç noktası. | \$10 – \$18 |
| **Yeni Nesil MCU + NPU** | **Alif Ensemble DevKit** veya **Himax Grove Vision AI V2** | Cortex-M55 + Ethos-U55 NPU | Gerçek miliwatt seviyesinde NPU hızlandırma (Modül 5 ileri seviye). | \$15 – \$60 |

---

## 2. Ölçüm ve Hata Ayıklama Cihazları (Kritik Yatırım)

| Cihaz | Önerilen Model | Kullanıldığı Laboratuvar | Neden Gerekli? | Yaklaşık Bütçe (USD) |
| :--- | :--- | :--- | :--- | :--- |
| **Mantık Analizörü** | 24 MHz 8-Kanal USB (PulseView/sigrok) veya **Saleae Logic 8** | Lab 01, 03, 04 | SPI/I2C/UART paketlerini ve GPIO zamanlama darbelerini (ISR latency) görmek için. | \$12 (klon) / \$400+ (pro) |
| **Güç Profilleyici** | **Nordic Power Profiler Kit II (PPK2)** | Lab 01, 05 | 200 nA – 1 A aralığında 100 kHz örnekleme; uyku modu ve çıkarım enerjisini (mJ) ölçer. | \$90 – \$100 |
| **Hata Ayıklayıcı (Probe)** | **Raspberry Pi Debug Probe** veya **ST-LINK/V3** | Tümü | SWD üzerinden `probe-rs` / `openocd` / GDB ile kesme noktası ve RTT/SWO loglama. | \$12 – \$25 |
| **Osiloskop (Opsiyonel)** | **Rigol DHO804** veya **FNIRSI / Hantek** | Modül 1 | Analog sensör gürültüsü, güç hattı dalgalanması (ripple) ve yükselen kenar (rise time). | \$100 – \$400 |

---

## 3. Sensörler ve Aktüatörler (Modül 3, 5 ve Capstone)

| Bileşen | Örnek Çip / Modül | Arayüz | Kullanım Amacı |
| :--- | :--- | :--- | :--- |
| **6-Eksen IMU** | ICM-42688-P veya MPU-6050 | SPI (önerilen) / I2C | Lab 03'te 1 kHz titreşim/ivme ve yönelim füzyonu. |
| **Barometre** | BMP390 veya BME280 | SPI / I2C | Lab 03'te 100 Hz irtifa kestirimi. |
| **PDM / I2S Mikrofon** | INMP441 | I2S (DMA) | Lab 05'te akustik anomali veya anahtar kelime tespiti. |
| **GPS Modülü (Opsiyonel)** | u-blox NEO-M8N / NEO-M9N | UART (DMA) | Lab 03'te 10 Hz konum güncellemesi (veya Renode/UART simülasyonu). |
| **Aktüatör / Yük** | SG90 Servo veya DC Motor + L298N/DRV8833 | PWM | Capstone projesinde güvenlik kafesi altında fiziksel tepki testi. |

---

## 4. Donanımsız Başlangıç (Zero-Hardware Path)

Bütçe ayırmadan önce şu ücretsiz araçlarla Modül 1–5'in büyük bölümünü tamamlayabilirsiniz:
* **Renode** (Lab 04): STM32 ve RISC-V kartlarının sanal ortamda çalıştırılması ve hata enjeksiyonu.
* **QEMU (`qemu-system-arm`)**: Zephyr RTOS ve Cortex-M/R uygulamalarının host üzerinde testi.
* **Python 3.12**: Lab 05 (SRAM bütçe ve kuantizasyon analizi) ve Capstone (CBF güvenlik kafesi simülasyonu).
