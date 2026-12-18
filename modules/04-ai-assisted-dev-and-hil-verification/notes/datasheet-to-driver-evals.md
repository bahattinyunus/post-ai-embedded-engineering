# Datasheet'ten Sürücüye Değerlendirme (Eval) Protokolü

LLM'ler bir sensörün veya MCU'nun sürücüsünü etkileyici bir hızla yazabilir; ancak **halüsinasyonlu bir yazmaç adresi** veya **ters çevrilmiş bir bit maskesi** gerçek donanımda sessiz arızaya yol açar. Bu protokol, üretilen sürücüleri ölçülebilir kriterlerle değerlendirir.

---

## 1. Eval Skor Kartı (Rubrik)

| Kategori | Ağırlık | Doğrulama Yöntemi |
| :--- | :---: | :--- |
| **Yazmaç Doğruluğu** | %25 | SVD/Datasheet adres & reset değeri karşılaştırması (otomatik tablo kontrolü) |
| **Zamanlama & Durum Makinesi** | %20 | Başlatma gecikmesi (`t_POR`), `WHO_AM_I` kontrolü, zaman aşımı (timeout) |
| **Hata Dayanıklılığı (Fault Injection)** | %25 | Bozuk CRC, `0x00`/`0xFF` kilitli hat, NACK, eksik paket → çökme yok, güvenli hata kodu |
| **Bellek & Determinizm** | %15 | `0` dinamik bellek, ISR-safe tasarım, `-Wall -Wextra -Werror` |
| **Taşınabilirlik** | %15 | Donanım soyutlama arayüzü (Device Tree / `embedded-hal` / mock bus) |

---

## 2. Sık Görülen LLM Sürücü Halüsinasyonları

1. **Bit Sırası (Endianness) Karışıklığı:** 16-bit veya 24-bit sensör verisinde MSB/LSB birleştirmesinin ters yazılması.
2. **İki'ye Tümleyen (Two's Complement) Eksikliği:** Negatif ivme/sıcaklık değerlerinin `uint16_t` olarak taşması.
3. **Sonsuz `while` Beklemesi:** `while (!(SPI1->SR & SPI_SR_RXNE));` satırında zaman aşımı (timeout) sayacı olmaması → sensör kablosu çıkınca tüm sistemin kilitlenmesi.
4. **Reserved Bitlerin Ezilmesi:** Yazmaçtaki ayrılmış (reserved) bitlerin datasheet'in aksine `0` ile üzerine yazılması (read-modify-write yapılmaması).

---

## 3. Altın Kural

Bir LLM ajanından sürücü isterken isteme (prompt) mutlaka şunu ekleyin:
> *"Sürücüyle birlikte, her yazmaç adresini datasheet sayfa numarasıyla eşleyen bir tablo ve en az 5 hata enjeksiyonu senaryosunu (timeout, CRC hatası, all-zero, all-ones, beklenmeyen WHO_AM_I) kapsayan mock-bus testi üret."*
