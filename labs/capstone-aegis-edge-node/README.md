# Bitirme Projesi (Capstone): Aegis-Edge Otonom Düğümü

**İlgili Modül:** [Modül 7 — Fiziksel Yapay Zeka, Otonomi ve Fonksiyonel Güvenlik](../../modules/07-physical-ai-and-functional-safety/README.md)

## Vizyon

**Aegis-Edge**, olasılıksal bir yapay zeka politikasının (**Doer**) ürettiği komutları, klasik ve deterministik bir **Control Barrier Function (CBF) güvenlik kafesi** (**Checker**) ile koruyan; dinamik bellek kullanmayan, **watchdog** denetimli ve **kara kutu (black-box) dairesel kayıt** yeteneğine sahip uçtan uca otonom uç düğüm referans mimarisidir.

```text
  Gürültülü Sensör (x, v) ──▶ [AI Politikası (u_nom)]  (OOD/hatalı olabilir!)
             │                         │
             ▼                         ▼
      ┌────────────────────────────────────────┐
      │   Aegis Deterministic Safety Shield    │
      │  • CBF Sınır Koruması (x <= x_max)     │
      │  • Watchdog Zaman Aşımı (Fail-Safe)    │
      │  • Aktüatör Hız/İvme Sınırlandırma     │
      │  • Black-Box Dairesel Olay Kaydı       │
      └────────────────────────────────────────┘
                         │
                         ▼
                  u_safe ──▶ Aktüatör
```

## Dosyalar

* [src/safety_shield.h](src/safety_shield.h) & [src/safety_shield.c](src/safety_shield.c): Sıfır-heap, MCU'ya hazır C11 CBF güvenlik kafesi + watchdog + sabit boyutlu kara kutu dairesel tamponu.
* [scripts/simulate_aegis.py](scripts/simulate_aegis.py): Yapay zeka politikasının bilerek **duvara tam gaz (OOD saldırısı)** komutu ürettiği ve watchdog'un koptuğu senaryolarda Aegis-Edge güvenlik kafesinin fiziksel sınırı (`x <= 10.0 m`) nasıl koruduğunu kanıtlayan Python simülasyonu.

## Simülasyonu Çalıştırma

```bash
python labs/capstone-aegis-edge-node/scripts/simulate_aegis.py
```
