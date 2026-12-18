# Lab 06: Sıfır Kopyalı (Zero-Copy) DMA-BUF NPU/GPU Görüntü Hattı

**İlgili Modül:** [Modül 6 — Heterojen Mimari ve Yüksek Performanslı Uç Sistemler (SoC & GPU)](../../modules/06-heterogeneous-soc-and-edge-linux/README.md)

## Amaç

![Naive CPU Copy vs. Zero-Copy DMA-BUF Pipeline](../../assets/images/zero-copy-dmabuf-pipeline.jpg)

Heterojen bir Edge SoC'ta (NVIDIA Jetson, Raspberry Pi 5 + Hailo, RK3588 vb.) kamera görüntüsünü CPU belleğine kopyalamadan **DMA-BUF / NVMM** üzerinden doğrudan donanım ölçekleyiciye ve hızlandırıcıya aktararak **uçtan uca `< 25 ms`** gecikme elde etmek.

## Dosyalar

* [pipelines/gstreamer_dmabuf.sh](pipelines/gstreamer_dmabuf.sh): NVIDIA Jetson (`NVMM`) ve genel Linux (`V4L2 + DMABuf`) için referans GStreamer boru hatları.
* [config/ros2_executor.yaml](config/ros2_executor.yaml): ROS 2 intra-process zero-copy ve gerçek zamanlı yürütücü yapılandırması.
* [scripts/latency_profiler.py](scripts/latency_profiler.py): Uçtan uca kare gecikmelerini (p50, p95, p99, max) hesaplayıp 25 ms hedefini doğrulayan betik.

## Çalıştırma

```bash
python labs/lab-06-zero-copy-npu-vision-pipeline/scripts/latency_profiler.py
```
