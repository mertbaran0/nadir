# Sıfır dünyalar — darbenin var olamadığı kontrol kopyaları (15. dal)

Ön kayıt (hiçbir dünya taranmadan commit edildi): `docs/superpowers/specs/2026-11-10-sifir-dunyalar-design.md`. Kod: `gercek/dunya.py`, `gercek/dunya_deney.py`, `gercek/dunya_analiz.py`. Veri: FRB 121102 (Arecibo, 2 gün). Dünya = aktif 53 kanal 5 bloğa bölünür, her blok kendi içinde ters çevrilir, bloklar hiçbiri yerinde kalmayacak sırayla dizilir; zaman değişmez. Roller: d1–d8 eğitim (A), d9–d20 eşik (B), d21–d24 denetim (C), td1–td3 ters zaman + karıştırma.

Parlak darbe maskesi (ileri taramada S/N ≥ 15 adayların ±2 s çevresi): 57644: 6 aralık, kalan 1.651 saat; 57645: 9 aralık, kalan 1.530 saat.

## S1 — Sızıntı (darbe ekle, sonra karıştır)

| Eklenen S/N | n | Sızıntı (yeni aday S/N ≥ 6) | En yüksek sızan S/N |
|---|---|---|---|
| 8 | 40 | 0 | 0.0 |
| 15 | 40 | 2 | 6.3 |
| 30 | 40 | 12 | 7.3 |
| 60 | 40 | 32 | 9.9 |
| 120 | 40 | 38 | 11.5 |

