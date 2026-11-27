# SVD prizma + aday sınıflandırıcı (12. dal)

Ön kayıt (sonuçlardan önce commit edildi): `docs/superpowers/specs/2026-11-10-svd-siniflandirici-design.md`. Sınıflandırıcı hattı 8.–10. daldakiyle aynı (katalogsuz eğitim, gün gün çapraz, eşik tutulan günün ters adaylarından saatte ≤ 1 yanlış alarm); yalnız temizleme ZDMF yerine SVD prizma. Kod: `gercek/svd_siniflandirici.py`.

| Sistem | Bulunan / 133 |
|---|---|
| zdmf + sınıflandırıcı (10. dal) | 80 |
| svd_prizma, yalnız S/N eşiği (11. dal) | 76 |
| **svd_prizma + sınıflandırıcı** | **93** |

**H3** (svd+sınıflandırıcı > zdmf+sınıflandırıcı; McNemar tek yönlü, p < 0.05): p = 5.31e-03 → **KABUL**.
**H4** (svd+sınıflandırıcı > svd yalnız S/N): p = 2.44e-04 → **KABUL**.

Yalnız svd+sınıflandırıcının bulduğu: 18; yalnız zdmf+sınıflandırıcının bulduğu: 5.

| Sınanan gün | Model | Eşik (olasılık) | Ters adaylar (eşiği aşan) | İleri aday | Bulunan / katalog | Katalog dışı |
|---|---|---|---|---|---|---|
| 57644 | mlp | 0.9997 | 188 (1) | 344 | 35 / 56 | 6 |
| 57645 | mlp | 0.9761 | 150 (1) | 326 | 58 / 77 | 23 |

Katalog dışı 29 aday (**hipotez — doğrulanmadı**); 15 tanesi DM 560–575'te. 10. dalda parazit benzeri işaretlenen 9 adaydan yeniden görünen: 0.

| Gün | t (s) | DM | W (ms) | S/N |
|---|---|---|---|---|
| 57644 | 5860.746 | 568.0 | 9.18 | 9.3 |
| 57644 | 2852.284 | 560.9 | 5.9 | 9.0 |
| 57644 | 313.252 | 561.2 | 1.97 | 7.9 |
| 57644 | 2938.946 | 571.3 | 19.66 | 7.2 |
| 57644 | 4078.736 | 594.9 | 5.9 | 7.0 |
| 57644 | 5964.38 | 472.8 | 1.31 | 6.9 |
| 57645 | 1565.99 | 582.9 | 19.66 | 9.7 |
| 57645 | 347.646 | 566.2 | 3.93 | 9.2 |
| 57645 | 3657.565 | 564.5 | 9.18 | 9.1 |
| 57645 | 3582.533 | 570.8 | 5.9 | 8.6 |
| 57645 | 3214.261 | 566.2 | 3.93 | 8.5 |
| 57645 | 3170.671 | 564.5 | 1.97 | 7.6 |
| 57645 | 1373.982 | 564.5 | 1.97 | 7.5 |
| 57645 | 3408.38 | 567.5 | 3.93 | 7.1 |
| 57645 | 2226.554 | 565.8 | 3.93 | 7.0 |
| 57645 | 2317.406 | 509.4 | 13.11 | 7.0 |
| 57645 | 4434.237 | 560.8 | 3.93 | 6.9 |
| 57645 | 1395.668 | 561.8 | 5.9 | 6.8 |
| 57645 | 2486.415 | 537.5 | 5.9 | 6.8 |
| 57645 | 2553.431 | 578.5 | 2.62 | 6.7 |
| 57645 | 1851.972 | 561.2 | 1.31 | 6.6 |

Not: kesit 5 s, tarama parçası ~10 s; SVD'nin kip sayısı pencere uzunluğuna bağlı (ön kayıtta yazılı fark).

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/svd_siniflandirici_yorum.md`.
