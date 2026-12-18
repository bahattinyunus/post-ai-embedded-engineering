# READING_LIST.md — Temel Okuma Listesi ve Akademik Referanslar

> *"Eğer daha uzağı görebildiysem, bu benden önceki devlerin omuzlarında durduğum içindir."* — **Isaac Newton**

Bu liste, AI sonrası gömülü sistem mühendisliğini yüzeysel çerçeve (framework) ezberinden çıkarıp **ilk prensipler, silikon fiziği, gerçek zamanlı sistem teorisi ve fonksiyonel güvenlik** üzerine kurmak isteyen mühendisler için derlenmiştir.

---

## 1. Bilgisayar Mimarisi ve Silikon Fiziği

| Kaynak | Yazar / Kurum | Yıl | Neden Okunmalı? |
| :--- | :--- | :--- | :--- |
| *"Computing's Energy Problem (and what we can do about it)"* (ISSCC) | Mark Horowitz (Stanford) | 2014 | 45nm CMOS'ta hesaplama (pJ) ile veri taşıma (DRAM/SRAM) arasındaki ~6.400 katlık enerji duvarının temel referansı. |
| *Computer Organization and Design: The Hardware/Software Interface (RISC-V Edition)* | David A. Patterson & John L. Hennessy | 2020 | Boru hattı, önbellek hiyerarşisi ve açık RISC-V komut seti mimarisi için standart ders kitabı. |
| *"What Every Programmer Should Know About Memory"* | Ulrich Drepper | 2007 | L1/L2 önbellek satırları, false sharing, prefetching ve DRAM zamanlamalarını derinlemesine açıklar. |
| *The Definitive Guide to Arm Cortex-M55 and Cortex-M85 Processors* (Technical Reference Manuals) | Arm Ltd. | Güncel | Helium (MVE) vektör uzantıları, TCM bellek ve Ethos-U NPU entegrasyonu için birincil kaynak. |

---

## 2. Siber-Fiziksel Sistemler ve Gerçek Zamanlı İşletim Sistemleri (RTOS)

| Kaynak | Yazar / Kurum | Yıl | Neden Okunmalı? |
| :--- | :--- | :--- | :--- |
| *Introduction to Embedded Systems: A Cyber-Physical Systems Approach* (2. Baskı) | Edward A. Lee & Sanjit A. Seshia (UC Berkeley) | 2017 | Zaman, eşzamanlılık, durum makineleri ve doğrulamayı tek çatıda birleştiren başyapıt. |
| *"Computing Needs Time"* (Communications of the ACM) | Edward A. Lee | 2009 | Modern işlemci soyutlamalarının neden zamanı dışladığını ve bunun fiziksel sistemlerdeki bedelini anlatır. |
| *"Scheduling Algorithms for Multiprogramming in a Hard-Real-Time Environment"* (JACM) | C. L. Liu & James W. Layland | 1973 | RMS (Rate Monotonic) ve EDF (Earliest Deadline First) zamanlama sınırlarının matematiksel temeli. |
| *"Priority Inheritance Protocols: An Approach to Real-Time Synchronization"* (IEEE TC) | Lui Sha, Ragunathan Rajkumar, John P. Lehoczky | 1990 | Mars Pathfinder krizinde de görülen öncelik terslenmesi sorununun klasik çözümü. |
| *Zephyr Project Documentation* (`docs.zephyrproject.org`) | Linux Foundation | Güncel | Device Tree, Kconfig, kernel senkronizasyon primitifleri ve sürücü modeli için resmi rehber. |

---

## 3. Modern Sistem Programlama (C++20 ve Embedded Rust)

