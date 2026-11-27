# 64. Dal (F2) — Lovell sıfır dünyalarında sızıntı sınaması (ön kayıt)

Tarih: 26 Kasım 2026. **Hiçbir ekleme yapılmadan ve sonuç görülmeden yazıldı.**

## Neden

Hakem raporu (A3, F2): Lovell'de C (kanal blok permütasyonu) ve R (zaman tersi) aileleri sızıntı (a) sınanmadan kullanıldı;
sertifika (41. dal S2) bunu uyarı olarak yazıyor. Arecibo'da bu ölçüm 15. dalda yapılmıştı (C 2/80, R 3/80; tavan 4/80).

## Yöntem (`gercek/lovell_sizinti.py`; 15. dalın `sizinti_olc` mantığı, Lovell hattıyla)

1. **Liste:** 5 düzey (hedef S/N 8, 15, 30, 60, 120) × 40 ekleme = 200 ekleme, aile başına aynı liste (tohum 6402).
   Her ekleme: 31 Lovell dosyasından rastgele biri; zaman t ~ U(4.5, süre − 4.5) s; DM ~ U(455, 645); genişlik
   log-düzgün 1–10 ms; merkez frekans aktif bandın içinde düzgün; FWHM log-düzgün 80–1000 MHz. C için dünya kimliği
   9–16 arasında sırayla.
2. **Pencere:** `pencere_lovell._oku` ile t − 4 s'den başlayan 8 s (Ek 1 kuralı: tam kanal dağılma katı, seyreltme 3,
   normalleştirme). Darbe pencerenin ortasına `bilinmeyen_tur._darbe` ile eklenir ve toplam enerjisi hedef S/N'ye
   ölçeklenir (√ΣP² = S/N; 40. dalın `ekle_ve_bul` kuralı).
3. **Önce ekle, sonra dönüştür:** C: `dunya.permutasyon(..., blok_ici_ters=True)`; R: zaman tersi. Sonra
   `lovell_ag.parca_adaylari` (Gram SVD temizleme + tek darbe araması, DM 450–650, eşik 6).
4. **Ölçüm:** pencere ortasının ±2 s'si içindeki en yüksek aday S/N'si, eklemeli (v) ve eklemesiz (y) aynı dönüşümle.
   **Sızıntı** ⇔ v ≥ 6 ve v − y ≥ 0.5 (15. dalın `s1_ozet` kuralı).

## Kapılar

- **K1:** C ailesinde S/N 8 ve 15'te toplam sızıntı ≤ 4/80.
- **K2:** R ailesinde S/N 8 ve 15'te toplam sızıntı ≤ 4/80.
- Betimleyici: S/N 30, 60, 120'de sızıntı (Arecibo'da parlak darbeler sızıyordu; maske bunun için).

## Sonucun sertifikaya etkisi (önceden sabit)

Sızıntı sayıları 41. dalın S2 ailelerine `sizinti` olarak verilir (tavan 4/80) ve sertifika yeniden hesaplanır. Bir aile (a)
sınamasından kalırsa `denetle` onu siler; sertifikanın yeni durumu ve hız aralığı makaleye olduğu gibi yazılır. İki aile de
geçerse "leakage was not measured" cümlesi ölçülen değerlerle değiştirilir; S2 kapısının kararı değişmez (ayrı kapı).

## Çapraz doğrulama

Sayım ve kapı kararı `matlab/lovell_sizinti_capraz.m` ile CSV'den yeniden hesaplanır. Eklemenin kendisi (darbe üretimi)
36. ve 40. dallarda kullanılan aynı işlevdir.

## Sınırlar

- Pencere 8 s; bir dosyada gerçek darbe pencereye düşebilir; eklemesiz karşılaştırma bunu ayırır.
- Hedef S/N enerji ölçeğidir; aramanın bulduğu S/N farklıdır (temizleme ve DM ızgarası).
- Koşu yerelde 6 süreçle; birkaç saat sürebilir.
