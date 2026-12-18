# Modül 1: Modern Bilgisayar Mimarisi ve Donanım Fiziği

> *"Sadelik büyük bir erdemdir; ancak ona ulaşmak sıkı çalışma, onu takdir etmek ise eğitim gerektirir."*
> — **Edsger W. Dijkstra**, *EWD898* (1984)

> *"Bir bilgisayar mimarisini anlamadan hızlı ve düşük güçlü gömülü yazılım yazmak, sürtünmeyi ve yerçekimini yok sayarak köprü tasarlamaya benzer."*

---

## Öğrenme Hedefleri

Bu modülü tamamladığınızda:
1. Bellek hiyerarşisindeki (yazmaç, TCM, L1/L2 önbellek, SRAM, Flash, DRAM) gecikme ve enerji maliyetlerini nicel olarak karşılaştırabileceksiniz.
2. **DMA (Direct Memory Access)** motorlarını CPU müdahalesi olmadan çevre birimlerine (Timer → ADC → RAM) bağlayabileceksiniz.
3. Önbellek tutarlılığı (cache coherency) hatalarını (`Clean` / `Invalidate` / MPU `Non-Cacheable`) teşhis edip önleyebileceksiniz.
4. Kesme gecikmesi (interrupt latency), saat ağaçları (clock trees) ve derin uyku modlarını (`Sleep`, `Stop`, `Standby`) enerji bütçesiyle birlikte tasarlayabileceksiniz.

---

## 1. Bellek Hiyerarşisi ve TCM (Tightly Coupled Memory)

Modern yüksek performanslı mikrodenetleyicilerde (ör. Cortex-M7, M55, M85) tüm RAM tek tip değildir:

| Bellek Bölgesi | Tipik Erişim Süresi | Önbellek | Kullanım Amacı |
| :--- | :--- | :--- | :--- |
| **CPU Yazmaçları** | 1 çevrim | Yok | Anlık ALU/FPU/SIMD operandları |
| **ITCM / DTCM** | 1 çevrim (deterministik) | Bypass | Kritik ISR'lar, kontrol döngüleri, yığın (stack) |
| **L1 I/D-Cache** | 1–2 çevrim (hit) | Evet | Flash ve harici/ana SRAM hızlandırma |
| **Ana SRAM (AXI/AHB)** | 2–6 çevrim | Yapılandırılabilir | DMA tamponları, tensör arenaları |
| **Dahili Flash** | 3–8 çevrim (wait state) | Art/prefetch/L1 | Program kodu ve sabit ağırlıklar (`.rodata`) |
| **Harici DRAM / OctoSPI** | 20–100+ çevrim | Şart | Büyük modeller, görüntü tamponları (yüksek enerji!) |

---

## 2. DMA ve Önbellek Tutarlılığı (Cache Coherency)

Cortex-M7/M55 gibi veri önbelleğine (D-Cache) sahip işlemcilerde **en sinsi hata** şudur:
1. CPU bir DMA tamponunu (`rx_buf`) okur → tamponun eski hali D-Cache'e alınır.
2. DMA doğrudan SRAM'deki `rx_buf`'ı yeni ADC verileriyle günceller (CPU'nun D-Cache'ini bilmez).
3. CPU tekrar `rx_buf`'ı okuduğunda **bayat (stale) önbellek verisini** görür!

**Üç Klasik Çözüm:**
* **MPU ile Non-Cacheable Bölge:** DMA tamponlarını özel linker section'ına (`.dma_buffer`) koyup MPU ile önbellek dışı bırakmak (en güvenli ve deterministik).
* **Yazılımsal Önbellek Bakımı:** DMA okumasından önce `SCB_InvalidateDCache_by_Addr`, DMA yazmasından önce `SCB_CleanDCache_by_Addr` çağırmak (tampon 32-byte hizalı olmalıdır!).
* **DTCM Kullanımı:** Bazı mimarilerde DMA doğrudan DTCM'e erişemez; ancak MDMA veya özel veri yollarıyla önbelleksiz erişim sağlanabilir.

---

## 3. Kesme Gecikmesi ve Güç Yönetimi

* **Tail-Chaining & Late-Arrival:** ARM Cortex-M NVIC, arka arkaya gelen iki kesme arasında tüm yazmaçları yığına tekrar yazıp okumadan (stack pop/push) geçiş yaparak gecikmeyi azaltır.
* **Race-to-Sleep İlkesi:** Çoğu zaman işlemciyi yüksek frekansta kısa süre çalıştırıp hemen `WFI` (Wait For Interrupt) ile uyku moduna sokmak, düşük frekansta sürekli uyanık tutmaktan daha az enerji tüketir — ancak statik kaçak akım ve PLL uyanma süresi mutlaka profilleyiciyle (PPK2) ölçülmelidir.

---

## Derinlemesine Notlar ve Laboratuvar

* **Teknik Not:** [Horowitz Enerji Duvarı ve Silikon Fiziği](notes/horowitz-energy-wall.md)
* **Uygulamalı Laboratuvar:** [Lab 01 — Zero-CPU DMA Acquisition](../../labs/lab-01-zero-cpu-dma-acquisition/README.md)
