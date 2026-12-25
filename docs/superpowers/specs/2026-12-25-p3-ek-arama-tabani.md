# Ön kayıt eki — P3: dünya aramasının S/N tabanı

Tarih: 25 Aralık 2026. Ek olduğu belge: 2026-12-23-p3-temizleme-triage-onkayit.md (o belge değiştirilmedi).

## Bu ek yazılırken bilinenler
- P2 (Lovell) bitti ve sonucu görüldü. P2b (GREENBURST) koşuyor; ara sonucu okunmadı. P3 başlamadı, GREENBURST adayları görülmedi.
- Gerekçe P2'den: S/N >= 6 aramasında kanal ailelerinin dünyaları saatte 18-38 olay verdi, nominal 60/saat bütçesi dolmadı ve bütün eşikler
  tabanda (6.0) kaldı. Yalnız beyaz gürültüyle, GREENBURST geometrisinde (2 x 16 s): S/N 6 üstünde 0, S/N 5.5 üstünde 16 olay.
  İyi temizleyen bir yöntemin 60/saat eşiği 6.0 dolayına düşebilir; taban 6.0 kalırsa yöntemler eşit FAR'da yarışmaz.

## Değişiklik (yalnız P3 temizleme kıyası, H2)
1. İleri veri ve C5 dünyalarının araması S/N >= 5.5 ile yapılır (önce 6.0). Darbe çevresindeki yerel arama 5.0'dı, aynı kalır.
2. Eşik, taban ve üstündeki en küçük değerdir; o değerde ve daha yüksek her eşikte dünya olay sayısı bütçeyi aşmaz. Olaylar (0.5 s) yalnız
   eşiği aşan adaylardan kurulur; önce bütün adaylardan kuruluyordu.
3. Her yöntem için gerçekleşen FAR raporlanır: bir yarının eşiği, öteki yarının dünyalarında. Eşik yine tabanda kalırsa belirtilir.
4. Low-rank ile bir rakibin gerçekleşen FAR oranı 0.67-1.5 dışındaysa o kıyas "eşit FAR'da" diye yazılmaz.

H2'nin karar kuralı, darbeler, tohum, yöntemler ve nominal FAR değerleri değişmez.

## Değişmeyenler ve okunuşları
- P2b ve triage (H3) dünya adayları S/N >= 6 ile üretiliyor; kod değiştirilmedi. Orada bir eşik 6.0'da kalırsa sonuç "60/saat" yerine
  "S/N 6'da, gerçekleşen oranla" diye yazılır. Triage ile küresel eşik aynı tabanı paylaşır; düşük eşik gerektiren kazanç eksik ölçülebilir.
