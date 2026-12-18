# Modül 6: Heterojen Mimari ve Yüksek Performanslı Uç Sistemler (SoC & GPU)

> *"Bu dildeki en tehlikeli cümle şudur: 'Biz bunu hep böyle yaptık.'"*
> — **Grace Hopper**

---

## Öğrenme Hedefleri

1. **Yocto Project** ve **Buildroot** ile gereksiz paketlerden arındırılmış, tekrarlanabilir (reproducible) Embedded Linux imajları tasarlamak.
2. **`PREEMPT_RT`** gerçek zamanlı çekirdek yaması ile Linux'ta en kötü durum uyanma gecikmesini (wakeup latency) `cyclictest` ile ölçmek.
3. **DMA-BUF / NVMM** kullanarak CPU-GPU-NPU arasında **sıfır kopyalı (zero-copy)** kamera ve sensör boru hatları (GStreamer) kurmak.
4. **ROS 2** deterministik yürütücüleri (executors), **intra-process zero-copy** iletişim ve termal yönetim (DVFS / throttling) ilkelerini uygulamak.

---

## 1. Yocto Project vs. Buildroot

| Özellik | Buildroot | Yocto Project |
| :--- | :--- | :--- |
| **Öğrenme Eğrisi** | Düşük (Makefile + Kconfig) | Yüksek (BitBake, katmanlar, reçeteler) |
| **Derleme Hızı** | Hızlı | İlk derleme yavaş (sstate-cache ile hızlı) |
| **Paket Yönetimi & SBOM** | Minimal, tek parça kök dosya sistemi | Zengin, endüstriyel SBOM/CVE/OTA (Mender/RAUC) |
| **Ne Zaman Seçilmeli?** | Hızlı prototip, küçük tek amaçlı cihaz | Otomotiv, havacılık, uzun ömürlü ürün aileleri |

---

## 2. `PREEMPT_RT` ve Determinizm

Standart Linux çekirdeği **ortalama verimliliği (throughput)** optimize eder; gerçek zamanlı sistemler ise **en kötü durum gecikmesini (tail latency / p99.99)** optimize eder.
* `PREEMPT_RT`, çekirdek içi kesme işleyicilerini zamanlanabilir iş parçacıklarına (threaded IRQs) ve spinlock'ları öncelik kalıtımlı uyuyabilen mutex'lere (`rt_mutex`) dönüştürür.
* **İzolasyon:** Kritik kontrol görevleri `isolcpus` / `cpuset` ile ayrı bir CPU çekirdeğine sabitlenir (`taskset` / `chrt -f 90`).

---

## 3. Termal Yönetim ve DVFS

Bir Jetson veya RK3588 kartı soğukken **20 ms**'de çıkarım yapabilir; ancak 10 dakika sonra çekirdek sıcaklığı 85°C'ye ulaştığında DVFS frekansı düşürür (**thermal throttling**) ve gecikme aniden **45 ms**'ye fırlar. Üretim testleri mutlaka **termal denge (thermal soak)** altında yapılmalıdır.

---

## Derinlemesine Notlar ve Laboratuvar

* **Teknik Not:** [Sıfır Kopyalı (Zero-Copy) Kamera Boru Hattı](notes/zero-copy-camera-pipeline.md)
* **Uygulamalı Laboratuvar:** [Lab 06 — Zero-Copy NPU Vision Pipeline](../../labs/lab-06-zero-copy-npu-vision-pipeline/README.md)
