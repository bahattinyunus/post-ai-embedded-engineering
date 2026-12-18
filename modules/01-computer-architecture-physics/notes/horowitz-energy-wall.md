# Horowitz Enerji Duvarı: Veri Hareketi Neden Hesaplamadan Pahalıdır?

> *"Enerji verimliliğini artırmak istiyorsanız, artık yalnızca ALU'yu küçültemezsiniz; verinin bellekten işlemciye katettiği mesafeyi kısaltmak zorundasınız."*
> — **Mark Horowitz**, Stanford University, *ISSCC 2014* temelinde

---

## 1. 45nm CMOS Enerji Tablosu (Horowitz, 2014)

![Horowitz Energy Wall — 45nm CMOS](../../../assets/images/horowitz-energy-wall.jpg)

Mark Horowitz'in *"Computing's Energy Problem (and what we can do about it)"* makalesinde paylaşılan 45nm CMOS (0.9V) yaklaşık enerji maliyetleri, modern Edge AI mimarisinin neden var olduğunu tek başına açıklar:

| İşlem | Enerji (pJ) | Göreli Maliyet (8-bit Add = 1) |
| :--- | :---: | :---: |
| **8-bit Tamsayı Toplama (INT8 Add)** | `0.03 pJ` | `1x` |
| **32-bit Tamsayı Toplama (INT32 Add)** | `0.1 pJ` | `~3.3x` |
| **8-bit Tamsayı Çarpma (INT8 Mul)** | `0.2 pJ` | `~6.7x` |
| **32-bit Kayan Nokta Toplama (FP32 Add)** | `0.9 pJ` | `30x` |
| **32-bit Kayan Nokta Çarpma (FP32 Mul)** | `3.7 pJ` | `~123x` |
| **8 KB SRAM Okuma (32-bit)** | `~5 pJ` | `~167x` |
| **1 MB SRAM Okuma (32-bit)** | `~50 pJ` | `~1.667x` |
| **Çip Dışı DRAM Okuma (32-bit)** | `~640 pJ` | **`~21.333x`** |

*(Not: Modern ileri düğümlerde — 5nm/3nm — mantık kapılarının enerjisi daha da düşmüş, ancak tel/ara bağlantı kapasitansı aynı oranda küçülmediği için veri hareketi ile hesaplama arasındaki uçurum **daha da büyümüştür**.)*

---

## 2. Gömülü AI Mühendisi İçin 4 Somut Sonuç

1. **Kuantizasyon Sadece ALU'yu Değil, Veri Yolunu Rahatlatır:** FP32'den INT8'e geçmek çarpma enerjisini ~18x düşürürken, asıl büyük kazanç bellekten taşınan bit sayısını **4 kat** azaltması ve modelin DRAM yerine **çip içi SRAM'e** sığmasını sağlamasıdır.
2. **Roofline Modeli (Bellek Sınırlı vs. Hesaplama Sınırlı):** Bir katmanın *aritmetik yoğunluğu* (FLOPs / Byte) düşükse (ör. Depthwise Convolution veya tek token LLM çıkarımı), NPU'nun TOPS değeri değil **SRAM/DRAM bant genişliği** hızı belirler.
3. **Veri Yeniden Kullanımı (Dataflow & Tiling):** NPU'lar (Ethos-U, Eyeriss vb.) bir ağırlığı SRAM'den bir kez okuyup onlarca aktivasyonla çarpmak (weight-stationary / output-stationary) için tasarlanır.
4. **Compute-in-Memory (CiM) ve Nöromorfik Gelecek:** Von Neumann darboğazını aşmak için bellek hücrelerinin (SRAM/RRAM/MRAM) doğrudan analog veya dijital çarpma-toplama (MAC) yaptığı mimariler ve yalnızca değişim olduğunda veri üreten olay tabanlı (event-based) sensörler bu enerji duvarına verilen fiziksel yanıttır.

---

## 3. Hızlı Hesaplama Alıştırması

1 milyon ağırlığa sahip bir FP32 katmanı (4 MB) harici DRAM'den her çıkarımda yeniden okunursa:
* Okuma sayısı (32-bit kelime): $10^6$
* Yalnızca DRAM okuma enerjisi: $10^6 \times 640\text{ pJ} = 0.64\text{ mJ}$
* INT8'e sıkıştırılıp (1 MB) çip içi SRAM'e taşınırsa: $2.5 \times 10^5 \times 50\text{ pJ} = 0.0125\text{ mJ}$ (**~51 kat daha az enerji**!).
