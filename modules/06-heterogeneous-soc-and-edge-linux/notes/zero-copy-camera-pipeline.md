# Sıfır Kopyalı (Zero-Copy) Kamera Boru Hattı (DMA-BUF)

## 1. Geleneksel (Kopyalı) Boru Hattı Neden Yavaştır?

1080p RGB888 bir kamera karesi $1920 \times 1080 \times 3 \approx 6.2\text{ MB}$ boyutundadır; 60 FPS'de saniyede **373 MB** ham veri akar. Saf bir OpenCV (`cv2.VideoCapture` → `cv2.resize` → `torch.tensor`) hattında aynı kare DRAM'de defalarca kopyalanır:

```text
CSI-2 Kamera → ISP (DMA) → Kernel RAM ──[copy 1]──▶ User-Space (OpenCV)
  ──[copy 2]──▶ CPU Resize/Color ──[copy 3]──▶ GPU/NPU DRAM
```

Bu 3 gereksiz kopya + CPU renk dönüşümü (NV12 → RGB) tek başına **15–25 ms** gecikme, yüksek CPU kullanımı ve DRAM bant genişliği tıkanması üretir.

---

## 2. DMA-BUF / NVMM ile Sıfır Kopya

Linux çekirdeğinin **DMA-BUF** alt sistemi, fiziksel olarak bitişik (veya IOMMU/SMMU ile eşlenmiş) tek bir bellek tamponunun yalnızca **dosya tanımlayıcısını (file descriptor — `fd`)** aygıtlar arasında paylaşır:

```text
CSI-2 Kamera → ISP ──(fd paylaşımı)──▶ Donanım Ölçekleyici (VIC/RGA)
  ──(fd paylaşımı)──▶ NPU / TensorRT ──▶ Sadece Bounding Box (1 KB) CPU'ya!
```

* **Bellek Kopyası:** `0 byte` (sadece 4 byte'lık `fd` geçer).
* **CPU Yükü:** Piksel işleme sıfıra iner; CPU yalnızca takip (tracking), ROS 2 karar ve güvenlik denetimi yapar.
