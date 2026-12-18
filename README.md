# Post-AI Embedded Engineering: Fiziksel Gerçeklik, Determinizm ve Uç Zeka Müfredatı

![Post-AI Embedded Engineering Hero Banner](assets/images/hero-banner.jpg)

[![CI Verification](https://github.com/bahattinyunus/post-ai-embedded-engineering/actions/workflows/renoded-hil-verify.yml/badge.svg)](https://github.com/bahattinyunus/post-ai-embedded-engineering/actions/workflows/renoded-hil-verify.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Heap Policy: Zero-Heap MCU](https://img.shields.io/badge/MCU%20Heap-0%20bytes-emerald.svg)](AGENTS.md)

> *"Yazılımı gerçekten ciddiye alan insanlar kendi donanımlarını yapmalıdır."*
> — **Alan Kay**, Xerox PARC (1982)

> *"Hesaplamanın zamanı göz ardı ederek girdileri çıktılara dönüştüren bir soyutlama olarak ele alınması, siber-fiziksel sistemler için artık yeterli değildir."*
> — **Edward A. Lee**, UC Berkeley, *Computing Needs Time* (2009)

> *"Hata ayıklamak, en baştan kodu yazmaktan iki kat daha zordur. Dolayısıyla kodu olabildiğince zekice yazarsanız, tanım gereği onu ayıklayacak kadar zeki değilsiniz demektir."*
> — **Brian W. Kernighan**, *The Elements of Programming Style* (1974)

---

## 1. Manifesto: Neden Bu Müfredat?

Gömülü sistem mühendisliği yarım yüzyıl boyunca **kıtlık mühendisliği** olarak tanımlandı: kilobaytlarla ölçülen bellek, megahertz seviyesinde saat hızları ve doğrudan donanım yazmaçlarına (register) hükmeden C kodu. Yapay zeka devrimi bu disiplini iki eşzamanlı kırılmayla yeniden şekillendiriyor:

1. **Sözdiziminin Otomasyonu (Kod Üretiminin Ucuzlaması):** Büyük dil modelleri (LLM) ve özelleşmiş kod ajanları, yüzlerce sayfalık mikrodenetleyici veri sayfalarını (datasheet) tarayıp çevre birimi sürücülerini (SPI, I2C, CAN, UART) ve başlangıç yapılandırmalarını saniyeler içinde üretebiliyor.
2. **Zekanın Silikona Göçü (Buluttan Uca İnme):** Gecikme (latency), bant genişliği sınırları, veri gizliliği ve bağlantı kopukluğuna dayanıklılık zorunluluğu; yapay zeka çıkarımını (inference) veri merkezlerinden çıkarıp miliwatt seviyesinde çalışan mikrodenetleyicilerin (MCU) ve heterojen çiplerin (SoC) içine taşıyor.

Bu yeni dönemde "sadece sürücü yazan" klasik gömülü yazılımcı profili hızla aşınırken; **donanım fiziğine hakim, bellek güvenliğini derleme zamanında garanti altına alan, yapay zeka modellerini kilobayt sınırlarına sıkıştırabilen ve olasılıksal yapay zeka kararlarını deterministik güvenlik kafesleri içine hapsedebilen** sistem mimarlarına duyulan ihtiyaç katlanarak artıyor.

---

## 2. Gömülü Sistemlerin Üç Çağı: Tarihsel Evrim

| Dönem | Mimari Paradigma | Temel Darboğaz | Baskın Araçlar ve Diller | Mühendisin Ana Rolü |
| :--- | :--- | :--- | :--- | :--- |
| **I. Çağ: Kıtlık ve Çıplak Metal** *(1970–2005)* | Tek çekirdekli 8/16-bit MCU'lar, kesme (interrupt) tabanlı döngüler | ROM/RAM kapasitesi ve saat çevrimi (clock cycle) | Assembly, ANSI C, osiloskop, JTAG | Yazmaç seviyesinde manuel bellek ve zaman optimizasyonu |
| **II. Çağ: Bağlı Cihazlar ve IoT** *(2005–2023)* | 32-bit ARM Cortex-M/A, bulut bağlantılı uç düğümler | Ağ bant genişliği, güç tüketimi, çoklu görev eşzamanlılığı | C/C++14, FreeRTOS, Yocto Linux, MQTT | Sensör verisini toplayıp güvenli biçimde buluta iletme |
| **III. Çağ: AI Sonrası Fiziksel Zeka** *(2024 ve Sonrası)* | Heterojen SoC (CPU + NPU + DSP), RISC-V vektör çekirdekleri | Veri hareketi enerjisi, termal sınırlar, gerçek zamanlı determinizm | C++20, Embedded Rust, Zephyr RTOS, ExecuTorch, TVM, Renode | Sistem mimarisi, donanım-model uyumu, HIL doğrulama ve fonksiyonel güvenlik |

---

## 3. İlk Prensipler (First Principles)

Bu depo boyunca tüm modüller ve laboratuvarlar dört temel fiziksel ve bilişimsel ilke üzerine inşa edilmiştir:

### İlke I: Zaman Bir Doğruluk Kriteridir
Genel amaçlı yazılımlarda bir işlemin 5 milisaniye ya da 50 milisaniye sürmesi yalnızca "performans" meselesidir. Siber-fiziksel sistemlerde ise **geç gelen doğru hesaplama, yanlış hesaplamadır**. Bir uçuş kontrolcüsünde veya fren aktüatöründe zamanlama determinizmi (worst-case execution time — WCET), algoritmanın matematiksel doğruluğu kadar kritiktir.

### İlke II: Veri Hareketi Hesaplamadan Pahalıdır (Enerji Duvarı)
Stanford Üniversitesi'nden **Mark Horowitz**'in (ISSCC 2014) ortaya koyduğu silikon enerji fiziğine göre, 45nm CMOS teknolojisinde 32-bitlik bir tamsayı toplama işlemi yaklaşık **0.1 pJ** enerji tüketirken, aynı 32-bitlik veriyi çip dışı DRAM bellekten okumak yaklaşık **640 pJ** enerji gerektirir (~6.400 kat fark).

> *"Hesaplamanın amacı sayılar değil, içgörüdür — ve uç cihazlarda her bir bitin bellek veri yolunda katettiği mesafe, pil ömründen ve termal bütçeden doğrudan çalar."*
> — **Richard Hamming**'in ilkesinin Edge-AI yorumu

Bu fiziksel gerçek; neden devasa modelleri buluta göndermek yerine sensörün hemen yanındaki SRAM/TCM belleğinde **INT8/INT4 kuantizasyon** ve **Bellek İçi Hesaplama (Compute-in-Memory)** kullandığımızın temel nedenidir.

### İlke III: Sözdizimi Ucuzladı, Doğrulama ve Spesifikasyon Pahalılaştı
> *"Bir yazılım tasarımı oluşturmanın iki yolu vardır: Biri onu açıkça hiçbir eksiklik barındırmayacak kadar basit yapmaktır; diğeri ise hiçbir açık eksiklik görünmeyecek kadar karmaşık yapmaktır."*
> — **C.A.R. Hoare**, Turing Ödülü Konuşması (1980)

Yapay zeka ajanları saniyeler içinde binlerce satır karmaşık C kodu üretebilir; ancak bu kodun gizli bir yarış durumu (race condition) veya yığın taşması (stack overflow) barındırmadığını garanti edemez. AI sonrası gömülü mühendisi kod satırı sayısına göre değil, yazdığı **formal spesifikasyonlara**, **derleme zamanı bellek güvenliğine (Rust)** ve **otomatik Donanım Döngüde Test (HIL) kapsamına** göre değer üretir.

### İlke IV: Olasılıksal Zeka, Deterministik Bir Kafes İçinde Çalışmalıdır
Derin öğrenme modelleri doğası gereği istatistiksel ve olasılıksaldır; beklenmedik bir sensör gürültüsünde (out-of-distribution input) hatalı karar üretebilirler. Fiziksel dünyada motor, valf veya rotor süren hiçbir yapay zeka modeli tek başına kontrol yetkisine sahip olmamalıdır. Modern otonom mimarilerde yapay zeka **öneri üretir**, klasik kontrol teorisi ve **Kontrol Bariyer Fonksiyonları (Control Barrier Functions)** ise fiziksel sınırların aşılmasını matematiksel olarak engeller.

---

## 4. Teknoloji Yığını ve Mimari Katmanlar

| Katman | Geleneksel Yığın | AI Sonrası Modern Yığın | Mühendislik Amacı |
| :--- | :--- | :--- | :--- |
| **Silikon & Hızlandırıcılar** | ARM Cortex-M0/M3/M4 | Cortex-M55/M85 + Ethos-U NPU, RISC-V (RVV), NVIDIA Jetson Orin | Watt başına trilyon operasyon (TOPS/W) maksimizasyonu |
| **Sistem Programlama** | C89/C99, C++11 | Modern C++20 (`constexpr`, `std::span`) ve `no_std` Embedded Rust | Sıfır dinamik bellek tahsisi (heap-free) ve derleme zamanı bellek güvenliği |
| **Çekirdek & İşletim Sistemi** | Çıplak metal döngüler, FreeRTOS | **Zephyr RTOS** (Device Tree tabanlı) ve `PREEMPT_RT` Embedded Linux | Donanım soyutlama, taşınabilirlik ve katı gerçek zamanlı zamanlama |
| **ML Derleyicileri & Sıkıştırma** | Manuel matris çarpımı | ONNX, **ExecuTorch**, **LiteRT**, **Apache TVM**, IREE | Model ağırlıklarını hedef NPU/SIMD komut setine kayıpsız derleme |
| **Geliştirme & Doğrulama** | Manuel JTAG/UART log okuma | LLM Datasheet Ajanları + **Renode / QEMU** + Otomatik HIL CI/CD | Fiziksel karta dokunmadan binlerce sınır durumu (edge-case) simülasyonu |
| **Kontrol & Fonksiyonel Güvenlik** | Tekil PID döngüleri | Kalman Filtresi + Pekiştirmeli Öğrenme + Safety Shields (ISO 26262) | Belirsiz ortamlarda hata toleranslı (fail-operational) otonomi |

---

## 5. Depo Mimarisi

```text
post-ai-embedded-engineering/
├── README.md                                        # Ana manifesto, ilk prensipler ve müfredat özeti
├── AGENTS.md                                        # Kodlama ajanları ve insan katkıcılar için geliştirme protokolü
├── CONTRIBUTING.md                                  # Katkı ve yerel doğrulama rehberi
├── READING_LIST.md                                  # Akademik makaleler, datasheet'ler ve referans kitaplar
├── assets/
│   └── images/                                      # Mimari diyagramlar ve teknik görseller
├── tools/
│   ├── check_invariants.py                          # Sıfır-heap, HAL izolasyonu, DMA hizalama ve link denetleyici
│   └── rms_edf_analyzer.py                          # Liu & Layland RMS/EDF ve kesin RTA zamanlama analizörü
├── tests/
│   └── test_curriculum_suite.py                     # Tüm Python simülatör ve araçları için otomatik birim testler
├── hardware-bom/
│   ├── tier-1-mcu-kit.md                            # Düşük maliyetli MCU + mantık analizörü + güç profilleyici
│   └── tier-2-heterogeneous-edge.md                 # NPU/GPU destekli uç bilişim kartları ve sensör füzyonu
├── modules/
│   ├── 01-computer-architecture-physics/            # Bellek hiyerarşisi, DMA, önbellek tutarlılığı
│   ├── 02-modern-systems-programming/               # C++20, no_std Embedded Rust ve SIMD
│   ├── 03-rtos-and-deterministic-scheduling/        # Zephyr RTOS, Device Tree, RMS/EDF, kilit-siz yapılar
│   ├── 04-ai-assisted-dev-and-hil-verification/     # LLM datasheet ayrıştırma, Renode/QEMU, HIL CI/CD
│   ├── 05-edge-ai-and-model-compression/            # PTQ, QAT, budama, ExecuTorch/TVM/LiteRT
│   ├── 06-heterogeneous-soc-and-edge-linux/         # Yocto/Buildroot, PREEMPT_RT, DMA-BUF, ROS 2
│   └── 07-physical-ai-and-functional-safety/        # Kalman + RL, Control Barrier Functions, ISO 26262
├── labs/
│   ├── lab-01-zero-cpu-dma-acquisition/             # Timer + ADC + çift tamponlu DMA veri toplama
│   ├── lab-02-simd-vs-rust-dsp-benchmark/           # Skaler C vs SIMD C++20 vs no_std Rust FIR/FFT
│   ├── lab-03-zephyr-sensor-fusion-kernel/          # Zephyr çoklu sensör telemetri çekirdeği
│   ├── lab-04-renode-automated-hil-ci/              # Renode emülasyonu ve hata enjeksiyonu CI hattı
│   ├── lab-05-sub-512kb-int8-inference/             # 512 KB SRAM bütçesi ve INT8/INT4 model analizi
│   ├── lab-06-zero-copy-npu-vision-pipeline/        # GStreamer DMA-BUF sıfır kopyalı görüntü hattı
│   └── capstone-aegis-edge-node/                    # Bitirme projesi: Deterministik güvenlik kafesli otonom düğüm
└── .github/
    ├── PULL_REQUEST_TEMPLATE.md                     # AGENTS.md kanıt tablosu içeren PR şablonu
    └── workflows/
        └── renoded-hil-verify.yml                   # Otomatik doğrulama, C11/C++20/Rust, bütçe ve HIL test hattı
```

---

## 6. 7 Modüllük Kapsamlı Müfredat

### Modül 1: Modern Bilgisayar Mimarisi ve Donanım Fiziği
> *"Sadelik büyük bir erdemdir; ancak ona ulaşmak sıkı çalışma, onu takdir etmek ise eğitim gerektirir."*
> — **Edsger W. Dijkstra**, *EWD898* (1984)

* **Teori:** [Modül 1 Rehberi](modules/01-computer-architecture-physics/README.md) · [Not: Horowitz Enerji Duvarı](modules/01-computer-architecture-physics/notes/horowitz-energy-wall.md)
* **Kapsam:** Bellek hiyerarşisi (L1/L2 önbellek, TCM, SRAM, Flash), önbellek tutarlılığı ve DMA çakışmaları, kesme gecikmesi, saat ağaçları, derin uyku modları ve mikrowatt enerji profilleme.
* **Laboratuvar:** [Lab 01 — Zero-CPU DMA Acquisition](labs/lab-01-zero-cpu-dma-acquisition/README.md)

### Modül 2: Modern Sistem Programlama (C++20 ve Embedded Rust)
> *"Erken optimizasyon, programlamadaki tüm kötülüklerin (veya en azından çoğunun) köküdür — ancak gömülü sistemlerde bellek düzenini bilmemek felaketin kendisidir."*
> — **Donald Knuth**'un uyarısının sistem programlama karşılığı

* **Teori:** [Modül 2 Rehberi](modules/02-modern-systems-programming/README.md) · [Not: GC Olmadan Bellek Güvenliği](modules/02-modern-systems-programming/notes/memory-safety-without-gc.md)
* **Kapsam:** Sıfır maliyetli soyutlamalar, heap-free deterministik bellek yönetimi, sabit noktalı (Q15/Q31) aritmetik, CMSIS-DSP/NEON SIMD, `no_std` Embedded Rust sahiplik modeli.
* **Laboratuvar:** [Lab 02 — SIMD vs. Rust DSP Benchmark](labs/lab-02-simd-vs-rust-dsp-benchmark/README.md)

### Modül 3: Gerçek Zamanlı İşletim Sistemleri (RTOS) ve Deterministik Zamanlama
> *"Dağıtık bir sistem, varlığından bile haberdar olmadığınız bir bilgisayarın arızalanmasının sizin bilgisayarınızı kullanılamaz hale getirdiği sistemdir. Çok çekirdekli bir RTOS ise bunun tek bir silikon yongası üzerindeki halidir."*
> — **Leslie Lamport**'un sözünün gömülü çoklu görev uyarlaması

* **Teori:** [Modül 3 Rehberi](modules/03-rtos-and-deterministic-scheduling/README.md) · [Not: Öncelik Terslenmesi Analizi](modules/03-rtos-and-deterministic-scheduling/notes/priority-inversion-analysis.md)
* **Kapsam:** RMS ve EDF zamanlama, öncelik terslenmesi ve kalıtımı, kilit-siz dairesel tamponlar, Zephyr Device Tree mimarisi ve ISR determinizmi.
* **Laboratuvar:** [Lab 03 — Zephyr Sensor Fusion Kernel](labs/lab-03-zephyr-sensor-fusion-kernel/README.md)

### Modül 4: Yapay Zeka Destekli Gömülü Geliştirme ve HIL Doğrulama
> *"Tanrı'ya güveniriz; diğer herkes veri getirmek zorundadır."*
> — **W. Edwards Deming**

* **Teori:** [Modül 4 Rehberi](modules/04-ai-assisted-dev-and-hil-verification/README.md) · [Not: Datasheet'ten Sürücüye Eval Protokolü](modules/04-ai-assisted-dev-and-hil-verification/notes/datasheet-to-driver-evals.md)
* **Kapsam:** LLM ajanlarıyla datasheet ayrıştırma, Clang-Tidy/Cppcheck/Miri statik analizi, Renode ve QEMU emülasyonu, otomatik HIL CI/CD ve fuzzing.
* **Laboratuvar:** [Lab 04 — Renode Automated HIL CI](labs/lab-04-renode-automated-hil-ci/README.md)

### Modül 5: Uç Yapay Zeka (Edge AI) ve Model Sıkıştırma Mühendisliği
> *"Çevremizi o kadar kökten değiştirdik ki, artık bu yeni çevrede var olabilmek için kendimizi de değiştirmemiz gerekiyor — yapay zeka modelleri de buluttan uç silikona inerken aynı dönüşümden geçmek zorundadır."*
> — **Norbert Wiener**, *The Human Use of Human Beings* (1950) temelinde

* **Teori:** [Modül 5 Rehberi](modules/05-edge-ai-and-model-compression/README.md) · [Not: SRAM Bütçeleme Rehberi](modules/05-edge-ai-and-model-compression/notes/sram-budgeting-guide.md)
* **Kapsam:** MACs/FLOPs ve zirve aktivasyon belleği (peak tensor arena), PTQ, QAT (INT8/INT4/1.58-bit), yapısal budama, bilgi damıtma, ExecuTorch/LiteRT/Apache TVM.
* **Laboratuvar:** [Lab 05 — Sub-512KB INT8 Inference](labs/lab-05-sub-512kb-int8-inference/README.md)

### Modül 6: Heterojen Mimari ve Yüksek Performanslı Uç Sistemler (SoC & GPU)
> *"Bu dildeki en tehlikeli cümle şudur: 'Biz bunu hep böyle yaptık.'"*
> — **Grace Hopper**

* **Teori:** [Modül 6 Rehberi](modules/06-heterogeneous-soc-and-edge-linux/README.md) · [Not: Zero-Copy Kamera Boru Hattı](modules/06-heterogeneous-soc-and-edge-linux/notes/zero-copy-camera-pipeline.md)
* **Kapsam:** Yocto/Buildroot, `PREEMPT_RT`, DMA-BUF sıfır kopyalı bellek paylaşımı, CUDA/TensorRT, ROS 2 deterministik yürütücüleri ve termal yönetim.
* **Laboratuvar:** [Lab 06 — Zero-Copy NPU Vision Pipeline](labs/lab-06-zero-copy-npu-vision-pipeline/README.md)

### Modül 7: Fiziksel Yapay Zeka, Otonomi ve Fonksiyonel Güvenlik
> *"Kontrol ve iletişim, hem canlı organizmada hem de makinede ayrılmaz bir bütündür."*
> — **Norbert Wiener**, *Cybernetics* (1948)

* **Teori:** [Modül 7 Rehberi](modules/07-physical-ai-and-functional-safety/README.md) · [Not: Deterministik Güvenlik Kafesi](modules/07-physical-ai-and-functional-safety/notes/deterministic-safety-cage.md)
* **Kapsam:** EKF + RL hibrit kontrol, Control Barrier Functions (CBF), anomali tespiti, ISO 26262 / IEC 61508, hardware watchdog ve fail-safe/fail-operational mimariler.
* **Bitirme Projesi:** [Capstone — Aegis-Edge Autonomous Node](labs/capstone-aegis-edge-node/README.md)

---

## 7. Donanım Listesi ve Başlangıç

* **Tier 1 (MCU & Temel Ölçüm):** [hardware-bom/tier-1-mcu-kit.md](hardware-bom/tier-1-mcu-kit.md)
* **Tier 2 (Heterojen Edge SoC & Sensör Füzyonu):** [hardware-bom/tier-2-heterogeneous-edge.md](hardware-bom/tier-2-heterogeneous-edge.md)
* **Tam Okuma Listesi:** [READING_LIST.md](READING_LIST.md)
* **Ajan & Katkı Protokolü:** [AGENTS.md](AGENTS.md)

Fiziksel kartınız yoksa da hemen başlayabilirsiniz: değişmez (invariant) denetleyicisi, RMS/EDF zamanlama analizörü, DMA güç simülatörü, Lab 04 (fuzz üretici), Lab 05 (SRAM bütçe + Horowitz enerji + SQNR analizi) ve Capstone (Aegis-Edge CBF güvenlik kafesi simülatörü) doğrudan Python ortamında çalıştırılabilir.

```bash
# AGENTS.md değişmezlerini ve tüm Markdown bağlantılarını doğrulayın
python tools/check_invariants.py

# Tüm Python birim testlerini çalıştırın
python -m unittest discover -s tests -v

# Lab 01: Polling vs. IRQ vs. Ping-Pong DMA + WFI güç simülasyonu
python labs/lab-01-zero-cpu-dma-acquisition/scripts/simulate_dma_power.py

# Modül 3 / Lab 03: RMS/EDF ve kesin RTA zamanlama analizi
python tools/rms_edf_analyzer.py

# Lab 05: 512 KB SRAM bütçe, SQNR ve Horowitz 45nm enerji doğrulayıcısı
python labs/lab-05-sub-512kb-int8-inference/scripts/quantize_and_budget.py --verbose

# Capstone: Aegis-Edge güvenlik kafesi simülasyonu
python labs/capstone-aegis-edge-node/scripts/simulate_aegis.py
```

---

## 8. Katkı ve AI Ajan Geliştirme Protokolü (`AGENTS.md` Özeti)

Bu depoya katkıda bulunan hem insan mühendisler hem de otonom kodlama ajanları [AGENTS.md](AGENTS.md) kurallarına tabidir:

* **Donanım Soyutlama Kuralı:** Hiçbir sürücü veya algoritma belirli bir geliştirme kartına körü körüne bağlanamaz; donanım bağımlılıkları Zephyr Device Tree veya Rust HAL trait katmanlarıyla izole edilmelidir.
* **Kanıt Zorunluluğu:** Her laboratuvar veya sürücü PR'ı; bellek ayak izi (Flash/SRAM byte dökümü), en kötü durum çalışma süresi (WCET) ve Renode/QEMU otomatik test çıktısını içermelidir.
* **Dinamik Bellek Yasağı:** Modül 1–5 kapsamındaki mikrodenetleyici kodlarında çalışma zamanında dinamik bellek tahsisi (`malloc`, `calloc`, `realloc`, `new`, `alloc`) kullanılmaz.

## Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.
