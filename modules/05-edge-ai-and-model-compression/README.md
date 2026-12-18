# Modül 5: Uç Yapay Zeka (Edge AI) ve Model Sıkıştırma Mühendisliği

> *"Çevremizi o kadar kökten değiştirdik ki, artık bu yeni çevrede var olabilmek için kendimizi de değiştirmemiz gerekiyor — yapay zeka modelleri de buluttan uç silikona inerken aynı dönüşümden geçmek zorundadır."*
> — **Norbert Wiener**, *The Human Use of Human Beings* (1950) temelinde

---

## Öğrenme Hedefleri

1. Bir sinir ağının donanım maliyetini (**parametre sayısı, MACs/FLOPs, Flash boyutu ve zirve aktivasyon SRAM'i — peak tensor arena**) katman katman hesaplamak.
2. **PTQ (Post-Training Quantization)** ile **QAT (Quantization-Aware Training)** arasındaki farkı ve INT8/INT4/1.58-bit sıkıştırma ödünleşimlerini yönetmek.
3. Yapısal budama (structured pruning) ve bilgi damıtma (knowledge distillation) ile gerçek donanım hızlanması elde etmek.
4. **ONNX, LiteRT, ExecuTorch ve Apache TVM** derleyici yığınlarının mimari rolünü anlamak.

---

## 1. Afin Kuantizasyon Matematiği (Jacob et al., 2018)

Bir gerçek sayı $r$ (FP32), bir ölçek $S \in \mathbb{R}^+$ ve sıfır noktası $Z \in \mathbb{Z}$ ile $b$-bitlik tamsayıya $q$ eşlenir:

$$r = S \cdot (q - Z), \qquad q = \text{clamp}\left(\text{round}\left(\frac{r}{S}\right) + Z,\; q_{\min},\; q_{\max}\right)$$

* **Simetrik (Symmetric):** $Z = 0$ (genellikle ağırlıklar için kullanılır; çarpma sırasında çapraz terimleri yok eder).
* **Asimetrik (Asymmetric):** $Z \neq 0$ (ReLU sonrası yalnızca pozitif aktivasyonların aralığını verimli kullanmak için idealdir).
* **Per-Channel vs. Per-Tensor:** Her konvolüsyon kanalı için ayrı $S$ tutmak (per-channel), özellikle **INT8** ve **INT4**'te doğruluk kaybını dramatik biçimde azaltır.

---

## 2. Yapısal vs. Yapısal Olmayan Budama

* **Yapısal Olmayan (Unstructured):** Tekil ağırlıkları sıfırlar → sıkıştırılmış dosya boyutu küçülür ama standart MCU/SIMD donanımında genellikle **hızlanmaz**.
* **Yapısal (Structured):** Tüm bir konvolüsyon filtresini/kanalını veya dikkat başlığını (head) siler → hem **MACs**, hem **SRAM** hem de **gecikme** doğrudan düşer.

---

## 3. Modern Edge ML Derleyici Yığınları

| Yığın | Güçlü Yönü | Hedef Donanım |
| :--- | :--- | :--- |
| **LiteRT (TFLite Micro)** | Olgun ekosistem, CMSIS-NN ve Ethos-U entegrasyonu, sıfır heap | Cortex-M, RISC-V, mobil |
| **ExecuTorch** | PyTorch-native dışa aktarım, modüler delegate mimarisi | MCU (50 KB+ runtime) → mobil SoC |
| **Apache TVM / microTVM** | Otomatik kernel zamanlama (AutoTVM/MetaSchedule), sıfır runtime yorumlayıcı | Özel DSP, NPU, MCU, GPU |
| **IREE (MLIR)** | Uçtan uca MLIR tabanlı derleme ve hafif yürütme | Vulkan, Metal, CPU, RISC-V |

---

## Derinlemesine Notlar ve Laboratuvar

* **Teknik Not:** [512 KB Altı SRAM Bütçeleme Rehberi](notes/sram-budgeting-guide.md)
* **Uygulamalı Laboratuvar:** [Lab 05 — Sub-512KB INT8 Inference](../../labs/lab-05-sub-512kb-int8-inference/README.md)
