# Modül 3: Gerçek Zamanlı İşletim Sistemleri (RTOS) ve Deterministik Zamanlama

> *"Dağıtık bir sistem, varlığından bile haberdar olmadığınız bir bilgisayarın arızalanmasının sizin bilgisayarınızı kullanılamaz hale getirdiği sistemdir. Çok çekirdekli bir RTOS ise bunun tek bir silikon yongası üzerindeki halidir."*
> — **Leslie Lamport**'un sözünün gömülü çoklu görev uyarlaması

---

## Öğrenme Hedefleri

1. **Hard, Firm ve Soft Real-Time** arasındaki farkı ve zamanlama başarısızlığının fiziksel bedelini tanımlamak.
2. **RMS (Rate Monotonic Scheduling)** ve **EDF (Earliest Deadline First)** kullanım (utilization) sınırlarını hesaplamak.
3. **Öncelik terslenmesi (priority inversion)** olayını analiz edip **öncelik kalıtımı (priority inheritance)** ve **kilit-siz (lock-free)** veri yapılarıyla çözmek.
4. **Zephyr RTOS**'ta Device Tree (`.dts` / `.overlay`), Kconfig (`prj.conf`) ve deterministik çekirdek servisleriyle çok oranlı (multi-rate) sensör füzyonu geliştirmek.

---

## 1. Zamanlama Teorisi (Liu & Layland, 1973)

Her periyodik görev $i$, en kötü durum çalışma süresi $C_i$ ve periyodu $T_i$ ile tanımlanır. Toplam CPU kullanımı:

$$U = \sum_{i=1}^{n} \frac{C_i}{T_i}$$

* **RMS (Rate Monotonic — Sabit Öncelik):** En kısa periyotlu göreve en yüksek öncelik verilir. Yeterlilik koşulu:
  $$U \le n(2^{1/n} - 1)$$
  $n \to \infty$ için bu sınır $\ln 2 \approx 0.693$ (%69.3)'tür. *(Bu sınır aşılırsa yine de Response Time Analysis — RTA — ile zamanlanabilirlik test edilebilir.)*
* **EDF (Earliest Deadline First — Dinamik Öncelik):** En yakın teslim tarihli görev önce çalışır. Teorik sınır $U \le 1.0$ (%100)'dır; ancak aşırı yük (overload) altında davranışı öngörmek RMS'e göre daha zordur.

---

## 2. AI Sonrası Perspektif: LLM'lerin En Sık RTOS Hataları

1. **ISR İçinde Mutex / Bloklayıcı Çağrı:** `k_mutex_lock` ISR içinde çağrılamaz (kernel panic!).
2. **Aşırı Yığın (Stack) Tüketimi:** Görev içinde `printf` veya büyük yerel diziler (`float buf[2048]`) tanımlamak sessiz yığın taşmasına (stack overflow) yol açar. Zephyr'de `CONFIG_THREAD_ANALYZER=y` ve `CONFIG_HW_STACK_PROTECTION=y` mutlaka açılmalıdır.
3. **Öncelik Terslenmesi:** Düşük öncelikli telemetri görevinin, yüksek öncelikli IMU görevinin ihtiyaç duyduğu mutex'i uzun süre tutması.

---

## Derinlemesine Notlar ve Laboratuvar

* **Teknik Not:** [Öncelik Terslenmesi Analizi ve Mars Pathfinder Vakası](notes/priority-inversion-analysis.md)
* **Uygulamalı Laboratuvar:** [Lab 03 — Zephyr Sensor Fusion Kernel](../../labs/lab-03-zephyr-sensor-fusion-kernel/README.md)
