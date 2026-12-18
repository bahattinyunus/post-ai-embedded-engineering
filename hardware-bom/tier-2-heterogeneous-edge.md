# Tier 2: Heterojen Edge SoC ve Sensör Füzyonu Kiti (Modül 6–7)

> *"Heterojen sistemlerde darboğaz çoğu zaman GPU'nun kendisi değil, kameradan gelen her karenin CPU belleğine gereksiz yere kopyalanmasıdır."*

Bu liste, **Modül 6 (Embedded Linux, PREEMPT_RT, DMA-BUF, ROS 2)** ve ileri seviye görüntü/LiDAR destekli **Capstone** uygulamaları için önerilen heterojen (CPU + GPU/NPU + ISP) uç bilişim donanımlarını içerir.

---

## 1. Ana Uç Bilişim Kartları (Birini Seçin)

| Seçenek | Platform | Hesaplama & Hızlandırıcı | Bellek | Neden Bu Platform? | Yaklaşık Bütçe (USD) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Endüstri Standardı** | **NVIDIA Jetson Orin Nano Super Dev Kit** | 6-çekirdek Cortex-A78AE + Ampere GPU (1024 CUDA, ~67 TOPS INT8) | 8 GB LPDDR5 (birleşik) | TensorRT, DeepStream, NVMM zero-copy, ROS 2 Isaac ekosistemi. | \$249 |
| **Güç Verimli NPU** | **Raspberry Pi 5 + AI Kit / AI HAT+ (Hailo-8L/8)** | 4-çekirdek Cortex-A76 + Hailo NPU (13–26 TOPS) | 8 GB LPDDR4X | Düşük güç tüketimi, güçlü Yocto/Buildroot ve V4L2/DMA-BUF topluluğu. | \$130 – \$190 |
| **Açık Kaynak & Fiyat/Perf.** | **Orange Pi 5 Plus / Radxa Rock 5B (RK3588)** | Cortex-A76/A55 + 6 TOPS NPU (RKNN) | 8–16 GB | Mainline Linux, RGA donanım ölçekleyici ve RKNN-Toolkit deneyimi. | \$120 – \$170 |
| **Yocto/Buildroot Başlangıç** | **Raspberry Pi CM4 / BeagleBone AI-64** | Cortex-A72 / TDA4VM (C7x DSP + MMA) | 4 GB | Minimal özel Linux imajı ve `PREEMPT_RT` yaması öğrenmek için ideal. | \$80 – \$190 |

---

## 2. Görüntü ve Çevre Algılama Donanımları

| Bileşen | Örnek Model | Arayüz | Mühendislik Notu |
| :--- | :--- | :--- | :--- |
| **MIPI CSI-2 Kamera** | Sony IMX219 veya IMX477 (Raspberry Pi HQ) | MIPI CSI-2 | USB kameraların aksine doğrudan ISP ve **DMA-BUF** üzerinden sıfır kopyalı aktarım sağlar. |
| **Global Shutter Kamera (İleri)** | Sony IMX296 / Arducam OV9281 | MIPI CSI-2 | Hızlı hareket eden robotlarda *rolling shutter* bozulmasını önler. |
| **Derinlik Kamerası (Opsiyonel)** | Intel RealSense D435i | USB 3.2 | RGB-D + dahili IMU ile görsel-ataletsel odometri (VIO) ve ROS 2 füzyonu. |
| **CAN-FD / Seri Köprü** | USB-CAN (CANable / PEAK PCAN) | CAN-FD | Tier 2 (SoC — yüksek seviye AI) ile Tier 1 (MCU — deterministik güvenlik kafesi) arası haberleşme. |

---

## 3. Termal, Güç ve Ağ Altyapısı

* **Aktif Soğutma + Termal İzleme:** Sürekli çıkarım altında **thermal throttling** (termal kısılma) yaşanmaması için PWM fanlı soğutucu; `tegrastats` veya `vcgencmd` ile sıcaklık/frekans günlüğü.
* **Yüksek Dayanımlı Depolama:** Yocto/ROS 2 geliştirme için microSD yerine **NVMe SSD** (PCIe/M.2).
* **Güç Ölçer:** Harici USB-C PD / DC Wattmetre (INA219/INA226 veya priz tipi ölçer) ile **FPS / Watt** ve **TOPS / Watt** verimlilik doğrulaması.
