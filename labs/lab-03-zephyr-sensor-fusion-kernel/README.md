# Lab 03: Zephyr RTOS Deterministik Sensör Füzyonu Çekirdeği

**İlgili Modül:** [Modül 3 — Gerçek Zamanlı İşletim Sistemleri (RTOS) ve Deterministik Zamanlama](../../modules/03-rtos-and-deterministic-scheduling/README.md)

## Amaç

**Zephyr RTOS** üzerinde üç farklı hızda çalışan sensör görevini (**IMU 1 kHz, Barometre 100 Hz, GPS 10 Hz**) Rate Monotonic Scheduling (RMS) öncelikleriyle ve **kilit-siz mesaj kuyruklarıyla (`k_msgq`)** birleştiren, dinamik bellek kullanmayan (`CONFIG_HEAP_MEM_POOL_SIZE=0`) deterministik bir telemetri çekirdeği kurmak.

## Görev ve Öncelik Tablosu (RMS)

*(Zephyr'de küçük sayı = yüksek öncelik)*

| Görev | Periyot ($T_i$) | Öncelik | Yığın (Stack) | Not |
| :--- | :---: | :---: | :---: | :--- |
| `imu_task` | `1 ms` (1 kHz) | `1` (En yüksek) | `1024 B` | En kısa periyot → RMS gereği en yüksek öncelik |
| `fusion_task` | Olay tabanlı | `2` | `2048 B` | `k_msgq` üzerinden örnekleri tüketip tamamlayıcı filtre uygular |
| `baro_task` | `10 ms` (100 Hz) | `3` | `1024 B` | İrtifa güncellemesi |
| `gps_task` | `100 ms` (10 Hz) | `4` (En düşük) | `1024 B` | Düşük hızlı konum paketi |

## Derleme ve QEMU ile Çalıştırma

```bash
west build -b qemu_cortex_m3 labs/lab-03-zephyr-sensor-fusion-kernel -t run
```
