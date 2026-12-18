# AGENTS.md — Deterministik Gömülü Geliştirme Protokolü

> *"Hata ayıklamak, en baştan kodu yazmaktan iki kat daha zordur."* — **Brian W. Kernighan**

Bu belge, `post-ai-embedded-engineering` deposuna katkıda bulunan **otonom kodlama ajanları** (LLM'ler) ve **insan mühendisler** için bağlayıcı mühendislik sözleşmesidir. Amaç; hızla üretilen sözdiziminin gömülü sistemlerdeki **determinizm, bellek güvenliği ve donanım taşınabilirliği** ilkelerini bozmasını engellemektir.

---

## 1. Değiştirilemez Kırmızı Çizgiler (Hard Invariants)

1. **Dinamik Bellek Tahsisi Yasağı (Modül 1–5 & Capstone MCU Kodu):**
   * Çalışma zamanında `malloc`, `calloc`, `realloc`, `free`, C++ `new`/`delete` veya Rust `alloc` (ör. `Vec`, `Box`, `String`) kullanımı **kesinlikle yasaktır**.
   * Tüm tamponlar derleme zamanında statik olarak ayrılmalıdır (C'de `static` diziler, C++'ta `std::array`, Rust'ta `heapless::Vec` veya sabit boyutlu dilimler).
2. **Kesme Servis Rutini (ISR) Disiplini:**
   * ISR içinde bloklayıcı hiçbir RTOS çağrısı (ör. `k_mutex_lock(..., K_FOREVER)`), yoğun kayan noktalı hesaplama, `printf` veya bekleme döngüsü (`busy-wait`) bulunamaz.
   * ISR yalnızca bayrak set etmeli, donanım kesme bitini temizlemeli ve veriyi kilit-siz (lock-free) bir kuyruğa (`k_msgq`, ring buffer) veya semafora aktarmalıdır.
3. **Önbellek Tutarlılığı (Cache Coherency) Farkındalığı:**
   * DMA tarafından yazılan veya okunan tüm tamponlar, önbellek satır boyutuna (genellikle 32 byte — `aligned(32)`) hizalanmalıdır.
   * D-Cache etkin işlemcilerde (Cortex-M7/M55/M85) DMA okumasından önce `Invalidate`, DMA yazmasından önce `Clean` yapılmalı veya tampon MPU üzerinden `Non-Cacheable` bölgeye yerleştirilmelidir.
4. **Donanım Bağımsızlık Kuralı:**
   * Algoritma ve kontrol mantığı çekirdekleri (ör. FIR filtresi, EKF, CBF güvenlik kafesi) belirli bir çip üreticisinin HAL başlıklarını (`stm32h7xx_hal.h` vb.) doğrudan `#include` etmemelidir.
   * Donanım erişimi Zephyr Device Tree, C++ `constexpr` arayüzleri veya Rust `embedded-hal` trait'leri arkasına gizlenmelidir.
5. **Doğrulama Olmadan "Çalışıyor" İddiası Yasaktır:**
   * Bir kod ajanı, derlemediği veya emülatörde/testte çalıştırmadığı kodu "doğrulandı" olarak işaretleyemez. Eksik araç zinciri (toolchain) varsa PR/rapor açıklamasında açıkça belirtilmelidir.

---

## 2. Datasheet'ten Sürücüye Üretim Protokolü

Bir LLM ajanına yeni bir sensör veya çevre birimi sürücüsü yazdırılırken şu 4 aşama izlenir:

1. **Yazmaç Haritası Çıkarımı:** Sadece veri sayfasındaki (datasheet) kesin adresler, bit alanları (bitfield), sıfırlama değerleri (reset value) ve erişim türleri (`RO`, `RW`, `WO`) tanımlanır. Tahmin yürütülmez.
2. **Zamanlama ve Hata Sözleşmesi:** Başlatma gecikmeleri (`t_POR`), maksimum SPI/I2C saat hızları, zaman aşımı (timeout) limitleri ve CRC/WHO_AM_I doğrulama koşulları kod öncesinde belirtilir.
3. **Sahte/Sanal Veri Yolu (Mock Bus) Testi:** Sürücü önce fiziksel kart olmadan ana bilgisayarda (host) veya Renode emülatöründe bozuk veri (fault injection), NACK ve zaman aşımı senaryolarıyla test edilir.
4. **Statik Analiz Kapısı:**
   * **C/C++:** `-Wall -Wextra -Werror -Wconversion -Wshadow`, `clang-tidy`, `cppcheck`.
   * **Rust:** `cargo clippy -- -D warnings`, `#![no_std]`, mümkün olan modüllerde `miri` ve `cargo-bloat`.

---

## 3. Pull Request (PR) Kanıt Şablonu

Her teknik PR açıklamasında aşağıdaki tablo doldurulmalıdır:

| Kriter | Hedef / Sınır | Ölçülen Değer | Durum |
| :--- | :--- | :--- | :--- |
| **Flash Ayak İzi (`.text` + `.rodata`)** | Modül bütçesi dahilinde | `... bytes` | `[ ]` |
| **Statik SRAM (`.data` + `.bss`)** | Modül bütçesi dahilinde | `... bytes` | `[ ]` |
| **En Kötü Durum Çalışma Süresi (WCET)** | Ör. `< 15 ms` | `... ms / cycles` | `[ ]` |
| **Dinamik Bellek Kullanımı** | `0 byte` (Modül 1–5) | `0 byte` | `[ ]` |
| **Otomatik Doğrulama (Renode / Host Test)** | Tüm testler geçmeli | `... / ...` | `[ ]` |

---

## 4. Belge ve Dil Standartları

* **Dil:** Anlatım ve kavramsal belgeler açık, teknik ve akıcı **Türkçe** yazılır; yerleşik İngilizce mühendislik terimleri ilk geçişte parantez içinde veya kod bloğunda korunur (ör. *öncelik terslenmesi (priority inversion)*).
* **Kaynak Gösterimi:** Enerji, gecikme, standart (ISO 26262, IEC 61508) ve algoritma iddiaları mümkün olduğunca `READING_LIST.md` içindeki birincil akademik kaynaklara veya resmi veri sayfalarına dayandırılır.
* **Klasör Yapısı:** Yeni bir modül notu `modules/<nn-ad>/notes/`, yeni bir deney `labs/<lab-nn-ad>/` altına eklenir ve kök `README.md` bağlantıları güncellenir.
