# Modül 4: Yapay Zeka Destekli Gömülü Geliştirme ve HIL Doğrulama

> *"Tanrı'ya güveniriz; diğer herkes veri getirmek zorundadır."*
> — **W. Edwards Deming**

---

## Öğrenme Hedefleri

1. LLM ajanlarına mikrodenetleyici **datasheet / reference manual** bağlamı vererek deterministik sürücü üretmek.
2. Üretilen kodu statik analiz (Clang-Tidy, Cppcheck, Rust Clippy/Miri) kapılarından geçirmek.
3. Fiziksel kart olmadan **Renode** ve **QEMU** ile donanım emülasyonu yapmak.
4. GitHub Actions üzerinde **Robot Framework** ve **hata enjeksiyonu (fault injection)** ile tam otomatik CI/CD HIL hattı kurmak.

---

## 1. AI Destekli Geliştirmede Yeni İş Akışı

```text
Datasheet (PDF/SVD)
   │
   ▼
LLM Ajanı (Yazmaç Haritası + Sürücü + Birim Test)
   │
   ▼
Statik Analiz (-Werror, clang-tidy, cppcheck, malloc yasağı)
   │
   ▼
Renode / QEMU Emülasyonu (10.000+ Fuzz / Fault Injection Vektörü)
   │
   ▼
Fiziksel HIL Test Düzeneği (PPK2 Güç + Mantık Analizörü)
```

---

## 2. Renode ile Sanal HIL

**Renode** (Antmicro), gerçek derlenmiş ELF ikili dosyanızı (ör. `zephyr.elf`) değiştirmeden CPU, RAM, Timer, SPI, I2C, UART ve özel sensör modelleriyle birlikte çalıştırır:
* **Deterministik Zaman:** Simülasyondaki her sanal milisaniye her çalıştırmada aynıdır; CI'da titrek (flaky) test oluşmaz.
* **Robot Framework Entegrasyonu:** `"Wait For Line On Uart"`, `"Execute Command"` gibi okunabilir adımlarla otomatik doğrulama.
* **Hata Enjeksiyonu:** SPI hattından aniden `0xFF` dönmesi, CRC bozulması veya I2C NACK durumları saniyeler içinde binlerce kez test edilebilir.

---

## Derinlemesine Notlar ve Laboratuvar

* **Teknik Not:** [Datasheet'ten Sürücüye Değerlendirme (Eval) Protokolü](notes/datasheet-to-driver-evals.md)
* **Uygulamalı Laboratuvar:** [Lab 04 — Renode Automated HIL CI](../../labs/lab-04-renode-automated-hil-ci/README.md)
