# FRB 121102 — katalog dışı adayların doğrulaması (svd_prizma + sınıflandırıcı, 13. dal)

Sınıflandırıcıdan bağımsız testler, ham 81.92 µs veride (seyreltme yok). Kod: `gercek/dogrulama.py`, `gercek/dogrulama_calistir.py`. Testlerin gücü, cevabı bilinen iki kontrol grubunda ölçüldü: **katalog** (sınıflandırıcının kabul ettiği ve katalogla eşleşen = gerçek darbe) ve **ters** (ters zaman adayları = kesin yanlış; sınıflandırıcıyı en çok yanıltanlar + S/N 6.5–10 arası rastgele).

**"Tutarlı" ölçütü (sonuçlardan önce sabitlendi):** tam çözünürlükte S/N ≥ 6.5, |ΔDM| ≤ 5.0 pc/cm³, en az 1 alt bantta (4 parça) S/N ≥ 5.

## 1. Testlerin gücü (kontrol grupları) ve katalog dışı adaylar

| Grup | n | Tutarlı | Tam çöz. S/N (medyan) | \|ΔDM\| medyan | ≥ 1 alt bant | ≥ 2 alt bant |
|---|---|---|---|---|---|---|
| katalog (gerçek darbe) | 93 | 90% | 10.6 | 0.8 | 98% | 74% |
| ters (kesin yanlış) | 129 | 22% | 6.3 | 1.6 | 47% | 9% |
| **katalog dışı** | 29 | 66% | 7.2 | 1.1 | 83% | 45% |

## 2. DM kümelenmesi — ampirik boş dağılım

Yanlış adayların DM dağılımı varsayılmadı, ölçüldü: tutulan günün en yüksek puanlı %10 ters adayının (33 aday) DM'lerinin 9.1%'i 560–575 penceresinde. Katalog dışı 29 adaydan 20 tanesi pencerede; yanlış olsalardı beklenen 2.6; P(≥ 20) ≈ 7e-15. Fazlalık (≈ 17) gerçek darbe sayısının kaba bir tahminidir.

## 3. Aday bazında

