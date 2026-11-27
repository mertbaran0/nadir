# 66. Dal (C3) — Sıfır dünyaların bağımlılığı: blok ve dosya düzeyinde yeniden örnekleme (ön kayıt)

Tarih: 26 Kasım 2026. **Yeniden örnekleme hiç koşulmadan yazıldı.**

## Neden

Hakem raporu (C3): beş blokta hiçbir blok yerinde kalmadan en çok 44 sıra var; dünyalar aynı verinin yeniden dizilişleridir.
Kalibrasyon kapılarındaki binom ve Poisson P değerleri adayların bağımsız olduğunu varsayar. Aynı zaman dilimindeki parazit
her dünyada aday üretebilir; bu durumda gerçek belirsizlik daha büyüktür.

## Dürüstlük notu

Sayımlar önceden görüldü: Arecibo CNN'i eşik (d9–d20) / denetim (d21–d24) dünyalarında 37 / 17 (18. dal S5, P = 0.27);
Lovell dondurulmuş ağı 41. dal S2'de C ailesinde eşik / denetim kümelerinde ve c_p = 0.0088. Yeniden örneklenmiş dağılımlar
hiç hesaplanmadı.

## Yöntem (`gercek/blok_yeniden.py`)

**Birim.** Arecibo: gün içinde 60 s'lik zaman blokları (parlak ileri maskesi düşülmüş süreyle). Lovell: dosya (31 dosya).
Bir blok örneklendiğinde **o bloğun bütün dünyalardaki** adayları birlikte alınır (dünyalar arası bağımlılık korunur).

**İstatistik.** Eşik üstü aday sayıları k_B (eşik dünyaları) ve k_C (denetim dünyaları); denetim payı π = k_C/(k_B + k_C).
Bağımsızlık ve kalibrasyon altında beklenen π₀ = n_C/(n_B + n_C) (dünya sayısı oranı; her dünya aynı blokları kapsadığı için
sabit): Arecibo 4/16, Lovell 4/12. Eşikler değişmez (18. dal gün eşikleri; 41. dal S2 eşiği 0.712).

**Yeniden örnekleme.** 9 999 tekrar, tohum 6601 (Arecibo) ve 6602 (Lovell); Arecibo'da gün tabakalı (her gün kendi blok
sayısı kadar), Lovell'de 31 dosya. Her tekrarda π* (k_B* + k_C* = 0 ise tekrar sayılmaz, sayısı raporlanır) ve dünya saati
başına hız (k_B* + k_C*)/(saat*). %95 yüzdelik aralıklar.

**Karşılaştırma.** Bağımsızlık varsayımlı aralıklar: π için Clopper–Pearson, hız için Garwood. Genişlik oranı (blok /
bağımsız) raporlanır.

## Kapılar

- **C3a (Arecibo):** π'nin blok aralığı π₀ = 0.25'i içerir (S5 kalibrasyonu bağımlılık hesaba katılınca da tutar).
- **C3b (Lovell):** π'nin dosya aralığı π₀ = 1/3'ü **içermez** (41. dal S2 (c) uyuşmazlığı bağımlılık hesaba katılınca da
  sürer). Öngörü yok; iki yön de makaleye yazılır.

## Betimleyici

Blok boyu duyarlılığı (Arecibo 8 s ve 300 s); aralık genişlik oranları; hız aralıkları (makaledeki 0.80–1.38 /sa ve Lovell
0.75–4 /sa ile karşılaştırma).

## Makaleye yazma kuralı

- Her iki durumda Discussion'daki bağımsızlık sınırı cümlesine blok aralıkları ve genişlik oranı eklenir.
- **C3a tutmazsa:** Arecibo kalibrasyonu bağımlılık altında tutmuyor diye yazılır ve manşet hızı aralık olarak verilir.
- **C3b tutmazsa:** Lovell'deki kalibrasyon uyuşmazlığının bağımlılıkla açıklanabildiği yazılır; S2 kapısının kararı
  değişmez.

## Çapraz doğrulama

Blok tabloları (blok başına k_B, k_C, saat) ve Python'un yeniden örnekleme indisleri CSV'ye yazılır; `matlab/blok_capraz.m`
tabloları adaylardan bağımsız yeniden kurar, aynı indislerle π* ve hız aralıklarını hesaplar.

## Sınırlar

- 60 s blok, bağımlılığın bloklar arasında sönmesini varsayar; duyarlılık 8 s ve 300 s ile gösterilir.
- Lovell'de 31 birim az; yüzdelik aralık kaba olacaktır.
