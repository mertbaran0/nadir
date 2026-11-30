# 40. dal — Öğrenen görüntü ağı Lovell'de (sonuç)

Ön kayıt: `docs/superpowers/specs/2026-11-19-ag-lovell-design.md` (resim ve puan görülmeden yazıldı). Kod: `gercek/lovell_ag.py`
(resimler), `colab/ag_lovell_tek_hucre.py` (eğitim/puan, Colab GPU, torch 2.14.1+cu130), `gercek/lovell_ag_analiz.py` (ölçütler).
Çıktı: `data/lovell/ag/sonuc.json`.

## Veri

1113 aday resmi (31 dosya): eğitim dünyaları d1–d4 → 93 aday + 696 ekleme (744 eklemenin %94'ü aramayla bulundu), eşik
d9–d16 → 173, denetim d21–d24 → 105, ileri → 46. Maske (parlak ileri ±2 s) 55 dünya adayı. Eşik dünyası süresi 3.97 sa,
denetim 1.99 sa.

## Ölçütler (sınama: 23 dosya, 24 liste darbesi)

| Ölçüt | Sonuç | Karar |
|---|---|---|
| **K1 (A, dondurulmuş Arecibo ağı)** ≥ 19/24 | **24/24** (eşik puan 0.711, eşik dünyalarında 1 YA/sa) | **TUTTU** |
| **K2 (A)** denetim dünyaları uyumlu (p ≥ 0.01) | eşik üstü: eşik 3 (3.97 sa), denetim 8 (1.99 sa); p = 0.0088 | **TUTMADI** |
| **K3 (B, Lovell'de yeniden eğitim)** K1 | 8/24 (eşik 0.991) | **TUTMADI** |
| K3 (B) K2 | eşik 3, denetim 4; p = 0.23 | tuttu |

Betimleyici:
- Ön uç (S/N ≥ 8.58, 28. dal kuralı) aynı adaylarla 19/24 — 28. dalın Ek 1 sonucuyla birebir (uygulama denetimi).
  A ağı ön ucun bulduklarının hepsini + 5 fazlasını buldu (yalnız ağ 5, yalnız ön uç 0; McNemar tek yönlü p = 0.031).
- A – B: yalnız A 16, yalnız B 0 (p = 1.5e-5). Ön ölçüm grubu (8 dosya, 8 darbe): A 7/8, ön uç 6/8, B 1/8.
- Katalog dışı eşik üstü (sınama, A): 2 aday — DM 470 / S/N 6.2 / p 0.93 ve DM 557 / S/N 7.3 / p 0.89. Denetim dünyası
  hızıyla (~4/sa) ileri verinin 0.38 saatinde ~1.5 yanlış alarm beklenir; **bulgu değil**.

## Yorum

1. **Dondurulmuş ağ aktarılıyor (asıl soru):** Arecibo'da (64 kanal, 1.4 GHz) eğitilip ağırlıkları hiç değişmeyen ağ, başka
   teleskopta (Lovell, 800 kanal → 64 grup) katalog darbelerinin tamamını buldu ve ön ucun S/N kuralından anlamlı biçimde iyi.
2. **Yanlış alarm hızı dünyadan dünyaya taşınmıyor (K2 tutmadı):** eşik dünyalarında 0.75/sa iken denetim dünyalarında 4/sa.
   Sayılar küçük (3 ve 8); eşik, eşik dünyalarındaki yalnız 3 adayla belirlendi. Makalede "eşik 1 YA/sa" iddiası Lovell için
   **yazılamaz**; doğru ifade: "Lovell'de gözlenen yanlış alarm hızı 0.75–4 /sa aralığında, eşik ayarı oynak". Nedeni
   (permütasyon dünyalarının 800 kanallı veride heterojenliği mi, küçük örnek mi) açık soru.
3. **Yeniden eğitim (B) başarısız:** az sayıda olumsuz örnek (93 aday, maskeden sonra daha az) ve yapay eklemelere karşı ağ aşırı
   emin (eşik 0.991) ve gerçek darbeleri tanımıyor. Ders: küçük yeni-alet verisinde baştan eğitmek yerine dondurulmuş ağ.
4. **Gözlem (hipotez, bulgu değil):** ön ölçüm dosyası 57762_12049_…_000022'de eşik üstü S/N 26.6, p = 1.00 aday t = 52.076 s;
   katalogda bu dosya için t = 57.075 s yazıyor — tam 5.00 s fark. Katalog yazım hatası ya da iki ayrı darbe olabilir; ham veride
   iki zamana doğrudan bakılarak denetlenmeli.

## Ön kayıttan sapma (açıkça)

İlk analiz koşusunda `calistir` liste darbelerine pencere kenarı süzgeci (4.5 < t < 55.5 s) uyguladı ve sınamada 20 darbe
saydı; ön kayıt 24 darbe diyor ve tarama dosyanın tamamını kapsıyor. Süzgeç kaldırıldı (test: `test_liste_on_kayittaki_24_darbe`);
eşikler, puanlar ve ölçütler değişmedi. İlk koşuda da K1 (A) 20/20 ≥ 19 TUTTU, K2 aynıydı.

## Ek kontrol: 57762 dosyasındaki 5.00 s fark (`araclar/lovell_5s_kontrol.py`)

Dosyanın ileri taramasında tek aday var (t = 52.076 s, DM 559, S/N 26.6); katalog zamanı 57.075 s'de aday yok. Doğrudan
DM 450–650 taraması (±0.2 s):

| Zaman | Ham veri | Temizlenmiş |
|---|---|---|
| 52.076 s (aday) | S/N 20.6, DM 560, t = 52.0755 | **S/N 26.2, DM 560**, t = 52.0755 |
| 57.075 s (katalog) | S/N 10.3, DM 650 (aralık kenarı), t = 57.27 — ortak kip/parazit | S/N 4.8 (gürültü) |

Diğer 31 liste darbesinin hepsi ±0.05 s içinde eşleştiği için zaman kuralı doğru. DM 560 FRB 20121102A'nınki. En olası
açıklama katalog satırında yazım hatası (52.075 → 57.075); **doğrulanmadı** — Rajwade ve ark. 2020 tablosuyla karşılaştırılmalı.
Ölçütler değişmez (ön kayıt kataloğu olduğu gibi kullanır; ön ölçüm grubunda A 7/8'in kaçırdığı bu darbedir).

Şekil: `docs/sonuclar/sekil/lovell_57762_5s.png` (`araclar/lovell_5s_ciz.py`) — 52.076 s'de DM 560'ta hizalanmış geniş bantlı
darbe (~2 ms), 57.075 s'de yalnız gürültü.

### Yayımlanmış tabloyla karşılaştırma (19 Kasım 2026)

Rajwade ve ark. 2020 (MNRAS, doi 10.1093/mnras/staa1237; arXiv:2003.03596v2) Tablo 2, darbe 7: topo-merkezli MJD 57762.155348
(1712 MHz), S/N 23, DM 559.8, genişlik 1.7 ms. Dosya adından (MJD_saniye_…_sıra; dosya başı = saniye + 60 × sıra) dosya içi
zamana çevrildi (`MJD` 6 ondalık ≈ 0.09 s çözünürlük):

| Dosya | Liste (R1_filelist) | Tablodan | Liste − tablo |
|---|---|---|---|
| 57611_…_000003 | 56.145 | 57.14 | −0.99 |
| 57625_…_000026 | 4.232 | 4.92 | −0.68 |
| 57625_…_000027 | 26.484 | 27.43 | −0.94 |
| 57758_…_000023 | 22.698 | 23.68 | −0.98 |
| 57763_…_000025 | 7.833 | 7.76 | +0.07 |
| **57762_…_000022** | **57.075** | **53.07** | **+4.01** |

Diğer satırlarda liste ile tablo ~1 s içinde tutarlı (dosya adındaki başlangıç saniyesinin yuvarlanması); yalnız 57762 satırı
~5 s sapıyor. Tablonun verdiği zaman, bu ~1 s kaymayla ~52.1 s'ye düşer — aramanın bulduğu 52.076 s ile uyumlu; S/N (23 / 26),
DM (559.8 / 560) ve genişlik (1.7 / 1.5 ms) de uyumlu. **Sonuç:** Zenodo'daki R1_filelist.txt dosyasında bu satır yanlış
(57.075 yerine ≈ 52.075); darbe gerçek ve yayımlanmış tablodaki darbe 7'dir. Ön kayıtlı ölçümler kataloğu olduğu gibi
kullandığı için değişmez; makalede dipnot olarak yazılır (ön ölçüm grubunda A doğru konumu bulmuş, katalog yanlış).

### Ek (26 Kasım 2026, hakem raporu A6): ~1 s kaymanın kaynağı

`py -I araclar/lovell_tstart.py` — filterbank başlığındaki `tstart` ile dosya adından hesaplanan başlangıç karşılaştırıldı
(tar arşivinden yalnız başlık okundu). Beş dosyada `tstart` dosya adının 1.000 s sonrası, 57763 dosyasında 0.000 s.
Başlık başlangıcıyla tablo zamanları: liste − tablo = 0.00, +0.31, +0.05, +0.02, +0.07 s; 57762 dosyasında **+5.00 s**
(tablo 52.07 s; arama 52.076 s). Önceki "~1 s deneysel kayma" açıklaması böylece başlıktan doğrulandı. Betimleyicidir;
ön kayıtlı ölçümler değişmez.

### Ek 2 (26 Kasım 2026, hakem raporu 2 §3): tablonun bütün satırları

Rajwade ve ark. 2020 Tablo 2'nin 32 satırı arXiv HTML sürümünden alındı (`data/lovell/katalog_tablo/rajwade2020_tablo2.csv`;
topo-merkezli MJD, 1712 MHz). `py -I araclar/lovell_tstart.py tum`: her darbe, başlık tstart'ı ve dosya süresi içine düştüğü
dosyaya atandı; liste ile tablo zamanı farkı (`data/lovell/katalog_tablo/karsilastirma.json`):

- 30 darbe açık veri setindeki dosyalara düşüyor; **15 ve 16 numaralı darbelerin (MJD 57781.77) dosyası açık sette yok**.
- 29 darbede liste − tablo = −0.40 ile +0.32 s arası (ortanca +0.06 s).
- **7 numaralı darbe (57762_…_000022): +5.01 s.** Seçim yok; tablonun bütün satırları karşılaştırıldı.


> **Güncel not (30 Kasım 2026).** Yukarıdaki "30 darbe / 15 ve 16 numaralı darbelerin dosyası açık sette yok" cümlesi katalog betiğindeki sembolik bağlantı hatasından geliyordu (hakem raporu 4, Ö1); düzeltilmiş sayım: 32 darbenin 32'si açık dosyalarda (`data/lovell/katalog_tablo/karsilastirma_r4.json`). Kayıt değiştirilmedi.
