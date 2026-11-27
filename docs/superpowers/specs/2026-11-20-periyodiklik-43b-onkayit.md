# 43b. Dal — Periyodiklik düzeltmesi: tasarım ve ön kayıt

Tarih: 20 Kasım 2026. **43. dalın sonuçları görüldükten sonra, 43b'nin hiçbir sonucu görülmeden yazıldı.** Düzeltmeler
43'te görülen başarısızlıklara göre tasarlandı. Bu yüzden 43b'nin sınamaları **yeni tohumlar ve daha önce hiç kullanılmamış
Lovell dosyaları** üzerinde yapılır. Önceki ön kayıt: `2026-11-20-periyodiklik-onkayit.md`; sonuçlar:
`docs/sonuclar/periyodiklik.md`.

## Değişiklikler (yalnız bunlar)

1. **Z, oktav hazırlığından sonra.** Her oktavda seri önce seyreltilir, yerel tabanı (P_asgari/2 kayan medyan) çıkarılır ve
   normallenir (`oktav_hazirla`). Z blok karıştırması bu hazırlanmış seriye uygulanır: bloklar [0.5·p0, p0] seyreltilmiş
   örnektir (p0 oktavın en küçük taban periyodu). Hazırlanmış seride yavaş bileşen kalmadığı için blok sınırında sıçrama
   olmaz. 2B veride (DM × zaman) aynı permütasyon tüm satırlara uygulanır.
2. **Periyodik parazit adayı (yalnız 2B).** Her oktavda en yüksek S/N'li 10 aday (ayrık periyotlar) tutulur. Her aday için
   hazırlanmış DM satırlarında doğrudan katlama S/N'si ölçülür. En büyük S/N DM = 0 satırındaysa aday "periyodik parazit"
   (dağılmamış) olarak etiketlenir ve gökyüzü adayları arasından çıkarılır, ama silinmez: kartta listelenir. Oktav
   istatistiği, parazit olmayan en iyi adayın S/N'sidir. Veri ve Z dünyalarına aynı kural uygulanır.
3. P5 ölçümleri, oktav hazırlığı yapılmış seride yapılır. (a) Doğrudan katlama, hazırlanmış oktav serisinde gerçek periyotta
   yapılır. (b) Tek darbe dağılımı, 0. oktavın hazırlanmış serisinde veri ile Z arasında karşılaştırılır.

Başka hiçbir sabit değişmedi: seri, gürültü yatağı, oktavlar, genişlikler, Z dünyası sayıları (sentetikte 40, P6'da 20), genel
p kuruluşu, karar kuralı, eşikler.

## Kapılar (43'le aynı eşikler, yeni veri)

- Tohumlar: P1 13000–13199, P2 15000–15099, P3 17000–17049, P6 Z tohumu 19000+i.
- **P1:** genel p < 0.05 oranı ≤ 0.08 **ve** KS p ≥ 0.01.
- **P2:** "periyodik bulundu" oranı ≥ 0.8.
- **P3:** tek darbede "periyodik" ≤ 0.1 **ve** bulunan dizilerde "tek parlak darbe" ≤ 0.1.
- **P4:** korunum ≤ 1e-9.
- **P5:** (a) Z/veri katlanmış S/N medyan oranı ≤ 0.5 olan ekleme oranı ≥ 0.9; (b) tek darbe KS p ≥ 0.01.
- **P6b (kör):** Lovell sınama grubunun **5.–12. dosyaları** (`sin[4:12]`; hiçbir dalda periyodiklik için kullanılmadı). En
  iyi gökyüzü adayı 33.74 ms'nin ya da harmoniklerinin %0.5 yakınında **ve** genel p < 0.05 olan dosya sayısı ≥ 6/8.
- **Betimleyici:** 43'ün 4 dosyası yeniden muayene edilir (kör değil; düzeltme onların sonucuna göre tasarlandı).

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. 43 ve 43b sonuçları ayrı satırlar olarak kayda girer; 43'ün satırları silinmez.