**S1** (S/N 8 ve 15'te toplam sızıntı ≤ 4 / 80): 2 → **TUTTU**. Daha parlak darbeler kırıntı bırakıyor; maske (S/N ≥ 15) bunun için.

## S2 — Karıştırma tarafsız mı, zaman oku

**S2a:** ters zaman kontrolünde S/N ≥ 6 aday 328; td1–td3 ortalaması 391.3; oran 1.19 (ölçüt 0.85–1.18). S/N ≥ 8: ters 4, td toplamı 26, koşullu binom p = 0.204 (ölçüt ≥ 0.01) → **TUTMADI**.

S2b (yalnız rapor) — dünya başına ortalama aday sayısı, iki gün toplamı:

| S/N eşiği | İleri dünyalar (d1–d8) | Ters dünyalar (td1–td3) | Ters zaman (karıştırmasız) |
|---|---|---|---|
| ≥ 6 | 366.1 | 391.3 | 328 |
| ≥ 7 | 21.0 | 36.3 | 17 |
| ≥ 8 | 4.1 | 8.7 | 4 |

## Ek 1 — S2a neden tutmadı ve düzeltilmiş denetim

Ön kayıt Ek 1 (ilk sonuçlar görüldükten sonra, aşağıdaki ölçümlerden önce commit edildi). **Teşhis:** td dünyaları geçerli bir darbesiz kontrol değil. Zamanı ters çevirmek süpürme yönünü çevirir, blok içinde kanal sırasını ters çevirmek onu bir kez daha çevirir; darbe blok blok yeniden toplanır. Tasarım hatasıdır; ileri dünyaları (d) etkilemez.

| Eklenen S/N | td sızıntısı (zaman ters + blok içi ters) | tn sızıntısı (zaman ters, blok içi çevirme yok) |
|---|---|---|
| 8 | 2 / 40 (en yüksek 6.5) | 0 / 40 (en yüksek 0.0) |
| 15 | 15 / 40 (en yüksek 11.7) | 3 / 40 (en yüksek 7.0) |
| 30 | 31 / 40 (en yüksek 20.1) | 11 / 40 (en yüksek 7.0) |
| 60 | 39 / 40 (en yüksek 23.7) | 28 / 40 (en yüksek 9.6) |
| 120 | 36 / 40 (en yüksek 28.2) | 35 / 40 (en yüksek 9.8) |

- **T1** (öngörü: td'de S/N 15 sızıntısı ≥ %50): 15 / 40 → **TUTMADI**.
- **S1′** (tn'de S/N 8 ve 15 toplam sızıntı ≤ 4 / 80): 3 → **TUTTU**.
- **S2a′** (ters zaman ile tn1–tn3; ölçütler S2a ile aynı): S/N ≥ 6 aday 328'e karşı ortalama 342.7, oran 1.04; S/N ≥ 8: 4'e karşı toplam 11, p = 1.000 → **TUTTU**.

**Sonuç: Ek 1'in koşullarından en az biri tutmadı (T1); Ek 1'in karar kuralı gereği H7 ve H8 iddia edilmez.** Sayılar keşif niteliğinde raporlanır.

## H9 — Önceki sınıflandırıcının kör noktası

12. dalın sınıflandırıcısı, kendi ters zaman eşiğinde, ileri dünyalarda (d1–d24) ortalama **1.00 yanlış alarm / saat** veriyor (dünyalar arası std 0.54; en az 0.00, en çok 1.89). Denetim: ters dünyalarda (td1–td3) 3.25 / saat. Ölçüt ≥ 2.5 / saat → **H9 RED**.

## Yeni sınıflandırıcı — eşik (B), kalibrasyon (C), geri kazanım

| Sınanan gün | Sürüm | Eğitim (olumlu / toplam) | Model | Eşik | Bulunan / katalog | Katalog dışı |
|---|---|---|---|---|---|---|
| 57644 | yeni (öbür günün A dünyaları) | 1940 / 3214 | mlp | 0.9109 | 42 / 56 | 15 |
| 57644 | önceki, dünya eşiğiyle | 3878 / 4028 | mlp | 0.9996 | 36 / 56 | 6 |
| 57644 | ortak (iki günün A dünyaları) | 3874 / 6795 | mlp | 0.8296 | 41 / 56 | 16 |
| 57644 | önceki, kendi ters eşiğiyle | – | – | 0.9997 | 35 / 56 | – |
| 57645 | yeni (öbür günün A dünyaları) | 1934 / 3581 | mlp | 0.5772 | 63 / 77 | 30 |
| 57645 | önceki, dünya eşiğiyle | 3891 / 4079 | mlp | 0.9785 | 58 / 77 | 22 |
| 57645 | ortak (iki günün A dünyaları) | 3874 / 6795 | mlp | 0.6487 | 61 / 77 | 24 |
| 57645 | önceki, kendi ters eşiğiyle | – | – | 0.9761 | 58 / 77 | – |

**S3 — kalibrasyon:** eşiği aşan aday B dünyalarında 37 (38.2 saat, 0.97/saat), hiç kullanılmamış C dünyalarında 12 (12.7 saat, 0.94/saat); koşullu binom p = 1.000 (ölçüt ≥ 0.01) → **TUTTU**.

**S4 — q denetimi:** dört C dünyası sahte gözlem sayıldığında q ≤ 0.05 çıkan aday toplamı 0 (ölçüt ≤ 1) → **TUTTU**.

## H7 — Aynı (dünya) eşiğinde geri kazanım

| Sistem | Bulunan / 133 |
|---|---|
| önceki sınıflandırıcı, kendi ters eşiğiyle (12. dal) | 93 |
| önceki sınıflandırıcı, dünya eşiğiyle (saatte ≤ 1) | 94 |
| **yeni sınıflandırıcı, dünya eşiğiyle** | **105** |
| ortak eğitim (H7b, ikincil) | 102 |

**H7** (yeni > önceki, aynı dünya eşiğinde; McNemar tek yönlü p < 0.05): yalnız yeni 13, yalnız önceki 2; p = 3.69e-03 → **KABUL**.
**H7b** (ortak eğitim > yeni): yalnız ortak 2, yalnız yeni 5; p = 9.38e-01.

## H8 — Katalog dışı adaylara tek tek yanlış alarm hızı

Yeni sınıflandırıcının kabul ettiği katalog dışı aday: 45 (36 tanesi DM 560–575'te). **q ≤ 0.05 olan: 31** — S2a/S3/S4'ten en az biri tutmadığı için **iddia edilmez**, yalnız keşif niteliğinde.
FAR = (k + 1) / T; k = adayın gününün B ∪ C dünyalarında puanı ≥ adayınki olan aday sayısı. q: bu aday ve daha güçlüleri arasında beklenen yanlış oranı. **Hipotez düzeyinde sonuçtur; bağımsız veriyle doğrulanmadı.**

| Gün | t (s) | DM | W (ms) | S/N | FAR (1/saat) | q | Önceki 29'da | Dava v2 |
|---|---|---|---|---|---|---|---|---|
| 57644 | 2852.28 | 560.9 | 5.9 | 9.0 | 0.038 | 0.012 | evet | bilinmiyor |
| 57645 | 347.65 | 566.2 | 3.9 | 9.2 | 0.041 | 0.012 | evet | gerçek |
| 57645 | 1060.42 | 569.5 | 3.9 | 6.4 | 0.041 | 0.012 | evet | bilinmiyor |
| 57645 | 2226.55 | 565.8 | 3.9 | 7.0 | 0.041 | 0.012 | evet | bilinmiyor |
| 57645 | 2475.91 | 566.5 | 1.3 | 6.7 | 0.041 | 0.012 | hayır | – |
| 57645 | 3170.67 | 564.5 | 2.0 | 7.6 | 0.041 | 0.012 | evet | bilinmiyor |
| 57645 | 3214.26 | 566.2 | 3.9 | 8.5 | 0.041 | 0.012 | evet | gerçek |
| 57645 | 3408.38 | 567.5 | 3.9 | 7.1 | 0.041 | 0.012 | evet | bilinmiyor |
| 57645 | 3582.53 | 570.8 | 5.9 | 8.6 | 0.041 | 0.012 | evet | bilinmiyor |
| 57645 | 3657.57 | 564.5 | 9.2 | 9.1 | 0.041 | 0.012 | evet | gerçek |
| 57645 | 4434.24 | 560.8 | 3.9 | 6.9 | 0.041 | 0.012 | evet | bilinmiyor |
| 57644 | 313.25 | 561.2 | 2.0 | 7.9 | 0.114 | 0.023 | evet | bilinmiyor |
| 57644 | 2938.95 | 571.3 | 19.7 | 7.2 | 0.114 | 0.023 | evet | bilinmiyor |
| 57644 | 3503.89 | 564.6 | 13.1 | 8.8 | 0.114 | 0.023 | hayır | – |
| 57645 | 1395.67 | 561.8 | 5.9 | 6.8 | 0.123 | 0.023 | evet | bilinmiyor |
| 57645 | 1851.97 | 561.2 | 1.3 | 6.6 | 0.123 | 0.023 | evet | bilinmiyor |
| 57645 | 2317.41 | 509.4 | 13.1 | 7.0 | 0.123 | 0.023 | evet | bilinmiyor |
| 57645 | 1373.98 | 564.5 | 2.0 | 7.5 | 0.163 | 0.026 | evet | bilinmiyor |
| 57645 | 2004.31 | 564.8 | 3.9 | 6.4 | 0.163 | 0.026 | evet | bilinmiyor |
| 57645 | 3736.16 | 534.8 | 9.2 | 7.2 | 0.163 | 0.026 | hayır | – |
| 57644 | 3823.66 | 582.5 | 9.2 | 7.0 | 0.227 | 0.033 | hayır | – |
| 57644 | 4078.74 | 594.9 | 5.9 | 7.0 | 0.227 | 0.033 | evet | gerçek |
| 57645 | 413.72 | 567.8 | 2.0 | 6.3 | 0.245 | 0.033 | hayır | – |
| 57645 | 1565.99 | 582.9 | 19.7 | 9.7 | 0.245 | 0.033 | evet | gerçek |
| 57645 | 2553.43 | 578.5 | 2.6 | 6.7 | 0.286 | 0.037 | evet | bilinmiyor |
| 57644 | 5860.75 | 568.0 | 9.2 | 9.3 | 0.303 | 0.037 | evet | bilinmiyor |
| 57644 | 1436.70 | 560.2 | 3.9 | 7.2 | 0.341 | 0.038 | hayır | – |
| 57645 | 263.22 | 568.2 | 2.0 | 6.5 | 0.368 | 0.038 | evet | bilinmiyor |
| 57645 | 1278.10 | 560.5 | 9.2 | 8.2 | 0.368 | 0.038 | hayır | – |
| 57645 | 1966.40 | 572.2 | 5.9 | 6.1 | 0.368 | 0.038 | hayır | – |
| 57645 | 2452.21 | 565.5 | 5.9 | 6.6 | 0.368 | 0.038 | evet | yanlış |
| 57645 | 4558.05 | 561.8 | 5.9 | 6.4 | 0.531 | 0.053 | evet | bilinmiyor |
| 57645 | 4947.29 | 606.9 | 9.2 | 6.1 | 0.572 | 0.054 | evet | bilinmiyor |
| 57645 | 4958.89 | 458.0 | 13.1 | 6.0 | 0.572 | 0.054 | evet | bilinmiyor |
| 57644 | 984.76 | 565.6 | 9.2 | 6.2 | 0.606 | 0.055 | hayır | – |
| 57644 | 3735.60 | 564.9 | 3.9 | 6.4 | 0.644 | 0.056 | hayır | – |
| 57644 | 3948.77 | 562.2 | 2.6 | 6.7 | 0.644 | 0.056 | hayır | – |
| 57645 | 3895.32 | 569.2 | 2.6 | 6.7 | 0.694 | 0.058 | hayır | – |
| 57645 | 3552.41 | 474.0 | 1.3 | 6.1 | 0.735 | 0.060 | evet | yanlış |
| 57645 | 5455.94 | 564.2 | 5.9 | 7.3 | 0.858 | 0.069 | hayır | – |
| 57644 | 1719.37 | 570.7 | 5.9 | 6.2 | 0.909 | 0.070 | hayır | – |
| 57645 | 4557.93 | 564.5 | 2.6 | 6.3 | 0.980 | 0.070 | hayır | – |
| 57644 | 393.67 | 565.3 | 2.6 | 6.8 | 0.984 | 0.070 | hayır | – |
| 57644 | 1280.11 | 566.6 | 2.6 | 6.6 | 0.984 | 0.070 | hayır | – |
| 57644 | 4125.61 | 570.3 | 5.9 | 7.6 | 0.984 | 0.070 | hayır | – |

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/sifir_dunyalar_yorum.md`.

---

# 66. dal (C3) — Sıfır dünyaların bağımlılığı: blok ve dosya düzeyinde yeniden örnekleme (sonuç, 26 Kasım 2026)

Ön kayıt: `docs/superpowers/specs/2026-11-26-blok-yeniden-ornekleme-c3-onkayit.md` (8f34989; koşulmadan). Kod:
`gercek/blok_yeniden.py`, test `testler/test_blok_yeniden.py` (4; Arecibo S5 37/17 ve Lovell S2 c_p birebir). Çıktı:
`data/blok_yeniden/sonuc.json`.

| | k_B / k_C | π (π₀) | π, bağımsız (Clopper–Pearson) | π, blok | hız /sa, bağımsız (Garwood) | hız /sa, blok |
|---|---|---|---|---|---|---|
| Arecibo CNN (60 s blok, 193) | 37 / 17 | 0.31 (0.25) | 0.20–0.46 | 0.19–0.45 | 0.80–1.38 | 0.74–1.45 |
| Lovell donmuş ağ (31 dosya) | 3 / 8 | 0.73 (0.33) | 0.39–0.94 | 0.67–1.00 | 0.92–3.30 | 0.17–3.85 |

- **C3a** (Arecibo blok aralığı π₀'ı içerir): **TUTTU**. Bağımlılık hesaba katılınca aralıklar yalnız biraz genişliyor
  (π ×1.01, hız ×1.19); 8 s ve 300 s blokta da aynı (hız ×1.18 ve ×1.09).
- **C3b** (Lovell dosya aralığı π₀'ı içermez): **TUTTU**. Uyuşmazlık dosya düzeyinde de sürüyor; hız aralığı 1.5 kat geniş.

**Yorum ve sınırlar.**
- Arecibo'da dünyalar arası bağımlılık kalibrasyon kararlarını değiştirmiyor; manşet hızı için blok aralığı 0.74–1.45 /sa.
- Lovell'de yalnız 11 aday var ve çoğu birkaç dosyada; 9 999 tekrarın 128'inde hiç aday yok (atlandı). Bu kadar az sayımda
  yüzdelik önyükleme aralığı belirsizliği küçük gösterir (π aralığı Clopper–Pearson'dan dar çıktı). C3b'nin "tuttu" kararı
  bu yüzden zayıf bir kanıttır; Lovell hızının 0.75–4 /sa aralık olarak verilmesi (41. dal) değişmez.
- MATLAB: `matlab/blok_capraz.m` (girdi `py -I gercek/blok_yeniden.py matlab`; 26 Kasım, kullanıcı): **GEÇTİ** — blok
  tabloları adaylardan yeniden kuruldu; sayımlar, π ve hız yüzdelikleri, Clopper–Pearson aynı (en büyük fark 1.6e-15).
