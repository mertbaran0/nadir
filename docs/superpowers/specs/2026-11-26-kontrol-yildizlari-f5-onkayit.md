# 65. Dal (F5) — Olay istatistiği olaysız kontrol yıldızlarında (ön kayıt)

Tarih: 26 Kasım 2026. **Hiçbir kontrol yıldızının verisi indirilmeden ve görülmeden yazıldı.**

## Neden

Hakem raporu (B4, F5): olay istatistiği (49b, yeniden kalibre sürüm) kör yıldız KIC 3542116'da bilinen beş çeyreği buldu,
ama gerçek ışık eğrilerinde yanlış alarm oranı ölçülmedi. Sentetik seriler kalibre (sıfırda P ≤ 0.05 oranı 0.033); gerçek
yıldızların sistematikleri ve değişkenliği bu kalibrasyonu bozabilir.

## Kontrol yıldızları (`araclar/f5_kontrol_sec.py`, `data/f5/kontrol_listesi.json`)

NASA Exoplanet Archive KEPLERSTELLAR (q1_q17_dr25_stellar): Teff 6400–7000 K, log g ≥ 3.9, Kp 9.5–10.5 (kör yıldız 6681 K,
4.27, 9.98), KOI yok, TCE yok, Q1–Q17'nin hepsi gözlenmiş. KIC 3542116, 11084727 (Rappaport ve ark. 2018) ve 8462852
dışlandı → 69 aday; tohum 6503 ile 20 yıldız:

2021060, 3448365, 5185349, 6468146, 6666031, 6859669, 7266484, 7418476, 7548978, 7777516, 8241071, 8241074, 8840075,
9425193, 9760531, 10119517, 10464997, 10711607, 11766713, 11826272.

Liste yalnız katalog sütunlarından (kepid, Teff, log g, Kp) çıkarıldı; ışık eğrisi, değişkenlik ya da CDPP bakılmadı.
Dumond ve ark. 2025'in yeni ekzokuyruklu yıldızları listede ayrıca dışlanmadı (liste elimizde değil); işaretlenen bir
yıldız o listedeyse sonradan not edilir, kapı değişmez.

## Yöntem (değişmeden 49b)

`py -I araclar/indir_47bc.py f5` her yıldızın MAST'taki tüm uzun kadans dosyalarını indirir (kullanıcı çalıştırır;
≈ 150 MB). `gercek/olay_49.py --49b yildiz <klasör> <tohum>` ile aynı çağrı: PDCSAP, kalite 0, çeyrek başına 5 sağlam
sapma altındaki kadans sayısı, `sina_olay(..., ref_esik=1e-6)`, 999 önyükleme. Tohum: liste sırasıyla 76000 + i. Hiçbir
eşik ya da parametre değişmez.

## Kapı

- **Y1:** genel P ≤ 0.05 olan kontrol yıldızı sayısı ≤ 3 / 20. (Kalibre ise beklenen 1; Bin(20, 0.05)'te P(X ≥ 4) = 0.016.)

## Betimleyici

Yıldız başına işaretli çeyrek sayısı (BH, q = 0.10; yalnız genel P ≤ 0.05 ise), ortalaması ve sentetik değerle (0.43
yanlış işaret / seri, üç olaylı) karşılaştırma; genel P'lerin dağılımı (düzgünlükten sapma, KS).

## Makaleye yazma kuralı

- **Y1 tutarsa:** "On 20 event-free control stars chosen from the catalogue before download, k gave P ≤ 0.05" (k ve
  işaretli çeyrek ortalaması) Results'ta KIC 3542116 cümlesinin yanına; Discussion'daki "event-free control stars have not
  been tested" kaldırılır.
- **Y1 tutmazsa:** Results'ta k/20 yazılır ve olay istatistiğinin P değerlerinin gerçek ışık eğrilerinde kalibre olmadığı
  söylenir; KIC 3542116 sonucunun anlamlılık iddiası bu oranla birlikte verilir.

## Çapraz doğrulama

Yıldız başına (k_e, n_e) dizileri ve Python sonuçları CSV'ye yazılır; `matlab/olay_capraz.m`'nin mantığıyla (49b
kırpma ve kuyruk) genel istatistik O ve işaretli blok MATLAB'da yeniden hesaplanır.

## Sınırlar

- "Olaysız" katalog tanımıdır (KOI/TCE yok); yıldızlarda bilinmeyen gerçek olaylar, yıldız lekeleri ya da titreşim olabilir.
  Bu sınama yanlış alarmı değil, gerçek yıldızlarda "işaret" oranını ölçer; ikisi ayırt edilemez.
- 20 yıldız: kapı geniş bir sapmayı yakalar, küçük bir kalibrasyon hatasını yakalamaz.
