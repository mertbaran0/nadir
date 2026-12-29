# Ön kayıt — H5: bilinmeyen gecikme biçimlerinin işaretlenmesi (onay deneyi)

Tarih: 29 Aralık 2026. Kod: `gercek/bilinmeyen_onay.py`. Tohum 2912. P4'teki olumsuz open-set sonucu (28 Aralık) geçerliliğini korur; bu, ondan
sonra geliştirilen yöntemin ayrı sınamasıdır. H1-H4 ailesinin ve Holm düzeltmesinin dışındadır.

## Soru ve iddianın sınırı
Eğri araması, dağılım yasasına (f^-2, DM 0-700) uymayan geniş bantlı bir süpürmeyi bulup "bilinmiyor" diye işaretler mi, bunu yaparken bilinen
sinyallere "bilinmiyor" demekten kaçınır mı? İddia yalnız ±0,4 s içindeki tek parça gecikme eğrileri içindir. Kayan dar ton ve darbe dizisi P4
verisinde "bilinen" sayıldı; bu kör nokta sonuç ne olursa olsun yazılır. Sinyaller yapaydır; yeni bir fiziksel sinyal iddiası kurulmaz.

## Ne görüldü, ne görülmedi
- Yöntem ve kural P4'ün 1120 Lovell penceresinde ve P4'ün beş ailesinde geliştirildi.
- Beş yeni aile (`gercek/yeni_aileler.py`: kübik, kırık, dalgalı, ters eğri, yay) hiçbir aramadan geçirilmedi; yalnız enerji, yer ve biçim testleri
  yapıldı. Aileleri yöntemi yazan taraf seçti; bu bir sınırlılıktır.
- GREENBURST verisi daha önce olağan arama ve yanlış alarm için kullanıldı; eğri araması bu veriye uygulanmadı. Tek istisna süre provasıdır: bir boş
  pencere ve bir bilinen darbe (S/N 40). Provada yeni aile yoktu; iki satır yeniden üretilecek listede de yer alır.

## Yöntem (donmuş)
8 s'lik pencere, low-rank temizleme, olayın ±1,5 s'inde `moduller/rf/egri.py`. Uyarı: en iyi eğrinin S/N'si boş dünyaların (C16) %95'liğini geçer.
Uyarı veren pencerede puan = fark / sqrt(1 + (0,05 S/N)^2); fark, en iyi eğri ile en iyi dağılım eğrisinin S/N farkıdır. Puan, uyarı veren bilinen
sinyallerin (S/N >= 12) %95'liğini geçerse etiket "bilinmiyor", geçmezse "bilinen" olur. Yeni aileler hiçbir eşiğe girmez.

Puanın biçimi geliştirme verisinde altı seçenek arasından seçildi (mutlak fark, fark/S/N, beta = 0,05, 0,08, 0,10, 0,15). Ölçü, yanlış "bilinmiyor"
payının S/N 12, 20 ve 40'ta düz olmasıydı: beta 0,05 ile 3/25, 4/65, 3/71; mutlak farkta 2/25, 2/65, 7/71.

## İki kol
| | A: GREENBURST (ikinci teleskop) | B: Lovell |
|---|---|---|
| Bant | 960-1920 MHz'den kesilen 1332,5-1732 MHz | 1332,5-1732 MHz |
| Pencere | 809 | 802 |
| Yeni aile başına S/N 20 | 24 | 24 |
| Yeni aile, öbür S/N | 12 ve 40: 8'er | 8, 12 ve 40: 16'şar |
| Bilinen sinyal | 192 (S/N 12, 20, 40) | 192 |
| Boş | kalan bölgelerin her biri: 1 ileri, 2 dünya | 100 ileri, 150 dünya |
| Eşikler | her dosya için öteki iki dosyadan | P4 pencerelerinden donmuş (`h5_donmus.json`) |
| Arka plan | her ekleme ayrı, örtüşmeyen 3 s | P4 ile aynı 31 dakika; pencereler örtüşür |

B kolunun arka planı görülmüştür; yeni olan sinyaller ve tohumdur. A kolu yalnız üç dosyadır. İkisi de "kör dış test" diye yazılmaz.

## Ölçütler
Her kolda dördü birden:
- **K1:** S/N 20'de beş ailenin en az dördünde uyarı >= %80.
- **K2:** S/N 20'de "bilinmiyor" payı en az dört ailede >= %50 ve beş aile birlikte Wilson %95 alt sınırı > %50.
- **K3:** boş ileri veride uyarı oranının Wilson alt sınırı <= %5.
- **K4:** uyarı veren bilinen sinyallerde (S/N >= 12) yanlış "bilinmiyor" oranının Wilson üst sınırı <= %15.

**H5 desteklendi:** A ve B'de dört ölçütün hepsi geçer. Biri kalırsa H5 desteklenmedi; hangi ölçütün hangi kolda kaldığı yazılır, ölçüt gevşetilmez.

## P4 ölçütünden fark (açıkça)
P4, bütün S/N'lerde görülmemişlerin yarısının "bilinmiyor" olmasını istiyordu. Geliştirmede S/N 8-12'de sinyalin çoğu hiç uyarı vermedi; o ölçüt
etiketlemeyi değil duyarlığı ölçer. Burada birincil ölçüt S/N 20'dedir. Eski ölçüt (B kolunda S/N 8, 12, 20, 40 birlikte) hesaplanır ve sonucu, kalsa da,
aynı tabloda verilir.

## İkincil, betimleyici
S/N 8, 12, 40 satırları; A kolunun Lovell eşikleriyle sonucu; aile ve tür dökümü.

## Koşu kuralı
MATLAB çapraz kontrolü (`matlab/egri_ayna_capraz.m`) geçtikten sonra kod dondurulur (SHA-256), bu belge yüklenir, sonra iki kol birer kez koşar. İki kol
da bitmeden özet alınmaz. Hata veren pencere sessizce atılmaz: koşu durur, nedeni eke yazılır.
