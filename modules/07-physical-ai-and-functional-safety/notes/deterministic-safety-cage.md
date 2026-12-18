# Deterministik Güvenlik Kafesi (Control Barrier Functions — CBF)

> *"Bir yapay zeka modeline fiziksel bir aktüatörün tam yetkisini vermek, emniyet valfi olmayan bir buhar kazanını deneme-yanılmayla ısıtmaya benzer."*

---

## 1. İleri Değişmezlik (Forward Invariance) Fikri (Ames et al., 2019)

Sistem durumunu $x$ ile, güvenli bölgeyi ise sürekli türevlenebilir bir $h(x)$ fonksiyonunun pozitif olduğu küme ile tanımlayalım:

$$\mathcal{C} = \{ x \mid h(x) \ge 0 \}$$

Eğer sistem $x(0) \in \mathcal{C}$ noktasından başlarsa ve her adımda kontrol girdisi $u$ şu eşitsizliği sağlarsa, sistem **asla** güvenli kümeden çıkmaz:

$$\dot{h}(x, u) + \alpha(h(x)) \ge 0$$

Burada $\alpha > 0$, sınıra yaklaştıkça frenlemenin ne kadar yumuşak/sert olacağını belirleyen sınıf-$\mathcal{K}$ fonksiyonudur.

---

## 2. Güvenlik Filtresi (CBF-QP / 1D Kapalı Form)

Yapay zeka politikası bir nominal komut $u_{\text{nom}}$ önerir. Güvenlik kafesi, $u_{\text{nom}}$'a **en yakın** ama CBF koşulunu sağlayan $u_{\text{safe}}$ komutunu seçer:

$$u_{\text{safe}} = \arg\min_u \frac{1}{2} \| u - u_{\text{nom}} \|^2 \quad \text{s.t.} \quad \dot{h}(x, u) + \alpha h(x) \ge 0$$

* Sistem sınırdan çok uzaktaysa ($h(x) \gg 0$): $u_{\text{safe}} = u_{\text{nom}}$ (AI'ya hiç müdahale edilmez!).
* Sistem sınıra yaklaşıyorsa ($h(x) \to 0^+$): Kademeli olarak $u$ kırpılır ve sınır ihlali engellenir.
* AI tamamen saçma/OOD bir komut üretirse (ör. duvara tam gaz): Güvenlik kafesi komutu anında güvenli sınıra çeker ve **kara kutu (black-box)** kaydına `SHIELD_INTERVENTION` olayı yazar.

---

## 3. MCU Uygulama Detayı

1 boyutlu veya ayrıştırılabilir çok boyutlu aktüatörlerde bu optimizasyon, ağır bir QP çözücüsü olmadan **mikrosaniyeler içinde kapalı formda (`fmaxf`/`fminf`)** çözülür. Bu, `labs/capstone-aegis-edge-node/src/safety_shield.c` dosyasında sıfır dinamik bellek ile uygulanmıştır.
