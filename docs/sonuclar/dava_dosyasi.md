# Dava dosyası — tek tek aday için kalibre kanıt birleştirme (14. dal)

Ön kayıt (sonuçlardan önce commit edildi): `docs/superpowers/specs/2026-11-10-dava-dosyasi-design.md`. Kod: `gercek/kanit.py`, `gercek/dava.py`. Kanıtların gücü yalnız cevabı bilinen gruplarda ölçüldü: G = katalogla eşleşen gerçek darbeler, Y = ters zaman kesin yanlışları, ikisi de tarama S/N ≤ 12 (n_G = 59, n_Y = 129). İncelenen 29 aday kalibrasyonda kullanılmadı.

## 1. Kanıtların tek tek gücü (G ∪ Y, birini dışarıda bırakarak log LR'nin AUC'si)

| Kanıt | AUC | Dosyada |
|---|---|---|
| snr_ham | 0.95 | evet |
| ses | 0.93 | evet |
| bant_fwhm | 0.85 | evet |
| en_parlak_kanal_payi | 0.79 | evet |
| dm0_orani | 0.76 | evet |
| w_ms | 0.72 | evet |
| f_merkez | 0.63 | evet |
| cevre_orani | 0.63 | evet |
| bilesen_orani | 0.59 | evet |
| alfa_sapma | 0.58 | evet |
| dchi2 | 0.50 | evet |
| negatif_dm_snr | 0.50 | evet |

## 2. H5 — dosyanın kendisinin sınaması (LOO)

- "Gerçek" kararlarının kesinliği: **0.852** (ölçüt ≥ 0.95); Y'den "gerçek" denen: 8.
- G'nin "gerçek" kararı alan oranı: **0.78** (ölçüt ≥ 0.30).
- Y'nin "yanlış" kararı alan oranı: 0.81; G'nin yanlışlıkla "yanlış" denen oranı: 0.03.
- **H5: RED** — adaylara verilen kararlar yalnız keşif niteliğinde.

Kalibrasyon dışı (S/N > 12) bilinen öğeler: G 28/34 "gerçek"; Y 0/0 "gerçek".

## 3. 29 katalog dışı aday

| Gün | t (s) | DM | S/N | Sonsal | Karar | En büyük katkılar (log LR) |
|---|---|---|---|---|---|---|
| 57645 | 347.65 | 566.2 | 9.2 | 1.000 | gerçek | snr_ham +3.0, alfa_sapma +3.0, ses +2.9 |
| 57645 | 2004.31 | 564.8 | 6.4 | 1.000 | gerçek | alfa_sapma +3.0, bant_fwhm +3.0, cevre_orani +2.6 |
| 57645 | 3170.67 | 564.5 | 7.6 | 1.000 | gerçek | alfa_sapma +3.0, bant_fwhm +3.0, cevre_orani -3.0 |
| 57645 | 3657.57 | 564.5 | 9.1 | 1.000 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, ses +2.9 |
| 57645 | 3408.38 | 567.5 | 7.1 | 1.000 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.6 |
| 57645 | 3214.26 | 566.2 | 8.5 | 1.000 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, ses +2.9 |
| 57645 | 1395.67 | 561.8 | 6.8 | 1.000 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.7 |
| 57644 | 313.25 | 561.2 | 7.9 | 1.000 | gerçek | alfa_sapma +3.0, bant_fwhm +3.0, cevre_orani -3.0 |
| 57645 | 1851.97 | 561.2 | 6.6 | 0.999 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.6 |
| 57645 | 3582.53 | 570.8 | 8.6 | 0.999 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.4 |
| 57644 | 4078.74 | 594.9 | 7.0 | 0.998 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, ses +2.9 |
| 57645 | 4434.24 | 560.8 | 6.9 | 0.998 | gerçek | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.5 |
| 57645 | 263.22 | 568.2 | 6.5 | 0.988 | gerçek | bant_fwhm +3.0, alfa_sapma -1.8, en_parlak_kanal_payi +1.5 |
| 57644 | 2938.95 | 571.3 | 7.2 | 0.988 | gerçek | alfa_sapma +3.0, bant_fwhm +3.0, dm0_orani -3.0 |
| 57645 | 1565.99 | 582.9 | 9.7 | 0.985 | gerçek | snr_ham +3.0, bilesen_orani -3.0, alfa_sapma -3.0 |
| 57645 | 2553.43 | 578.5 | 6.7 | 0.971 | gerçek | alfa_sapma -3.0, cevre_orani +2.4, ses +1.5 |
| 57645 | 2226.55 | 565.8 | 7.0 | 0.932 | bilinmiyor | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.7 |
| 57645 | 2317.41 | 509.4 | 7.0 | 0.913 | bilinmiyor | bant_fwhm -3.0, ses +2.9, cevre_orani +2.3 |
| 57644 | 2852.28 | 560.9 | 9.0 | 0.850 | bilinmiyor | bant_fwhm +3.0, dm0_orani -3.0, cevre_orani -3.0 |
| 57644 | 5860.75 | 568.0 | 9.3 | 0.744 | bilinmiyor | alfa_sapma +3.0, cevre_orani -3.0, snr_ham -2.3 |
| 57645 | 4558.05 | 561.8 | 6.4 | 0.576 | bilinmiyor | alfa_sapma -3.0, bant_fwhm +3.0, cevre_orani +2.7 |
| 57645 | 1060.42 | 569.5 | 6.4 | 0.396 | bilinmiyor | alfa_sapma -3.0, dchi2 -3.0, ses +2.9 |
| 57645 | 3552.41 | 474.0 | 6.1 | 0.369 | bilinmiyor | alfa_sapma +3.0, bant_fwhm -3.0, cevre_orani +2.7 |
| 57645 | 1373.98 | 564.5 | 7.5 | 0.366 | bilinmiyor | alfa_sapma -3.0, dchi2 -3.0, cevre_orani +2.7 |
| 57645 | 2486.42 | 537.5 | 6.8 | 0.016 | yanlış | alfa_sapma -3.0, bant_fwhm -3.0, cevre_orani +2.5 |
| 57645 | 4947.29 | 606.9 | 6.1 | 0.003 | yanlış | snr_ham -3.0, alfa_sapma -3.0, bant_fwhm -3.0 |
| 57645 | 2452.21 | 565.5 | 6.6 | 0.002 | yanlış | alfa_sapma -3.0, dchi2 -3.0, snr_ham -2.9 |
| 57645 | 4958.89 | 458.0 | 6.0 | 0.001 | yanlış | alfa_sapma -3.0, bant_fwhm -3.0, dchi2 -1.6 |
| 57644 | 5964.38 | 472.8 | 6.9 | 0.000 | yanlış | bant_fwhm -3.0, en_parlak_kanal_payi -3.0, cevre_orani -3.0 |

Özet: gerçek 16, bilinmiyor 8, yanlış 5. Önsel 0.5 (bilgisiz).

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/dava_dosyasi_yorum.md`.
