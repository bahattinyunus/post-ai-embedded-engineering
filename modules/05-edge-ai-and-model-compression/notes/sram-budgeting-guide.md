# 512 KB Altı SRAM Bütçeleme Rehberi (Flash vs. Peak Tensor Arena)

Edge AI'da yeni başlayanların en sık yaptığı hata, yalnızca **model dosya boyutuna (Flash)** bakmaktır. Oysa bir MCU'da modeli patlatan asıl darboğaz genellikle **ağırlıklar değil, ara aktivasyonların tutulduğu SRAM (Tensor Arena)** miktarıdır!

---

## 1. İki Farklı Bellek Bütçesi

| Bellek | İçerik | Hesaplama |
| :--- | :--- | :--- |
| **Flash (`.rodata`)** | Model ağırlıkları + bias + quantization scale + runtime kodu | $\sum (\text{parametre}_i \times \text{bit}_i / 8)$ |
| **SRAM (Tensor Arena)** | Aynı anda canlı kalması gereken **girdi + çıktı** aktivasyon tensörlerinin toplamı (ve varsa scratch buffer) | $\max_l \left( \text{size}(x_l) + \text{size}(y_l) + \text{scratch}_l \right)$ |

*(Not: ResNet/MobileNet gibi artık bağlantılı — skip/residual connection — ağlarda, önceki katmanın tensörü toplama noktasına kadar bellekte **canlı** tutulmak zorunda olduğu için zirve SRAM artar!)*

---

## 2. Örnek: 512 KB SRAM Bölüşümü (Gerçekçi Bir Sistem)

512 KB fiziksel SRAM'in tamamı ML modeline ait **değildir**:

| Bileşen | Ayrılan SRAM |
| :--- | :---: |
| RTOS Çekirdeği + Görev Yığınları (Stacks) | ~64 KB |
| DMA Sensör Tamponları (Çift tampon, ses/kamera) | ~64 KB |
| Haberleşme Yığını (UART/CAN/BLE/Telemetri) | ~32 KB |
| ML Runtime Metadata & Güvenlik Payı (%15) | ~64 KB |
| **Kullanılabilir Peak Tensor Arena** | **~288 KB** |

---

## 3. Zirve SRAM'i Düşürme Teknikleri (MCUNet Yaklaşımı)

1. **Patch-Based (Parça Tabanlı) Çıkarım:** İlk katmandaki devasa $224 \times 224$ aktivasyon haritasını tümüyle SRAM'de tutmak yerine resmi küçük örtüşen karelere (patch) bölerek ilk birkaç katmanı ardışık çalıştırmak (MCUNetV2).
2. **In-Place Operasyonlar:** ReLU, Clamp veya eleman bazlı toplama işlemlerini yeni tampon açmadan girdi tamponunun üzerine yazmak.
3. **Çözünürlük & Kanal Dengesi:** İlk iki katmanda hızlı uzamsal daraltma (`stride=2`) uygulamak, zirve SRAM'i 4 katına kadar düşürür.
