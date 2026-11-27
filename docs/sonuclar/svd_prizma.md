# SVD prizma — sabit yanlış alarmda geri bulma (12. dal)

Ön kayıt (sonuçlardan önce commit edildi): `docs/superpowers/specs/2026-11-10-svd-prizma-design.md`. Kod: `gercek/geri_bulma.py`. Gerçek veriye (FRB 121102, 2 gün) 400 darbe eklendi (8 S/N düzeyi × 50; DM 455–645); tam arama zinciri; bulundu = eklenen varışa ±50 ms içinde, aday kurallarına uyan ve S/N'si yöntemin ters zaman eşiğini (saatte ≤ 1 yanlış alarm) aşan aday.

| Yöntem | Eşik (birleşik) | Eşik 57644 / 57645 | S/N 6 | S/N 7 | S/N 8 | S/N 9 | S/N 10 | S/N 12 | S/N 15 | S/N 20 | Toplam bulunan | S/N50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| zdmf | 18.5 | 22.3 / 15.2 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.02 | 0.98 | 51/400 | 17.5 |
| svd_prizma | 8.2 | 8.2 / 9.0 | 0.08 | 0.24 | 0.70 | 0.90 | 1.00 | 1.00 | 1.00 | 1.00 | 296/400 | 7.6 |
| svd_zdmf | 8.7 | 8.1 / 8.9 | 0.06 | 0.06 | 0.36 | 0.86 | 0.96 | 1.00 | 1.00 | 1.00 | 265/400 | 8.3 |

**H1** (svd_prizma, zdmf'den çok bulur; McNemar tek yönlü, p < 0.01): p = 1.77e-74 → **KABUL**.
**H2** (svd_zdmf, svd_prizma'dan çok bulur): p = 1.00e+00 → **RED** (daha basit olan svd_prizma tercih edilir).

Not: S/N düzeyi, eklenen darbenin ideal (beyaz gürültüde) kutu S/N'sidir; gerçek veride bulunan S/N temizleme ve gürültü yapısına göre farklıdır. S/N50: %50 bulma oranının düzeyler arası doğrusal ara değeri.

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/svd_prizma_yorum.md`.
