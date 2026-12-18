# Modül 7: Fiziksel Yapay Zeka, Otonomi ve Fonksiyonel Güvenlik

> *"Kontrol ve iletişim, hem canlı organizmada hem de makinede ayrılmaz bir bütündür."*
> — **Norbert Wiener**, *Cybernetics* (1948)

> *"Güvenlik, sistemin sonuna eklenen bir özellik değil; sistemin mimarisine dokunan bir değişmezdir (invariant)."*

---

## Öğrenme Hedefleri

1. Klasik durum kestirimi (**Kalman / Genişletilmiş Kalman Filtresi — EKF**) ile pekiştirmeli öğrenme (RL) veya derin öğrenme politikalarını hibrit bir döngüde birleştirmek.
2. **Kontrol Bariyer Fonksiyonları (CBF)** ile olasılıksal yapay zeka komutlarını matematiksel olarak güvenli küme içinde tutmak.
3. **ISO 26262** (ASIL A–D) ve **IEC 61508** (SIL 1–4) standartlarının temel kavramlarını (FTA, FMEA, bağımsız izleme, diagnostic coverage) uygulamak.
4. **Fail-Safe** ve **Fail-Operational** mimariler ile **Hardware Watchdog** ve **kara kutu (black-box)** kayıt sistemleri tasarlamak.

---

## 1. İki Katmanlı (Doer / Checker) Otonom Mimari

```text
  Sensörler (IMU, Kamera, LiDAR)
       │
       ├──▶ [DOER — Tier 2 SoC / AI]
       │      Olasılıksal politika (RL / Vision)
       │      Çıktı: Önerilen komut u_nom
       │                 │
       │                 ▼
       └──▶ [CHECKER — Tier 1 MCU / Deterministik]
              EKF + CBF Güvenlik Kafesi + Watchdog
              Çıktı: Güvenli komut u_safe ──▶ Aktüatörler
```

Bu mimari (Simplex Architecture / Doer-Checker), karmaşık yapay zeka modelini tek başına sertifikalandırma imkansızlığını aşar: Sertifikasyon ve formal doğrulama yükü **küçük, basit ve deterministik Checker katmanına** odaklanır.

---

## 2. Fail-Safe vs. Fail-Operational

* **Fail-Safe:** Hata anında sistemi en az enerjili güvenli duruma getirmek (ör. endüstriyel robot kolunun frenlerini kilitlemek, aracın durması).
* **Fail-Operational:** Hata anında sistemin kısıtlı da olsa çalışmaya devam etmesi zorunluluğu (ör. havadaki bir insansız hava aracının motorları kapatamaması, yedek kontrolcüye — dual/triple modular redundancy — geçmesi).

---

## Derinlemesine Notlar ve Bitirme Projesi

* **Teknik Not:** [Deterministik Güvenlik Kafesi ve Control Barrier Functions](notes/deterministic-safety-cage.md)
* **Bitirme Projesi:** [Capstone — Aegis-Edge Autonomous Node](../../labs/capstone-aegis-edge-node/README.md)
