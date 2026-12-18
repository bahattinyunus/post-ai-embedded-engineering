# Lab 05: 512 KB Altı INT8/INT4 Model Bütçeleme ve Çıkarım

**İlgili Modül:** [Modül 5 — Uç Yapay Zeka (Edge AI) ve Model Sıkıştırma Mühendisliği](../../modules/05-edge-ai-and-model-compression/README.md)

## Amaç

Örnek bir akustik/görüntü sınıflandırma CNN mimarisinin **FP32, INT8 ve INT4** formatlarındaki:
1. Parametre sayısını ve **Flash ağırlık boyutunu**,
2. **Zirve aktivasyon belleğini (Peak Tensor Arena SRAM)**,
3. Toplam **MACs** ve tahmini MCU çıkarım gecikmesini (ms)
hesaplayıp **512 KB SRAM** (sistem payı düşüldükten sonra `288 KB` kullanılabilir arena) ve `15 ms` sınırlarına sığıp sığmadığını doğrulamak.

## Çalıştırma (Saf Python — Harici Paket Gerektirmez)

```bash
python labs/lab-05-sub-512kb-int8-inference/scripts/quantize_and_budget.py
```

`config/model_budget.json` içindeki katman kanal sayılarını (`out_c`) veya budama oranını (`pruning_ratio`) değiştirerek yapısal budamanın SRAM ve gecikmeye etkisini gözlemleyin.
