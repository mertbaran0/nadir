# P5 ön kaydına ek 1: MeerTRAP kesitleri çok kısa, H4 bu dondurmayla sınanamaz

Tarih: 28 Aralık 2026, 16.06'daki yüklemeden (2873d7e) sonra. Hiçbir dış örnek işlenmedi, hiçbir etikete bakılmadı. Asıl belge ve
dondurma değişmez: 2026-12-28-p5-kor-test-onkayit.md, 2026-12-28-p5-dondurma-kaydi.md.

## Ne bulundu
Adım 0'daki ön denetim durdu: arşivde 1982 .fil dosyası, 1450 ayrı ad var. Bunun üzerine yalnız başlıkların sayımı yapıldı; ad, kaynak,
DM ve örnek değeri yazdırılmadı.
- Süre 0,83-5,21 s, ortanca 1,31 s, toplam 0,78 saat. 1982 dosyanın hepsi 10 s'den kısadır.
- Hepsi 8 bit, 1024 kanal, tek IF: 1327 dosya 1712 MHz'den (306 us), 655 dosya 1088 MHz'den (482 ya da 301 us) başlar.
- Arşivde etiket içerebilecek başka dosyalar da var (png, json, txt, pdf, md, py, bir iç tar). Açılmadılar.

## Karar
- Ortak protokol §6, 10 s'den kısa dosyayı dışlar. Bu kuralla hiçbir kaynağın işlenebilir dosyası yoktur; ön kayıttaki kurala göre
  **H4 "sınanamadı"** yazılır. Bu bir başarısızlık ya da başarı değildir, sınama yapılmamıştır. Donmuş kod MeerTRAP'te koşulmaz.
- Hata bizimdir. Protokol kesitlerin kısa olduğunu söylüyor, ama süre sınırını onlara göre ayarlamıyordu. Asıl ön kayıttaki "SIGPROC
  başlıkları görüldü" cümlesi MeerTRAP için yanlıştır: arşivin içindeki başlıklar dondurmadan önce denetlenmemişti.

## Bundan sonra
- **P5b:** kısa kesitlere uygun yeni bir ön kayıt ve yeni bir dondurma yazılır. Tasarım bu ekteki başlık sayılarını ve geliştirme verisini
  kullanır; MeerTRAP örnekleri ve etiketleri o dondurma herkese açık olana kadar kapalı kalır. Sonuç H4 değil **H4b** diye verilir ve
  H4'ün sınanamadığı yanında yazılır.
- P5b, aynı adlı dosyaları arşivdeki tam yollarına göre ayırır. İçeriği birebir aynı (SHA-256) dosyaların biri işlenir, ötekiler listelenir.
- **J1819-1458:** tek dosya, 29,5 dakika; bu sorundan etkilenmez. İkincil sınama, bu ek herkese açık yüklendikten sonra değişmemiş donmuş
  kodla yapılır.
