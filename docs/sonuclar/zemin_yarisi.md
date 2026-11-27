# Zemin yarışı (11. dal) — gerçek veride ortak zemini ayırma

Beyin fırtınası 1'in fikirleri (kullanıcı) → yöntemler: `moduller/rf/zemin.py`. Tasarım ve önceden yazılı ölçüt: `docs/superpowers/specs/2026-11-09-zemin-yarisi-design.md`. Veri: FRB 121102 (Arecibo, 2 gün). Kod: `gercek/zemin_yarisi.py`, `gercek/ekleme_sinavi.py`.

**Ölçüt:** bir yöntem ancak (1) ters zaman kontrolünden seçilen eşikte (saatte ≤ 1 yanlış alarm, aday kurallarıyla) ZDMF'den fazla katalog darbesi bulursa (eşitse daha az katalog dışı adayla) VE (2) gerçek veriye eklenen düşük DM'li (20–100, S/N 15) darbelerde ekleme konumundaki S/N medyanı ZDMF'ninkinden büyükse kazanır.

| Yöntem | Eşik (ters) | Ters en yüksek S/N | Bulunan / 133 (eşikte) | Katalog dışı (eşikte) | Bulunan (S/N ≥ 6) | Katalog dışı (S/N ≥ 6) | Düşük DM ekleme S/N medyanı | Yüksek DM ekleme S/N medyanı | Karar |
|---|---|---|---|---|---|---|---|---|---|
| ham | 30.0 | 48.8 | 3 | 6 | 121 | 5965 | 14.1 | 14.8 | ölçüt 1: ✗, ölçüt 2: ✗ |
| zdmf | 18.5 | 32.1 | 8 | 8 | 124 | 6676 | 14.4 | 14.9 | kıyas |
| rf_korumali | 30.0 | 48.2 | 3 | 6 | 120 | 6081 | 14.1 | 14.8 | ölçüt 1: ✗, ölçüt 2: ✗ |
| medyan_zemin | 30.0 | 43.4 | 3 | 5 | 124 | 6720 | 14.7 | 15.0 | ölçüt 1: ✗, ölçüt 2: ✓ |
| komsu_fark | 26.7 | 33.9 | 3 | 2 | 119 | 4229 | 6.6 | 12.2 | ölçüt 1: ✗, ölçüt 2: ✗ |
| svd_prizma | 8.2 | 10.8 | 76 | 13 | 126 | 545 | 14.2 | 14.3 | ölçüt 1: ✓, ölçüt 2: ✗ |
| hizli_avci | 30.0 | 49.1 | 3 | 7 | 123 | 7008 | 14.1 | 14.7 | ölçüt 1: ✗, ölçüt 2: ✗ |
| kalbur | 30.0 | 48.9 | 3 | 7 | 121 | 5852 | 14.5 | 14.7 | ölçüt 1: ✗, ölçüt 2: ✓ |
| etiketle | 30.0 | 50.0 | 3 | 7 | 121 | 6372 | 14.2 | 14.8 | ölçüt 1: ✗, ölçüt 2: ✗ |

Not: "Bulunan (eşikte)" sınıflandırıcısız, yalnız S/N eşiğiyle; sınıflandırıcı (rapor `frb121102.md` §6) ZDMF üzerinde eğitildi. Kazanan bir yöntem çıkarsa sınıflandırıcı onun adaylarıyla yeniden eğitilip sınanmalı (ayrı adım).

Yorum (sonuçlar görüldükten sonra yazıldı): `docs/sonuclar/zemin_yarisi_yorum.md`.
