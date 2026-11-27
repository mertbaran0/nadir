# 5. Dal — Çoklu Hüzme ile Ortak Ayrıştırma ("bakış açısı değiştirme", G1): Tasarım

Tarih: 9 Kasım 2026 · Dal: `dal-5-cok-huzme` (`dal-4-kiyas` üstüne) · Kaynak fikir: `docs/fikirler/2026-11-08-bakis-acisi-degistirme.md`

## 1. Amaç

Tek hüzmede ayrıştırılamayan **örtüşmeyi** (darbe ile parazitin aynı zaman-frekans bölgesine düşmesi — 4. dal kıyasında
"şişme") birden çok hüzmeyle çözmek ve çözülemediği yerde bunu **sayısal olarak** raporlamak: "bu bileşen bu
gözlemlerde ayrıştırılamaz (kör nokta); şu ek görüş çözerdi" (aday katkı C).

## 2. Matematik

Hüzme k, kanal c, örnek t için toplamsal model:

    x_k(c,t) = g_k · r(c,t) + G_k(θ) · s(c,t) + n_k(c,t)

- `r`: yersel parazit (tüm hüzmelere yaklaşık aynı girer; hüzme kazancı `g_k ≈ 1`, veriden kestirilir).
- `s`: gökteki kaynak; `G_k(θ) = exp(−|θ − b_k|² / 2σ_b²)` bilinen hüzme deseni, `θ` kaynak konumu.
- Her (c, t) için iki bilinmeyen (r, s), N ölçüm. En küçük kareler: `[r, s] = (Aᵀ A)⁻¹ Aᵀ x`, `A = [g, G(θ)]`.
- **Ayrıştırılabilirlik:** `g` ile `G(θ)` arasındaki açı `φ` ve `A`'nın koşul sayısı `κ`. `φ → 0` (vektörler paralel)
  → `Aᵀ A` tekil → **kör nokta**: o gözlem kümesi r ile s'yi ayıramaz. Gürültü artışı ~ `κ`.
- **Öneri:** Kör noktada, ek bir hüzme konumu `b*` için `G(θ)` vektörüne eklenecek bileşen, açıyı en çok büyütecek
  yer olarak hesaplanır (aday ızgarası üzerinde `φ` en büyük olan) ve raporlanır.

Bu, elma örneğinin doğrudan karşılığıdır: önden bakış (tek hüzme) `N = 1`, bilinmeyen 2 → tanımsız; yandan bakış
(ikinci hüzme) `G` vektörünü `g`'den ayırır.

## 3. Mimari kararı: çekirdeğe dokunmadan yeni modül

Çoklu hüzme, çekirdekte "gözlem grubu" kavramı eklenmeden, yükü `(n_huzme, n_kanal, n_ornek)` olan **yeni bir alan
modülü** (`moduller/rf_cok/`) olarak uygulanır; bloklar zaman ekseninde (eksen 2). Bu, genellik iddiasını güçlendirir
(yeni gözlem düzeni = yeni modül, çekirdek değişmez). Çekirdekte gerçek bir "gözlem grubu" (farklı teleskoplar, farklı
zaman/frekans ızgaraları) ileride gerekirse ayrı dal.

## 4. Bileşenler

| Dosya | Ne yapar |
|---|---|
| `moduller/rf_cok/ayrisabilirlik.py` | `ayrisabilirlik(g, G) → {aci_derece, kosul, ayrisabilir, oneri}`; eşik: `φ ≥ 5°` ve `κ ≤ 30` (keyfi, kalibre edilecek); öneri: aday konum ızgarasında açıyı en büyüten ek hüzme |
| `moduller/rf_cok/kazanc.py` | Parazit hüzme kazançlarını `g` veriden kestirir (hüzme ortancası serisine göre güçlü ortak örneklerde EKK; ortalama 1'e normalize) |
| `moduller/rf_cok/gok_aday.py` | Gök adayı bulma: hüzme farkı verisinde (`x_k − ortanca_k`) tek darbe araması; en güçlü hüzme ve hüzmeler arası S/N deseninden `θ` (hüzme merkezleri + aralarındaki ızgarada `G` desenine en iyi uyum); darbe izinin (c,t) maskesi |
| `moduller/rf_cok/ayristiricilar.py` | `OrtakParazit` (küresel): adayların izlerinde `[g, G(θ)]` ile EKK, dışarıda `g` ile EKK; bileşen = `g_k · r` (parazit), parametrelerde her aday için ayrıştırılabilirlik raporu. `GokDarbe` (küresel): aynı EKK'dan `G_k · s` bileşeni. |
| `moduller/rf_cok/modul.py` | `RFCokHuzmeModule`: sentetik klasörü okur (tüm hüzmeler), hüzme konumları/σ_b meta (DOCUMENTED, üretim ayarından), zaman ekseni yardımcıları, gürültü, imzalar (`rfi_ortak`, `frb_cok_huzme`; ayrıştırılamaz bileşen → yarım skor, BİLİNMİYOR yarışır) |
| `sentetik/uretec.py` | Hata düzeltmesi: örtüşme katmanının gerçek değer kaydı `ortusme` bool'u ile ezilmesin (`ortusme_katmani`) |

## 5. Değerlendirme (mini kıyas)

Aynı tohumla, darbe + örtüşen parazit (örtüşme senaryosu ve 4. dalın yoğun geniş bant senaryosu), N = 3 ve 7:
- **Tek hüzme** (merkez hüzme, 3. dal korumalı zincir) vs **çoklu hüzme** (`OrtakParazit`):
  darbenin bilinen konumda S/N'si / parazitsiz referans. Beklenti: tek hüzme şişme ya da yenme; çoklu hüzme 0.8–1.25.
- **Kör nokta:** kaynak hüzmelerden uzak (tüm `G_k` küçük ve orantılı) → `ayrisabilir = False` ve öneri üretilir.

## 6. Testler

- Ayrıştırılabilirlik: paralel vektörler → ayrıştırılamaz; dik → ayrıştırılabilir; öneri açıyı gerçekten büyütür.
- Kazanç kestirimi: üretilen `parazit_kazanc_sapma = 0.05` kazançları ±0.01 içinde.
- Gök adayı: merkez hüzmedeki FRB bulunur, `θ` merkez hüzmeye 0.05° içinde.
- EKK ayrıştırması: gürültüsüz veride r ve s birebir geri; korunum (bileşenler + kalıntı = veri, 1e-10).
- Mini kıyas: yukarıdaki beklenti; sonuçlar test çıktısına yazılır.
- Uçtan uca: çekirdek döngüsü + `RFCokHuzmeModule` → adaylar `rfi_ortak` ve `frb_cok_huzme`; son korunum geçer.
- Üreteç: örtüşme katmanı gerçek değerleri korunur.

**MATLAB (kullanıcı, sonda):** bir (c, t) bloğu için `[g G] \ X` EKK çözümü ve açı/koşul sayısı bağımsız hesaplanır.

## 7. Sınırlar

- Tek kaynak modeli (aday başına bir θ); aynı izde iki gök kaynağı yok.
- Parazitin tüm hüzmelere aynı biçimde (yalnız kazanç farkıyla) girdiği varsayılır; hüzmeye göre farklı parazit (yan
  lob yönlülüğü) modellenmez.
- Hüzme deseni Gauss ve frekanstan bağımsız (üreteçle aynı varsayım).
- Eşikler (`φ ≥ 5°`, `κ ≤ 30`) keyfi.
