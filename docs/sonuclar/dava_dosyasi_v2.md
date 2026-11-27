# Dava dosyası v2 — ayrılmış sınav kümesinde (14. dal)

Ön kayıt (G′/Y′ kanıtları hesaplanmadan commit edildi): `docs/superpowers/specs/2026-11-10-dava-dosyasi-v2-design.md`. Kalibrasyon yalnız v1'in G/Y kümesiyle; sınav, hiç kullanılmamış G′ (sınıflandırıcının reddettiği katalog darbeleri) ve Y′ (kullanılmamış ters adaylar) üzerinde. Kod: `gercek/dava.py`.

Seçilen kanıtlar (LOO AUC ≥ 0.6, grup içi |ρ| ≤ 0.5) ve lojistik ağırlıkları: snr_ham +0.91, ses +1.23, bant_fwhm +0.26, en_parlak_kanal_payi +0.29, dm0_orani -0.04, w_ms +0.12, f_merkez -0.12, cevre_orani +0.14; sabit -1.22.

| Sürüm | G′ (n) | Y′ (n) | G′ 'gerçek' (TPR) | Y′ 'gerçek' (FPR) | Dengeli kesinlik | Ham kesinlik | G′ 'yanlış' | Y′ 'yanlış' |
|---|---|---|---|---|---|---|---|---|
| v2 (lojistik) | 33 | 209 | 5 (0.15) | 0 (0.000) | 1.000 | 1.000 | 0.00 | 0.67 |
| v1 (naif toplam) | 33 | 209 | 20 (0.61) | 7 (0.033) | 0.948 | 0.741 | 0.12 | 0.77 |

**H6** (v2 dengeli kesinlik ≥ 0.95 ve TPR ≥ 0.30): **RED**.

## 29 katalog dışı aday (v2) — yalnız keşif niteliğinde

| Gün | t (s) | DM | S/N | Sonsal | Karar |
|---|---|---|---|---|---|
| 57645 | 3657.57 | 564.5 | 9.1 | 0.998 | gerçek |
| 57644 | 4078.74 | 594.9 | 7.0 | 0.994 | gerçek |
| 57645 | 347.65 | 566.2 | 9.2 | 0.993 | gerçek |
| 57645 | 1565.99 | 582.9 | 9.7 | 0.992 | gerçek |
| 57645 | 3214.26 | 566.2 | 8.5 | 0.991 | gerçek |
| 57644 | 313.25 | 561.2 | 7.9 | 0.950 | bilinmiyor |
| 57644 | 2852.28 | 560.9 | 9.0 | 0.926 | bilinmiyor |
| 57645 | 3170.67 | 564.5 | 7.6 | 0.888 | bilinmiyor |
| 57645 | 2226.55 | 565.8 | 7.0 | 0.887 | bilinmiyor |
| 57644 | 2938.95 | 571.3 | 7.2 | 0.881 | bilinmiyor |
| 57645 | 1060.42 | 569.5 | 6.4 | 0.858 | bilinmiyor |
| 57645 | 3408.38 | 567.5 | 7.1 | 0.833 | bilinmiyor |
| 57645 | 2004.31 | 564.8 | 6.4 | 0.813 | bilinmiyor |
| 57645 | 3582.53 | 570.8 | 8.6 | 0.807 | bilinmiyor |
| 57645 | 1851.97 | 561.2 | 6.6 | 0.781 | bilinmiyor |
| 57645 | 2317.41 | 509.4 | 7.0 | 0.762 | bilinmiyor |
| 57645 | 1395.67 | 561.8 | 6.8 | 0.746 | bilinmiyor |
| 57645 | 4434.24 | 560.8 | 6.9 | 0.732 | bilinmiyor |
| 57645 | 263.22 | 568.2 | 6.5 | 0.692 | bilinmiyor |
| 57645 | 1373.98 | 564.5 | 7.5 | 0.691 | bilinmiyor |
| 57645 | 2553.43 | 578.5 | 6.7 | 0.489 | bilinmiyor |
| 57645 | 4958.89 | 458.0 | 6.0 | 0.288 | bilinmiyor |
| 57645 | 4558.05 | 561.8 | 6.4 | 0.272 | bilinmiyor |
| 57645 | 4947.29 | 606.9 | 6.1 | 0.109 | bilinmiyor |
| 57645 | 2486.42 | 537.5 | 6.8 | 0.089 | bilinmiyor |
| 57644 | 5860.75 | 568.0 | 9.3 | 0.079 | bilinmiyor |
| 57645 | 2452.21 | 565.5 | 6.6 | 0.026 | yanlış |
| 57644 | 5964.38 | 472.8 | 6.9 | 0.013 | yanlış |
| 57645 | 3552.41 | 474.0 | 6.1 | 0.008 | yanlış |

Özet: gerçek 5, bilinmiyor 21, yanlış 3.

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/dava_dosyasi_v2_yorum.md`.