| Kaynak | Yazar / Kurum | Yıl | Neden Okunmalı? |
| :--- | :--- | :--- | :--- |
| *The Embedded Rust Book* (`docs.rust-embedded.org`) | Rust Embedded Working Group | Güncel | `no_std`, `embedded-hal`, PAC/SVD yazmaç güvenliği ve eşzamanlılık için temel rehber. |
| *Effective Modern C++* & *Real-Time C++* (4. Baskı) | Scott Meyers / Christopher Kormanyos | 2014 / 2021 | Mikrodenetleyicilerde sıfır maliyetli soyutlama, `constexpr` ve şablon (template) tabanlı sürücü tasarımı. |
| *Making Embedded Systems* (2. Baskı) | Elecia White | 2024 | Endüstriyel gömülü yazılım mimarisi, hata ayıklama ve kaynak yönetimi üzerine pratik başucu kitabı. |
| *Embassy Documentation* (`embassy.dev`) | Embassy Project | Güncel | Gömülü sistemlerde `async/await` ve sıfır heap yürütücü modeli. |

---

## 4. Uç Yapay Zeka (Edge AI), Kuantizasyon ve ML Derleyicileri

| Kaynak | Yazar / Kurum | Yıl | Neden Okunmalı? |
| :--- | :--- | :--- | :--- |
| *"Deep Compression: Compressing Deep Neural Networks with Pruning, Trained Quantization and Huffman Coding"* (ICLR) | Song Han, Huizi Mao, William J. Dally | 2016 | Model sıkıştırmanın (budama + kuantizasyon) modern temel taşı. |
| *"Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference"* (CVPR) | Benoit Jacob et al. (Google) | 2018 | INT8 kuantizasyon farkındalıklı eğitimin (QAT) ve yalnızca tamsayı çıkarımın matematiksel tarifi. |
| *"MCUNet: Tiny Deep Learning on IoT Devices"* (NeurIPS) | Ji Lin, Wei-Ming Chen, Song Han et al. | 2020 | 256 KB SRAM / 1 MB Flash sınırında çalışan ağ tasarımı (TinyNAS + TinyEngine). |
| *"The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits"* | Shuming Ma et al. (Microsoft Research) | 2024 | Üçlü ağırlık (`{-1, 0, +1}`) mimarilerinin enerji ve bellek etkileri. |
| *"TVM: An Automated End-to-End Optimizing Compiler for Deep Learning"* (OSDI) | Tianqi Chen et al. | 2018 | Makine öğrenmesi derleyicilerinin (MLIR, IREE, ExecuTorch) temel mimari fikirleri. |
| *TinyML: Machine Learning with TensorFlow Lite on Arduino and Ultra-Low-Power Microcontrollers* | Pete Warden & Daniel Situnayake | 2019 | Mikrodenetleyici üzerinde ilk uç yapay zeka uygulamaları ve bellek bütçeleme pratiği. |

---

## 5. Kontrol Teorisi, Otonomi ve Fonksiyonel Güvenlik

| Kaynak | Yazar / Kurum | Yıl | Neden Okunmalı? |
| :--- | :--- | :--- | :--- |
| *"A New Approach to Linear Filtering and Prediction Problems"* | Rudolf E. Kálmán | 1960 | Gürültülü sensör verisinden optimal durum kestiriminin (Kalman Filtresi) orijinal makalesi. |
| *"Control Barrier Functions: Theory and Applications"* (ECC) | Aaron D. Ames et al. | 2019 | Yapay zeka tabanlı kararları matematiksel güvenlik kafesi (safety shield) içine alma teorisi. |
| *ISO 26262 — Road Vehicles: Functional Safety* (Genel Bakış) | ISO | 2018 | ASIL seviyeleri, hata ağacı analizi (FTA) ve güvenlik kritik yazılım yaşam döngüsü. |
| *IEC 61508 — Functional Safety of E/E/PE Safety-Related Systems* | IEC | 2010 | Endüstriyel ve robotik sistemlerde SIL seviyeleri ve hata toleransı (fail-safe/fail-operational). |

---

## 6. Doğrulama, Emülasyon ve HIL Araçları

* **Renode** (`renode.io`): Çoklu düğümlü gömülü sistem emülasyonu ve Robot Framework ile otomatik CI testleri.
* **QEMU** (`qemu.org`): ARM, RISC-V ve Embedded Linux sistem emülasyonu.
* **RISC-V Vector Extension (RVV 1.0) Spec**: Açık silikon üzerinde SIMD/vektör hesaplama standardı.