| Gün | t (s) | DM | S/N | Tam çöz. S/N | DM (tam) | Alt bant S/N | Anlamlı | Tutarlı |
|---|---|---|---|---|---|---|---|---|
| 57644 | 313.25 | 561.2 | 7.9 | 7.7 | 560.3 | 3.1, 4.9, 8.8, 4.0 | 1 | evet |
| 57644 | 2852.28 | 560.9 | 9.0 | 7.5 | 564.0 | 2.9, 7.4, 8.2, 3.1 | 2 | evet |
| 57644 | 2938.95 | 571.3 | 7.2 | 8.4 | 559.3 | 3.5, 3.3, 5.8, 11.5 | 2 | hayır |
| 57644 | 4078.74 | 594.9 | 7.0 | 8.8 | 594.9 | 10.4, 2.9, 2.8, 4.0 | 1 | evet |
| 57644 | 5860.75 | 568.0 | 9.3 | 6.2 | 576.7 | 7.7, 3.0, 3.5, 2.8 | 1 | hayır |
| 57644 | 5964.38 | 472.8 | 6.9 | 4.5 | 475.5 | 2.5, 2.0, 4.5, 2.5 | 0 | hayır |
| 57645 | 263.22 | 568.2 | 6.5 | 7.4 | 567.2 | 5.7, 5.4, 3.7, 3.2 | 2 | evet |
| 57645 | 347.65 | 566.2 | 9.2 | 10.8 | 564.0 | 11.8, 5.8, 3.0, 3.5 | 2 | evet |
| 57645 | 1060.42 | 569.5 | 6.4 | 7.3 | 563.5 | 2.8, 7.3, 3.4, 3.0 | 1 | hayır |
| 57645 | 1373.98 | 564.5 | 7.5 | 7.7 | 564.2 | 6.5, 5.2, 3.0, 2.8 | 2 | evet |
| 57645 | 1395.67 | 561.8 | 6.8 | 7.2 | 562.9 | 3.2, 6.6, 4.5, 3.4 | 1 | evet |
| 57645 | 1565.99 | 582.9 | 9.7 | 10.4 | 583.0 | 9.2, 10.2, 3.7, 3.2 | 2 | evet |
| 57645 | 1851.97 | 561.2 | 6.6 | 7.4 | 561.3 | 7.4, 5.2, 2.2, 3.4 | 2 | evet |
| 57645 | 2004.31 | 564.8 | 6.4 | 7.2 | 564.4 | 7.3, 4.6, 3.2, 2.0 | 1 | evet |
| 57645 | 2226.55 | 565.8 | 7.0 | 7.2 | 567.1 | 2.5, 6.6, 5.8, 3.2 | 2 | evet |
| 57645 | 2317.41 | 509.4 | 7.0 | 5.8 | 513.9 | 6.7, 4.5, 3.5, 3.1 | 1 | hayır |
| 57645 | 2452.21 | 565.5 | 6.6 | 5.9 | 561.6 | 3.1, 4.7, 3.1, 3.2 | 0 | hayır |
| 57645 | 2486.42 | 537.5 | 6.8 | 6.6 | 536.7 | 3.9, 4.7, 4.1, 4.5 | 0 | hayır |
| 57645 | 2553.43 | 578.5 | 6.7 | 7.0 | 577.4 | 6.8, 5.5, 3.5, 2.9 | 2 | evet |
| 57645 | 3170.67 | 564.5 | 7.6 | 9.3 | 564.4 | 2.7, 7.3, 8.1, 3.2 | 2 | evet |
| 57645 | 3214.26 | 566.2 | 8.5 | 9.0 | 566.2 | 3.3, 4.2, 13.6, 2.8 | 1 | evet |
| 57645 | 3408.38 | 567.5 | 7.1 | 7.0 | 567.3 | 9.2, 4.4, 2.9, 3.2 | 1 | evet |
| 57645 | 3552.41 | 474.0 | 6.1 | 4.9 | 476.7 | 4.2, 3.3, 2.2, 1.8 | 0 | hayır |
| 57645 | 3582.53 | 570.8 | 8.6 | 6.3 | 569.7 | 3.3, 2.2, 5.3, 7.0 | 2 | hayır |
| 57645 | 3657.57 | 564.5 | 9.1 | 9.3 | 563.9 | 5.1, 4.3, 6.9, 4.3 | 2 | evet |
| 57645 | 4434.24 | 560.8 | 6.9 | 7.0 | 562.0 | 2.6, 3.0, 8.0, 4.3 | 1 | evet |
| 57645 | 4558.05 | 561.8 | 6.4 | 6.6 | 563.1 | 3.3, 5.3, 5.4, 3.9 | 2 | evet |
| 57645 | 4947.29 | 606.9 | 6.1 | 5.0 | 604.1 | 2.9, 2.9, 3.7, 2.6 | 0 | hayır |
| 57645 | 4958.89 | 458.0 | 6.0 | 8.6 | 459.7 | 3.9, 4.4, 3.9, 7.8 | 1 | evet |

## 4. Keşifsel: S/N eşleştirilmiş karşılaştırma ve karışım tahmini

**Önceden sabitlenmedi** (sonuçlar görüldükten sonra yapıldı): katalog grubu daha parlak olduğundan S/N ≤ 10 alt kümeleri karşılaştırıldı. Katalog dışı grup gerçek (oran a) ve yanlış (oran b) adayların karışımıysa, gözlenen oran c için gerçek kesri f = (c − b) / (a − b).

| Ölçü (S/N ≤ 10) | katalog (a) | ters (b) | katalog dışı (c) | f = (c−b)/(a−b) |
|---|---|---|---|---|
| tutarlı | 0.83 (n=47) | 0.22 (n=128) | 0.66 (n=29) | 0.71 → ≈ 21 gerçek |
| ≥ 2 alt bant | 0.64 (n=47) | 0.09 (n=128) | 0.45 (n=29) | 0.65 → ≈ 19 gerçek |

## Yorum

Sonuçlar görüldükten sonra yazıldı: `docs/sonuclar/svd_dogrulama_yorum.md`.
