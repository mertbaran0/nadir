# 30. Dal Aşama 2 — türden bağımsız temsil + evrişimli otokodlayıcı (ön kayıt TASLAĞI)

Tarih: 12 Kasım 2026 · Durum: **taslak; pencereler henüz dışa aktarılmadı, model eğitilmedi.** Aşama 1 sonucu
(`docs/sonuclar/bilinmeyen_asama1.md`): N3b tutmadı; darboğaz FRB'ye özgü temsil.

## Değişen (Aşama 1'e göre)

- **Temsil** (`gercek/pencere.py`): dağıtılmamış ham dinamik tayf (SVD prizmayla temizlenmiş), 0.1 / 0.5 / 2 s ölçeklerinde,
  her biri 64 × 64; pencere içinde sağlam ölçek. DM, biçim ya da süre varsaymaz. Kanal sayısı farklı aletler 64 satıra ortalanır.
- **Pencereler** (`gercek/pencere_disa.py`): 8 s'lik parçalarda örtüşmeyen 2 s pencereleri (parça başına 3). Roller: A (d1–d8,
  dünya başına 120 rastgele parça) eğitim, B (d9–d20) kalibrasyon, C (d21–d24) denetim; ileri verinin tüm parçaları; katalog
  darbeleri (pencere süpürmenin ortasında); N3 eklemeleri (C dünyaları, tür başına 40, eşleşik süzgeç S/N 15, pencere desenin
  enerji merkezinde) ve aynı kesitlerin eklemesiz hâli; klasik arama bayrağı (aynı eklemeli kesitte S/N ≥ 6, DM 450–650).
- **Model** (Colab, `colab/bilinmeyen_ae.ipynb`): küçük evrişimli otokodlayıcı (3 → 32 → 64 → 128, gizil 64; mimari önceden sabit,
  ayar yok), yalnız A pencereleriyle; erken durdurma A'nın %10'uyla. Puanlar: küresel hata, yerel kalıntı (4 × 4, Aşama 1
  Revizyon 1 tanımı; piksel sapması A'dan), gizil Mahalanobis.
- **Temel çizgi:** aynı pencerelerde PCA (Aşama 1 Revizyon 1). İki model aynı analizle (`gercek/bilinmeyen_ae_analiz.py`) karşılaştırılır.
- **Kalibrasyon ayrıntısı:** yüzdelik sıra F(x) = B'de x'ten kesin küçüklerin payı (B'nin tümünü aşan değer B'nin en büyüğünden
  daha nadir sayılır). Not: Aşama 1'de `cekirdek.bilinmeyen.Kalibrasyon` "küçük ya da eşit" kullanıyordu; orada aşırı değerlerin
  p'si (~0.0017) eşiğin (~0.009) çok altında kaldığı için sonuçlar etkilenmez.

## Ölçütler (Aşama 1 ile aynı tanımlar; sayılar 57644 ön ölçümünden, 57645'ten ÖNCE dondurulur)

- N1 kalibrasyon (C, binom p ≥ 0.01); N2 katalog pencereleri (≥ Wilson alt, ön ölçüm); N3a bilinmeyen türler (≥ Wilson alt, ön ölçüm);
  **N3b** klasik aramanın kaçırdığını yakalama (McNemar tek yönlü p < 0.05).
- Ek karşılaştırma (betimleyici): otokodlayıcı ile PCA'nın N3 oranları.
- "Bilinmeyeni yakalar" iddiası yalnız N3a ve N3b tutarsa yazılır.

## Sıra

1. `python gercek/pencere_disa.py` (iki gün; ~20–30 dk / gün; Lovell bittikten sonra).
2. Dosyalar Drive'a; defter Colab'da çalışır; `puanlar_ae_*.npz` geri gelir.
3. `python gercek/bilinmeyen_ae_analiz.py 57644` → eşikler bu belgeye; commit; sonra 57645.

---

## Ön ölçüm sonucu (57644) — tasarım YETERSİZ; 57645 çalıştırılmadı (12 Kasım 2026)

Pencereler dışa aktarıldı (57644: 11 331, 57645: 11 196 pencere). Otokodlayıcı Colab T4'te eğitildi (kullanıcı çalıştırdı);
PCA aynı pencerelerde. Yalnız 57644 analiz edildi (`data/gercek/pencere/analiz_57644.json`).

| | PCA | Otokodlayıcı | Klasik arama |
|---|---|---|---|
| Bilinmeyen dört tür (zorunlu pencere, %1 saf çeyreği) | 2 / 160 | 3 / 160 | 81 / 160 |
| trombon / dizi / ters / ton | 0 / 1 / 0 / 1 | 0 / 0 / 2 / 1 | 40 / 40 / 1 / 0 |
| Bilinen dağılmış darbe | 1 / 40 | 0 / 40 | 40 / 40 |
| Katalog pencereleri (saatte ≤ 1 eşik) | 0 / 56 | 0 / 56 | — |

**Teşhis (hata denetimiyle):** eklemeli ile eklemesiz pencerelerin farkı piksel başına en çok ~1–2.7 σ; toplam enerji
S/N ~5–10'a karşılık geliyor ve binlerce piksele yayılmış. Saf pencerelerde ~11 000 konumdaki rastgele en büyük yerel puan
(~3.5 σ) bu sinyallerin üstünde. Yani eşleşik süzgeç S/N 15'lik sinyaller, varsayımsız (dedisperse edilmemiş) temsilde gürültüden
ayrılamıyor: **türden bağımsızlık duyarlılığı düşürüyor** (bilinen ödünleşim). Klasik arama doğru DM'de toplayarak aynı
sinyalleri yakalıyor. Bu tasarımla eşikler anlamsız olacağı için **asıl sınama (57645) çalıştırılmadı**; 57645 sonraki
tasarım için kullanılmamış kalıyor.

**Sonraki tasarım için seçenekler (kullanıcıyla değerlendirilecek):** (A) iki kademe — DM ızgarasında (negatif DM'ler dahil)
hizalanmış duyarlı görüntüler + ham çok ölçekli pencereler; (B) duyarlılık eğrisi — yakalamanın S/N'ye (15, 30, 60, 120) göre
ölçülmesi, böylece "varsayımsız temsil hangi parlaklıkta bilinmeyeni görür" sorusu sayıyla yanıtlanır.
