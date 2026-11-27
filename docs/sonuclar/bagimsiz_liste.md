# Bağımsız bir ekibin darbe listesiyle karşılaştırma (16. dal)

Ön kayıt (tablo açılmadan commit edildi): `docs/superpowers/specs/2026-11-11-bagimsiz-liste-design.md`. Kod: `gercek/bagimsiz_liste.py`. Bağımsız liste: Hewitt ve ark. 2022 (MNRAS 515, 3577), Zenodo 10.5281/zenodo.7181266; 478 darbenin varış zamanı. Karşılaştırılan: 15. dalın yeni sınıflandırıcısının kabul ettiği 45 katalog dışı aday (31 tanesi q ≤ 0.05).

Hizalama yalnız iki listenin ortak darbeleriyle yapıldı (katalog dışı adaylara bakılmadan): t_A = a + b · t_H.

| Gün | Aggarwal (A) | Hewitt (H) | Ortak | Hizalama çifti | Artık (MAD) | b − 1 | H_yeni | Eşleşen aday (N) | Rastlantı beklentisi | Karar |
|---|---|---|---|---|---|---|---|---|---|---|
| 57644 | 56 | 56 | – | 11 | – | – | – | – | – | HİZALANAMADI |
| 57645 | 77 | 76 | – | 14 | – | – | – | – | – | HİZALANAMADI |

**Toplam:** H_yeni = 0, eşleşen aday N = 0 (bunların 0 tanesi q ≤ 0.05), rastlantı beklentisi 0.00 → **B1: HİZALANAMADI**.
Yalnız rapor: H_yeni'nin 0 tanesi S/N ≥ 6 ileri adaylarımız arasında (sınıflandırıcı kabul etmese bile).

| Gün | t (s) | DM | S/N | q | Hewitt listesinde |
|---|---|---|---|---|---|

## Keşif niteliğinde (ön kayıt DIŞI): geniş toleransla karşılaştırma

Ön kayıtlı hizalama ölçütü (artık MAD ≤ 10 ms) tutmadı: iki listenin zaman tanımları darbeden darbeye ±0.25 s kadar saçılıyor. Bu yüzden aşağıdaki analiz ön kayıt dışıdır. Tolerans ±0.5 s; aday eşleşmeleri sayılmadan önce sabitlendi; rastlantı beklentisi aynı kaydırma kontrolüyle ölçüldü.

| Gün | Hewitt (H) | Aggarwal (A) | Ortak | Yalnız H (H_yeni) | Yalnız A | Artık MAD | Eşleşen adayımız | Rastlantı beklentisi (en çok) | H_yeni'den S/N ≥ 6 adayımız olan |
|---|---|---|---|---|---|---|---|---|---|
| 57644 | 56 | 56 | 38 | 18 | 18 | 91 ms | 4 | 0.00 (0) | 14 |
| 57645 | 76 | 77 | 58 | 18 | 19 | 148 ms | 7 | 0.07 (1) | 17 |

**Toplam (keşif):** Hewitt listesinde olup Aggarwal kataloğunda olmayan 36 darbe var. Katalog dışı 45 adayımızın **11 tanesi** bunlarla çakışıyor (9 tanesi q ≤ 0.05); zaman kaydırmalı kontrolde beklenen rastlantı 0.07. Ayrıca bu 36 darbenin 31 tanesi S/N ≥ 6 ileri adaylarımız arasında (sınıflandırıcı saatte ≤ 1 yanlış alarm eşiğinde hepsini kabul etmedi).

| Gün | t (s) | DM | S/N | q | Hewitt zamanından fark |
|---|---|---|---|---|---|
| 57644 | 313.25 | 561.2 | 7.9 | 0.023 | +210 ms |
| 57644 | 1280.11 | 566.6 | 6.6 | 0.070 | -121 ms |
| 57644 | 3503.89 | 564.6 | 8.8 | 0.023 | -115 ms |
| 57644 | 4125.61 | 570.3 | 7.6 | 0.070 | +217 ms |
| 57645 | 347.65 | 566.2 | 9.2 | 0.012 | +182 ms |
| 57645 | 1851.97 | 561.2 | 6.6 | 0.023 | +161 ms |
| 57645 | 2004.31 | 564.8 | 6.4 | 0.026 | +178 ms |
| 57645 | 2226.55 | 565.8 | 7.0 | 0.012 | +262 ms |
| 57645 | 2475.91 | 566.5 | 6.7 | 0.012 | +245 ms |
| 57645 | 3408.38 | 567.5 | 7.1 | 0.012 | -45 ms |
| 57645 | 3582.53 | 570.8 | 8.6 | 0.012 | +121 ms |

Sınır: iki liste aynı teleskop kaydından üretildi. Çakışma, farklı bir ekibin ve farklı bir hattın aynı olayı astrofiziksel saydığını gösterir; rastgele gürültüye karşı bağımsız bir kanıt değildir. Adayın Hewitt listesinde olmaması yanlış olduğunu göstermez.

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/bagimsiz_liste_yorum.md`.
