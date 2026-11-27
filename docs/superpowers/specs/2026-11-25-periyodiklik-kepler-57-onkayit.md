# 57. Dal — Periyodiklik gerçek veride: Kepler'de geçiş yapan gezegenler (kör sınama, ön kayıt)

Tarih: 25 Kasım 2026. **Veri indirilmeden ve hiçbir sonuç görülmeden yazıldı.**

## Neden

Periyodiklik modülü 43c'de sentetik kırmızı gürültüde kalibre oldu (P1 0.05). Gerçek veride hiç sınanmadı.

43/43b'nin P6 kapısı (Lovell'de Crab) kurgusundan hatalıydı. Lovell'in 31 dosyasının hepsi FRB 20121102A'ya (J0532+3305)
bakıyor; Crab yaklaşık 11° uzakta, hüzmede değil. Kapı, veride bulunmayan bir sinyali aradı. Ders (43b'de de yazılmıştı):
gerçek veri kapısından önce bilinen cevabın veride bulunduğu doğrulanmalı. Burada bilinen cevap, Kepler'in ölçtüğü geçişlerdir.

## Bilinen cevap (NASA Exoplanet Archive, `cumulative` tablosu, 25 Kasım 2026; veri okunmadan)

| KIC | Gezegen | Periyot (gün) | Derinlik (ppm) | Süre (saat) |
|---|---|---|---|---|
| 11446443 | Kepler-1 b | 2.470613 | 14 231 | 1.74 |
| 10666592 | Kepler-2 b | 2.204735 | 6 675 | 3.89 |
| 6922244 | Kepler-8 b | 3.522498 | 9 146 | 3.20 |
| 9818381 | Kepler-43 b | 3.024093 | 7 765 | 2.80 |
| 8191672 | Kepler-5 b | 3.548465 | 7 252 | 4.57 |
| 10874614 | Kepler-6 b | 3.234699 | 10 559 | 3.59 |
| 11804465 | Kepler-12 b | 4.437963 | 16 388 | 4.70 |
| 9410930 | Kepler-41 b | 1.855558 | 10 570 | 2.36 |
| 10619192 | Kepler-17 b | 1.485711 | 20 824 | 2.29 |
| 11904151 | Kepler-10 b | 0.837491 | 190 | 1.80 |
| 11853905 | Kepler-4 b | 3.213669 | 728 | 3.98 |
| 5780885 | Kepler-7 b | 4.885489 | 7 458 | 5.16 |

Kepler-10 b (190 ppm) ve Kepler-4 b (728 ppm) bilerek zor seçildi.

## Veri

`py -I araclar/indir_47bc.py kepler57` komutu her yıldız için MAST listesinde zaman damgasına göre 3.–6. uzun kadans
dosyasını indirir. Bu dört dosya, kısa ilk çeyreklerden sonraki yaklaşık bir yıllık veridir. İndirmeyi kullanıcı yapar;
dosyalar `py -I` ile yalnız okunur.

## Yöntem (`gercek/periyodiklik_kepler.py`; değiştirilmemiş 43c muayenesi)

1. **Seri.** Kepler modülüyle okunur (PDCSAP, kalite 0). Her çeyrek kendi medyanına bölünür, x = −(f/medyan − 1) (sönüm
   pozitif). Kadans numarasına göre düzgün ızgaraya konur, boşluklar 0'la doldurulur.
2. **Arama.** `gercek.periyodiklik.muayene` (43c, birleştirme = simetrik). ts = 1765.5 s, P aralığı 0.5–8 gün
   (oktavlar 0.5, 1, 2, 4 gün), 40 Z dünyası.
3. **Doğru sayılma.** Karar "periyodik", genel p < 0.05 ve bulunan periyot, bilinen P'nin %1 içinde bir harmoniği olmalı:
   P × {1, 2, 1/2, 3, 1/3}.
4. **Değişmeyenler.** Hiçbir eşik ya da parametre veriye göre değiştirilmez.

## Kapılar

- **K1:** 12 yıldızın en az **10**'unda doğru periyot.
- **K2:** Korunum ≤ 1e-9 (ayrıştırma x = taban + periyodik + kalan).

## Betimleyici

Her yıldız için genel p, bulunan periyot, oktav p'leri ve Z dünyalarına göre veri S/N'si raporlanır. Başarısızlıkların nedeni
(derinlik, süre, oktav sınırı) yorumlanır; hipotez olarak yazılır.

## Sınırlar

- Yanlış alarm oranı burada ölçülmez; o 43c'de sentetik veride ölçüldü. Gezegensiz "sessiz" yıldızlar da gerçek periyotlar
  taşıyabilir (dönme, titreşim). Bu yüzden temiz bir sıfır kümesi olmaz.
- Sıcak Jüpiterler kolay hedeflerdir. Kapı, motorun gerçek ve boşluklu veride hiçbir ayar yapmadan çalıştığını gösterir;
  yeni bir gezegen bulmayı iddia etmez.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. P6'nın kurgu hatası 43 ve 43b sonuçlarının yanına not olarak eklenir; P6 satırları
silinmez.
