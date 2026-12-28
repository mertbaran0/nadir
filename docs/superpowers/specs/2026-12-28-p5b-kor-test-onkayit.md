# Ön kayıt — P5b: kısa kesitlerle dış kör test (H4b) ve J1819-1458

Tarih: 28 Aralık 2026. P5'in yerine geçmez: H4 "sınanamadı" olarak kalır (2026-12-28-p5-ek-1-kisa-kesitler.md). Hiçbir dış örnek işlenmedi,
hiçbir etikete bakılmadı. Görülenler: MeerTRAP arşivinin dosya sayısı, boyutları ve başlık sayımı (ad, kaynak ve DM yazdırılmadan),
J1819 dosyasının başlığı ve boyutu. Ortak kurallar: 2026-12-19-revizyon-onkayit.md. Kod: gercek/p5b_kor.py.

## P5'ten sonra ne oldu
J1819 donmuş kodla 28 Aralık 16.10'da koşuldu. Okuyucu dosyayı reddetti: sonda 640 baytlık yarım bir örnek var (672 kanal). Dosya dışlandı,
hiçbir örnek işlenmedi. İkincil sınama da bu yüzden P5'te yapılamadı.

## Değişen (yalnız dosya hazırlama)
1. En kısa süre 10 s yerine 0,5 s. 1982 kesitin süreleri 0,83-5,21 s'dir.
2. Dosyalar arşiv sırasıyla numaralanır; içeriği birebir aynı (SHA-256) olanların ilki işlenir, ötekiler listelenir. Arşivin .fil olmayan
   dosyaları açılmaz.
3. J1819'un sonundaki yarım örnek bir KOPYADAN atılır; asıl dosya değişmez.
4. MeerTRAP'in iki bandı (1712 ve 1088 MHz) ayrı kümedir: her birinin eşiği kendi dünyalarından, her birinde nominal 10/saat.
Aynı kalan: low-rank, C16, 12 dünya, DM 20-2000, S/N tabanı 6, eşik ve eşleştirme. P5'in sekiz dosyası bayt bayt aynıdır.

## Geliştirme ölçümü (görülmüş Lovell verisi, karar değil)
160 kesit x 1,3 s, DM 30-300, tam banda yakın darbeler: eklenen S/N 8 / 12 / 20 / 40'ta bulma 0,23 / 0,93 / 1,00 / 1,00 (eşik 7,6); kalan
akı ortancası 0,82. 60 kesit x 8 s: kalan akı 0,80. Kısa kesit low-rank'i belirgin bozmuyor. MeerKAT bandında ölçülmedi.

## Sıra
0. Bu belge ve dondurma kaydı herkese açık yüklenir.
1. hazirla: dosyalar çıkarılır, yalnız sayılar yazılır. J1819'da kanal düzeni denetlenir: kanal ortalamalarının 16 s'lik bloklar boyunca ilk
   blokla ilişkisi sıfır kaymada en büyük olmalıdır. Değilse dosyanın ortasında bayt kaybı vardır ve J1819 "sınanamadı" yazılır.
2. kos: üç küme. Kesilen koşu kaldığı yerden sürer; bitmeyen küme kilitlenemez.
3. kilitle: üç aday listesi SHA-256'larıyla commit edilir.
4. Etiket tablosu ancak bundan sonra, veri sahiplerinin kaydı ve yayınından derlenir ve değerlendirmeden önce commit edilir.
5. ac_meertrap ve ac_j1819: karar bir kez hesaplanır.

## H4b kararı
- En az bir kesitinde bulunan kaynak oranının Wilson %95 alt sınırı > 0,5 ise desteklenir (26 kaynakta en az 18). Güç: gerçek oran 0,6 /
  0,7 / 0,8 / 0,9 iken 0,23 / 0,63 / 0,94 / 1,00.
- Eşleştirme, payda, dışlama ve rastlantı oranı (0,10 üstü "rastlantıdan ayrılamaz") kuralları P5'teki gibidir. Kesitin kendisinden uzun
  süpürmeli DM'ler aranamaz; böyle bir kaynak paydada kalır ve bulunamadı sayılır.
- Kesitler tetikle seçilmiştir: sonuç kesit içi bulma oranıdır; gök taraması başarısı ya da FRB iddiası değildir.
- H4b, H1-H4 ailesinin dışında, ikinci bir dondurmanın sonucudur; makalede H4'ün sınanamadığı yanında yazılır.
- J1819 ikincildir: eşik üstü adayların dönme evresinde toplanması (Rayleigh, P = 4,2633 s) ve 12 dünyanın aynı değeri. Katalog farkı kuralı
  P5'teki gibidir.

## Sınırlar
C16'nın geçerliliği MeerKAT'ta ve 1,3 s'lik kesitte sınanmadı; FAR "nominal dünya FAR'ı" diye yazılır. Yeni geliştirilen ayna eşiği ve eğri
araması bu testte kullanılmaz. Desteklenmeyen ya da sınanamayan sonuç aynen yayımlanır; kod hatası bulunursa asıl karar değişmez.
