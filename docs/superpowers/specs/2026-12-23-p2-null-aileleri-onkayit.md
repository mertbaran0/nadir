# Ön kayıt — P2: sıfır dünya aileleri (Lovell, geliştirme verisi)

Tarih: 23 Aralık 2026. Hiçbir P2 sonucu üretilmeden yazıldı; yalnız süre ölçmek için birkaç iş koşulur, sonucu okunmaz.
Ortak kurallar: 2026-12-19-revizyon-onkayit.md. Lovell daha önce görüldü: bu sınama kör değildir.

## Tanım
Gözlem X(t,f), dönüşüm T_b, dünya X^(b) = T_b[X]. Hedef imza S(X): 20-650 pc cm^-3 aralığında en yüksek dedisperse kutu S/N'si.
İmza bozma: eklenen darbenin dünyada aday üretme oranı (sızıntı L). Arka plan vektörü Z: kanal ortalaması, varyansı ve basıklığı;
komşu kanal korelasyonu; kanal korelasyon matrisinin özdeğerleri; sıfır-DM serisinin özilintisi (1-1024 örnek) ve güç spektrumu.

## Aileler
C4, C5 (referans), C8, C16: kanal bloklarını bozucu sırayla dizme + blok içi ters. C5N: blok içi ters yok. K: bütün kanallar
rastgele. F: bandın tersi. T: blok başına farklı döngüsel zaman kayması (1-4 s). Z: 1 s'lik zaman bloklarını karıştırma.
T ve Z yardımcı karşılaştırmadır: T'nin geniş bantlı paraziti, Z'nin ise sinyali bozmamasını bekliyoruz (ikisi de geçersiz).

## Ölçümler
1. Sızıntı: 480 darbe, her aileye aynı liste. S/N {8, 15, 30, 60} x DM {25-100, 100-400, 455-645} x biçim {Gauss, saçılmalı, iki
   bileşenli, aşağı kayan}, hücre başına 10. Genişlik 0.5-30 ms, FWHM 60-1000 MHz log-düzgün. Tohum 1902. Sızdı: ±2 s içinde S/N >= 6
   ve eklemesiz pencerenin en az 0.5 üstünde.
2. Parazit korunumu: 60 geniş bantlı (DM 0, 2-50 ms) ve 60 dar bantlı (2 kanal, 0.1-2 s) parazit eklenir. Geniş bantlıda sıfır-DM
   serisinin, dar bantlıda kanal serisinin en yüksek S/N'sinin dünya/ileri oranı.
3. Arka plan Z: dosya başına bir pencere; ileri ile dünya arasındaki bağıl fark.
4. FAR: her aileden dosya başına 4 dünya, DM 450-650. Fiziksel null: negatif DM (R). Nominal 60/saat; ±2 s parlak maske (ileri S/N >= 15);
   0.5 s içindeki adaylar tek olay. Eşik dosyaların bir yarısının dünyalarından, R sayımı öteki yarıdan; roller değişip toplanır.
   Karar gercek/guc_far.py; kümelenme katsayısı 60 s'lik dosya sayımlarının varyans/ortalamasıdır (en az 1). Birincil aralık koşullu binom aralığıdır; bootstrap duyarlılık denetimidir.
   Ayrıca dosya bootstrap'i (2000 çekim; yarı ataması sabit) ile oran aralığı.

## Sertifika
- (a) Sızıntı: S/N 8 ve 15'te DM 455-645 için oran <= 0.05 ve Wilson üst sınırı <= 0.12.
- (b) Parazit: iki türün medyan oranı 0.9-1.1.
- (c) Zaman özilintisi ve özdeğer farkı <= 0.10. Komşu kanal korelasyonu raporlanır, karara girmez (karıştırma onu bilerek bozar).
- (d) FAR kararı uyumlu.
- geçerli: a, b, c, d tutar. aralık: a, b, c tutar, d belirsiz ya da uyumsuz. geçersiz: a, b ya da c tutmaz.
- Düşük DM (25-100, 100-400) için (a) ayrı değerlendirilir; tutmazsa o DM aralığında aile geçersizdir.
Blok sayısı duyarlılığı: C4, C5, C8, C16 eşiklerinin en büyük/en küçük oranı ve R sayımları betimleyici verilir.
