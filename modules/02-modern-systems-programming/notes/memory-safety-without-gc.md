# Çöp Toplayıcı (GC) Olmadan Bellek Güvenliği

> *"C ve C++'taki yüksek önem dereceli güvenlik açıklarının yaklaşık %70'i bellek güvenliği hatalarından kaynaklanmaktadır."*
> — Microsoft Security Response Center (2019) & Chromium Security Project

---

## 1. Gömülü Sistemlerde Neden GC Kullanılamaz?

Java, Go veya Python'daki çöp toplayıcılar (Garbage Collector):
1. **Deterministik olmayan duraklamalar (stop-the-world pauses)** üretir; 1 kHz kontrol döngüsünde 5 ms'lik bir duraklama sistemin kararsızlaşmasına yol açar.
2. **Ek RAM yükü** (genellikle canlı verinin 2–3 katı) gerektirir; 256 KB SRAM'li bir MCU'da kabul edilemez.

---

## 2. Rust'ın Sahiplik (Ownership) Modeli

Rust üç basit kuralı derleme zamanında zorlar:
1. Her değerin tek bir **sahibi (owner)** vardır.
2. Aynı anda ya **sınırsız sayıda salt-okunur referans (`&T`)** ya da **yalnızca bir tane değiştirilebilir referans (`&mut T`)** bulunabilir.
3. Referanslar asla işaret ettikleri veriden daha uzun yaşayamaz (**lifetimes**).

Bu kurallar sayesinde şu hatalar **derleyici tarafından reddedilir**:
* Use-after-free ve dangling pointers
* Double-free
* İki görev/ISR arasında eşzamanlı yazma (data race)
* Aynı donanım çevre biriminin (ör. `SPI1`) iki sürücü tarafından aynı anda sahiplenilmesi

---

## 3. Donanım Yazmaçları ve Typestate Örneği

C'de `GPIOA->ODR |= (1 << 5);` satırı, pin giriş (input) modundayken bile sessizce derlenir. Rust'ta `Pin<Output>` tipindeki bir pinin `set_high()` metodu vardır; `Pin<Input>` tipinde ise bu metot **yoktur**. LLM ajanları yanlış bir pin kullanmaya çalışırsa hata sahada değil, CI derleme aşamasında yakalanır.

---

## 4. `unsafe` Bloklarının Sınırlandırılması

Donanım yazmacına doğrudan yazmak (MMIO) veya DMA tamponu paylaşmak doğası gereği `unsafe` gerektirir. Doğru mimari, `unsafe` kodunu küçük, denetlenmiş PAC/HAL katmanına hapsedip uygulamanın %98'ini güvenli (`safe`) Rust ile yazmaktır.
