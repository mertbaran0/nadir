# Derin öğrenme: aday resimlerinden öğrenen evrişimli ağ (18. dal)

Ön kayıt (ağ eğitilmeden commit edildi): `docs/superpowers/specs/2026-11-11-derin-ag-design.md`. Eğitim Colab'da, kullanıcı tarafından çalıştırıldı (GPU, PyTorch 2.14.1, tohum 18). Kod: `gercek/goruntu.py`, `colab/derin_ag_kaynak.py`, `gercek/derin_ag_analiz.py`.

**Girdi:** her aday için 13 261 resim, 2 × 64 × 64. Kanal 1 frekans–zaman, kanal 2 DM–zaman ("röntgen").

**Protokol (15. dalınkiyle aynı):**
- Bir günün A dünyalarıyla eğitilir: ~1 550 olumlu, ~1 000–1 300 olumsuz.
- Eşik öbür günün B dünyalarından seçilir (saatte ≤ 1 yanlış alarm).
- Denetim hiç kullanılmamış C dünyalarında yapılır.
- Katalog yalnız son ölçümde kullanılır.

## Ön kayıtlı kararlar

| Sınama | Sonuç |
|---|---|
| **S5 — kalibrasyon** (C dünyalarında eşik üstü, B ile uyumlu mu) | **TUTTU**: B'de 0.97 / saat, C'de 1.34 / saat; p = 0.27 |
| **H12 — CNN, 15. dalın MLP'sinden çok darbe bulur** | **KABUL**: 119 / 133'e karşı 105 / 133; yalnız CNN 16, yalnız MLP 2; McNemar p = 0.0007 |

## Yalnız raporlananlar

**Röntgen katkısı.** Yalnız frekans–zaman resmiyle eğitilen CNN 100 / 133 buldu: MLP'den (105) farksız, iki kanallı CNN'den (119) 19 eksik. Kalibrasyonu da tuttu (p = 0.50). Yani kazancın tamamı DM–zaman resminden geliyor.

| Gün | Sürüm | Eşik (olasılık) | Bulunan / katalog | Katalog dışı | B / C eşik üstü |
|---|---|---|---|---|---|
| 57644 | CNN (iki kanal) | 0.160 | 48 / 56 | 50 | 19 / 8 |
| 57645 | CNN (iki kanal) | 0.458 | 71 / 77 | 47 | 18 / 9 |
| 57644 | CNN (yalnız frekans–zaman) | 0.792 | 41 / 56 | 21 | 19 / 2 |
| 57645 | CNN (yalnız frekans–zaman) | 0.269 | 59 / 77 | 23 | 18 / 7 |

**Katalog dışı adaylar (keşif; hipotez — doğrulanmadı).** İki kanallı CNN 97 katalog dışı aday kabul etti.

- **DM kümelenmesi:** 68'i (%70) DM 560–575'te. Aynı eşiği aşan sıfır dünya adaylarında (54 kesin yanlış) bu pay %9.
- **Bağımsız liste:** 18'i, yalnız Hewitt ve ark.'nın bulduğu 36 darbeyle ±0.5 s içinde çakışıyor. MLP'nin adaylarında bu sayı 11'di.
- **Örtüşme:** MLP'nin 45 katalog dışı adayından 42'si bu listede.
- **Komşuluk:** 3 aday bir katalog darbesine 1 s'den yakın (aynı darbenin parçası olabilir); geri kalanı uzak.
- **Uyarı:** q değerleri bu adayların hepsine ≤ 0.05 veriyor. Bunun dayandığı varsayım, ileri verideki sahte oranın sıfır dünyalardakiyle aynı olması. DM dağılımı bu varsayımın burada tam tutmadığını düşündürüyor: 11 aday kaynağın DM'inden uzak (540–600 dışında). Ayrıntı yorumda.

Yorum: `docs/sonuclar/derin_ag_yorum.md`.

---

## 67. dal (E4) — Yayımlanan ağırlıklarla yeniden üretim (26 Kasım 2026)

Not: `docs/superpowers/specs/2026-11-26-agirlik-e4-not.md` (sonuçtan önce; kapı değil). 18. dalın ağırlıkları kaydedilmemişti.
40. dalda aynı tarifle (tohum 18) eğitilip Drive'a kaydedilen gün modelleri (Lovell'e donmuş taşınan ağlar) `colab/agirlik_e4.py`
ile pickle'siz `.npz`'ye çevrildi (SHA-256: `docs/MODEL_WEIGHTS.md`) ve Arecibo adayları gün bazında çapraz puanlandı
(torch 2.14.1, CUDA). Değerlendirme `py -I gercek/agirlik_e4.py` (18. dal protokolü, eşikler değişmeden kurallarla).

| | 18. dal (kayıtlı koşu) | yayımlanan ağırlıklar |
|---|---|---|
| Bulunan katalog darbesi (133'te) | 119 | **120** |
| S5: B / C eşik üstü, P | 37 / 17, 0.27 | 37 / 11, 0.87 |
| Ortak / yalnız birinde | 117 | 3 yeni, 2 kayıtlıda |

Fark aynı tarifin iki GPU eğitimi arasındaki belirlenimsizliktir. Makalenin manşeti (119) ön kayıtlı koşunun sonucu olarak
kalır; Code availability'de yayımlanan ağırlıklarla 120/133 yazılır.
