# 42. Dal — Kalıntı muayenesi: sonuçlar

Tarih: 20 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-19-kalinti-muayenesi-onkayit.md` (kimlik 5–44 düzeltmesi,
sonuç görülmeden). Kod: `cekirdek/kalinti_muayene.py`, `moduller/rf/kalinti_karo.py`, `gercek/kalinti_muayene.py`.
Çıktılar: `data/kalinti/M1.json`, `M234.json`, `M5.json`. MATLAB çapraz doğrulaması (karo istatistikleri, Fisher, BH):
GEÇTİ.

## Özet

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| M1 kalibrasyon | KS p = 0.078; hasta karo çıkan tekrar 0/20 | KS p ≥ 0.01; ≤ 3/20 | **TUTTU** (biraz tutucu) |
| M2 güç | gökyüzü havuzu genel p < 0.05: 0.72; dar_ton bölge bulma 0.70; anlik_genis 1.00 | ≥ 0.5; her biri ≥ 0.8 | **TUTMADI** (dar_ton) |
| M3 teşhis doğruluğu | 19/94 = 0.20 | ≥ 0.6 | **TUTMADI** |
| M4 körleştirilmiş tür | yanlış-emin 0/14 = 0.00; BİLİNMİYOR ort. ters 0.024 > kitaplık 0.021 | ≤ 0.2; büyük | **TUTTU** (zayıf; aşağıya bakın) |
| M5 Lovell | betimleyici | — | — |

## Ayrıntı

**M1.** 20 sıfıra-karşı-sıfır tekrarında genel p'ler ayrık düzgün dağılıma uyuyor. Hiçbir tekrarda BH sonrası hasta karo
çıkmadı (beklenen yaklaşık 1/20). Harita yanlış alarm üretmiyor, biraz tutucu.

**M2 (güç).** Gökyüzü benzeri türlerde genel p < 0.05 oranı: bilinen 0.80, dizi 0.70, trombon 0.70, ton 0.75, ters 0.65.
Havuz 0.72, yani kapının bu yarısı tutuyor. Parazit türlerinde olay bölgesi bulma oranı: anlik_genis 1.00, dar_ton 0.70.
dar_ton 0.8 eşiğinin altında kaldığı için kapı tutmadı. Muhtemel neden: dar bant parazit sürekli olduğundan alt bant içi
sağlam z tabanını da yükseltiyor, bu yüzden karo kendi tabanına göre öne çıkmıyor (hipotez, test edilmedi).

**M3 (teşhis).** Bulunan 94 bölgede en olası teşhis 19 kez doğru (0.20). Tür başına doğru/bulunan:

| Tür | Doğru hipotez | Doğru / bulunan | En sık teşhis |
|---|---|---|---|
| bilinen | H-darbe | 3/13 | H-dar-bant (6) |
| dizi | H-periyodik | 4/15 | H-anlik-genis (5) |
| dar_ton | H-dar-bant | 1/14 | H-periyodik (7) |
| anlik_genis | H-anlik-genis | 11/20 | H-anlik-genis (11) |
| trombon | H-civilti | 0/15 | H-anlik-genis (8) |
| ton | H-civilti | 0/17 | H-darbe (8) |

Teşhis katmanı bu hâliyle çalışmıyor. Yalnız anlık geniş bant parazit büyük ölçüde tanınıyor. Muhtemel neden
(hipotez): olabilirlik tabloları eklemenin **tam merkezinde, 1.5 s'lik pencerede** ölçülen bulgulardan sayıldı. Muayenede
ise bulgular, karo haritasının seçtiği **farklı uzunluktaki ve merkezi kaymış bölgelerde** ölçülüyor. Tablolar ile
kullanım arasında dağılım kayması var. Sonraki adım bu hipotezi ayrıca sınamak olmalı; eşik ve tablo kuralı bu kapı
için değiştirilmez.

**M4 (bilinmeyen).** "ters" eklemelerinin hiçbiri ≥ 0.8 güvenle bir kitaplık hipotezine atanmadı, bu yüzden kapı
tutuyor. Ancak bu, sistemin bilinmeyeni tanıdığını göstermez: kitaplık türlerinde de en olası teşhisin sonsalı nadiren
yüksek, ve BİLİNMİYOR sonsalı her yerde çok küçük (ters 0.024, kitaplık 0.021; fark anlamsız düzeyde). Dürüst okuma:
"yanlış emin olmuyor, ama bilinmeyeni de işaretlemiyor".

**M5 (Lovell, betimleyici).** Sınama grubundan 4 Crab dosyası muayene edildi. Dosya başına listede 1 bilinen darbe var.
- Genel test yalnız birinci dosyada "hasta" dedi (p = 0.024). Diğer üç dosyada p = 0.17, 0.20, 0.68.
- Liste darbesi 2 dosyada en olağan dışı 10 bölge arasında; 4. dosyada olay haritasında 1. sırada. Teşhisleri
  H-dar-bant (0.75) ve H-gurultu (0.57), H-darbe değil. Bu, M3'teki teşhis sorunuyla tutarlı.
- Bölgelerin çoğu "aletle açıklanır" (hasta haritasında BH sonrası anlamlı değil), yani olağan dışılık büyük ölçüde
  aletin kendi değişkenliğiyle açıklanıyor.
- BİLİNMİYOR sonsalı tüm bölgelerde 0.00–0.09.

## Ne çalışıyor, ne çalışmıyor

- **Çalışıyor:** kalıntı haritaları ve genel test. Kalibre (M1) ve gökyüzü türlerine karşı güçlü (0.72). Bilinen darbeyi
  gerçek veride üst sıralara koyuyor.
- **Çalışmıyor:** parmak izine dayalı teşhis (M3 0.20). BİLİNMİYOR seçeneği yarışıyor, ama pratikte hiç kazanmıyor.
- Ön kayıt sabitleri değiştirilmedi. Tahlil hızlandırması (vektörleştirme, e6e5f09) sayısal olarak eşdeğer; eski döngüyle
  karşılaştıran bir test var.

## Sonraki adım (yeni ön kayıt gerekir)

1. Tabloları muayenedeki bölge seçim kuralıyla kurmak (eklemeyi haritaya sokup seçilen bölgede ölçmek) ve M3'ü yeni
   tohumlarla yeniden sınamak.
2. BİLİNMİYOR'un sabit küçük önselini, sıfır dünya ve dışarıda bırakılmış tür sınamasıyla kalibre etmek.

## Ek (25 Kasım 2026): "dağılım kayması" hipotezinin geliştirme sınaması — desteklenmedi

Ön kayıt değil; kapı yok. Geliştirme tohumları: tablo 77000+, değerlendirme 78000+ (M3 tohumlarından ayrı).

- **Soru:** M3'ün düşük çıkmasının nedeni, tablolar (merkezde 1.5 s) ile muayene bölgeleri (olay haritasının seçtiği)
  arasındaki dağılım kayması mı?
- **Sınama:** Tablolar, muayeneyle **aynı bölge seçim kuralıyla** yeniden kuruldu:
  1. Ekleme 16 s'lik bir arka plana kondu.
  2. Olay haritası çıkarıldı, BH uygulandı.
  3. Eklemeye en yakın bölge seçildi ve bulgular orada ölçüldü.
  Tür başına 30 örnek kullanıldı.
- **Değerlendirme:** 15 ekleme × 6 tür (S/N 30), bulunan 85 bölge.

| Tablo | Doğru teşhis | bilinen | dizi | dar_ton | anlik_genis | trombon | ton |
|---|---|---|---|---|---|---|---|
| Eski (merkez 1.5 s) | 29/85 = 0.34 | 2/12 | 2/14 | 3/15 | 8/15 | 6/14 | 8/15 |
| Yeni (aynı seçim) | 28/85 = 0.33 | 7/12 | 1/14 | 7/15 | 9/15 | 1/14 | 3/15 |

**Sonuç.**
- Hipotez desteklenmedi: toplam doğruluk değişmedi. Türler arasında yer değiştirdi; "bilinen" ve "dar_ton" iyileşti,
  "trombon" ve "ton" kötüleşti.
- Teşhisin zayıflığı tablo kurma biçiminden değil, **bulguların ayırt etme gücünden** geliyor: dört dönüşüm oranının deseni,
  DM işareti, yayılım, süre ve periyodiklik.
- Not: bu geliştirme koşusunda eski tablolar 0.34 verdi; M3'teki ön kayıtlı değer 0.20'ydi. Farklı tohumlar ve farklı bir
  bölge eşleştirme ayrıntısı (yalnız eklemeyi içeren bölgeler) bu farkı açıklayabilir. Ön kayıtlı M3 sonucu değişmez.
- **Sonraki adım (yeni ön kayıt gerekir):** bulgu kümesinin yeniden tasarımı. Türleri ayıran ölçümler gerekiyor:
  - frekans–zaman eğimi (cıvıltı ve trombon için),
  - darbe genişliğinin frekansla değişimi,
  - bant içi süreklilik (dar ton için).
  Bu bir mühendislik işidir; motor makalesinde kalıntı teşhisi "kalibre değil, iddia desteklemez" olarak kalır.

## Ek (25 Kasım 2026): genel testin birleştirmesi — asimetri etkisiz, test tutucu

Ön kayıt değil; kapı yok. Geliştirme tohumları 5000 + r (M1'in 1000 + r'sinden ayrı).

- **Neden bakıldı:** 43c'de bulunan birleştirme asimetrisi burada da var: veri 40 dünyanın havuzuna, her dünya diğer 39
  dünyanın havuzuna karşı sıralanıyor.
- **Sınama:** 300 sıfıra karşı sıfır tekrarı, iki yöntemle:
  - Eski (`haritalar`).
  - Simetrik: veri ve 40 dünya tek küme olarak ele alınıyor. Her üyenin karo p'leri diğer 40 üyenin havuzuna karşı
    hesaplanıyor; T = en küçük karo p'si; genel p = #{T_s ≤ T_veri}/41.

| Yöntem | p ≤ 0.05 | Ortalama p |
|---|---|---|
| Eski | 0/300 | 0.561 |
| Simetrik | 0/300 | 0.563 |

**Sonuç.**
- İki yöntem tekrarların %79'unda aynı p'yi verdi. Asimetri burada etkisiz, çünkü karo p'leri yaklaşık 5 000 değerlik bir
  havuza karşı hesaplanıyor.
- Test **tutucu**: düzgün dağılımda p ≤ 0.05 oranı 2/41 ≈ 0.049 olmalıydı, 0 çıktı. Nedeni eşitlikler: birçok üyenin en
  küçük karo p'si havuzun taban değerine dayanıyor ve genel p yukarı itiliyor (43c'deki ayrık sürümle aynı olgu).
- M1'in "biraz tutucu" bulgusuyla tutarlı. Geçerlilik bozulmuyor, güç kaybediliyor.
- Düzeltme (karo düzeyinde sürekli puan, 43c'deki gibi), M3 bulgu kümesinin yeniden tasarımıyla birlikte yeni bir ön
  kayıtla yapılmalı. Şimdilik değişiklik yok.
