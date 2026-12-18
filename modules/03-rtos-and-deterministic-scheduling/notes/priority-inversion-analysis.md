# Öncelik Terslenmesi (Priority Inversion) Analizi

> *"Mars Pathfinder, öncelik terslenmesi nedeniyle yüzeyde defalarca sıfırlandı; sorun Dünya'dan tek bir boolean bayrağı (`priority inheritance = true`) değiştirilerek çözüldü."*
> — **Glenn E. Reeves**, Mars Pathfinder Flight Software Lead (1997)

---

## 1. Senaryo: Sınırsız Öncelik Terslenmesi Nasıl Oluşur?

Üç görev düşünelim:
* **H (High):** IMU okuma ve veri yolu yönetimi (en yüksek öncelik)
* **M (Medium):** Uzun süren telemetri sıkıştırma / kamera işleme (orta öncelik)
* **L (Low):** Meteoroloji sensörü okuma (en düşük öncelik)

Olay sırası:
1. **L** başlar ve ortak veri yolu **Mutex**'ini kilitler.
2. **H** uyanır, aynı Mutex'i ister ve **L**'yi beklemek üzere bloklanır.
3. **M** uyanır. **M**, **L**'den yüksek öncelikli olduğu için **L**'yi keser (preempt) ve uzun süre çalışır.
4. Sonuç: **M**, dolaylı olarak kendisinden çok daha kritik olan **H**'yi süresiz geciktirir → **Watchdog Timer** taşar ve sistem yeniden başlar!

---

## 2. Çözüm Yöntemleri

| Yöntem | Mekanizma | Avantaj / Dezavantaj |
| :--- | :--- | :--- |
| **Öncelik Kalıtımı (Priority Inheritance)** | **H**, **L**'nin tuttuğu mutex'i beklerken **L** geçici olarak **H**'nin önceliğini devralır. | Zephyr `k_mutex` bunu varsayılan olarak destekler. Kilitlenmeyi (deadlock) tek başına önlemez. |
| **Öncelik Tavanı (Priority Ceiling)** | Mutex'e onu kullanan en yüksek görev önceliği atanır; mutex'i alan görev hemen o önceliğe çıkar. | Deadlock'u önler, bloklama süresini 1 kritik bölgeyle sınırlar. |
| **Kilit-Siz (Lock-Free) Tasarım** | Tek üretici – tek tüketici (SPSC) dairesel tampon veya mesaj kuyruğu (`k_msgq`) kullanımı. | **En temiz çözüm:** Paylaşımlı mutex hiç yoksa öncelik terslenmesi de yoktur. |

---

## 3. Zephyr RTOS'ta Kontrol Listesi

* Paylaşımlı durum için `k_sem` (ikili semafor) yerine **mutlaka `k_mutex`** kullanın (semafor öncelik kalıtımı yapmaz!).
* Üretici–tüketici sensör hatlarında mutex yerine `k_msgq` veya `ring_buf` tercih edin.
