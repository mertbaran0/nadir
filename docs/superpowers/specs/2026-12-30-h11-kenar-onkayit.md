# Ön kayıt — H11: low-rank temizlemenin kendini ayarlayan kesmesi

Tarih: 30 Aralık 2026. Kod: `gercek/kenar_onay.py`, `moduller/rf/kenar.py`. H7-H9'un test verisinde, onlarla birlikte koşar. H7-H9'un yöntemleri, ayarları,
ölçütleri ve dondurması değişmez; H11 onların Holm ailesinin dışındadır ve sonuçlarını etkilemez.

## Neden
H7-H9'un ayar koşusu, motorun bugünkü kesmesinin (Marchenko-Pastur kenarının 1,0 katı) sakin Northern Cross verisinde darbeyi sildiğini gösterdi: 190 darbenin 38'i
bulundu, akının ortanca %2'si kaldı. Nedeni ayar verisinde bulundu. Bu alette komşu kanalların gürültüsü 0,40 ilintilidir; kesme kanalları bağımsız saydığı için 1024
kipin yaklaşık 370'ini siler.

## Yöntem
Kanal ilintisi temizlenecek verinin kendisinden, Gram matrisinden okunur. 1-8 komşuluktaki ilintinin kanal ortancası alınır. 24-63 kanal uzakta da görülen ilinti ortak
parazit sayılır ve hem varyanstan hem komşu ilintisinden çıkarılır. Kenar, bu ilintideki gürültünün en büyük tekil değeridir (Silverstein ve Choi 1995). Onu aşan kipler silinir.
Elle ayarlanan bir katsayı yoktur. Gürültünün zamanda bağımsız olduğu varsayılır.

## Ne görüldü, ne görülmedi
- Görülen: H7-H9'un ayar parçaları (25 GREENBURST, 35 Northern Cross). GREENBURST'ün test parçaları da daha önce başka deneylerde işlendi; o kol kör değildir.
- Görülmeyen: Northern Cross'un test kayıtları ve darbe tabloları. İndirilmediler.

## Ayar verisindeki sonuç (iyimser, karar değildir)
Saatte 60 / 120 / 300 olayda bulunan darbe; eşik yalnız ayar parçalarından kurulur.

| Kesme | GREENBURST (150 darbe) | kalan akı | silinen kip | Northern Cross (190 darbe) | kalan akı | silinen kip |
|---|---|---|---|---|---|---|
| Bugünkü, 1,0 kat | 69 / 75 / 82 | 0,625 | - | 38 / 38 / 38 | 0,019 | - |
| **Kendini ayarlayan** | **77 / 80 / 87** | 0,818 | 326-498, ortanca 371 | **190 / 190 / 190** | 0,975 | 1-10, ortanca 3 |
| Kendini ayarlayan, 1,1 çarpanla | 68 / 78 / 83 | 0,870 | 202-313, ortanca 248 | 190 / 190 / 190 | 0,982 | 1-6, ortanca 2 |

GREENBURST'te saatte 60'ta fark +5,3 puan [1,3-9,3], McNemar P = 0,019. Saatte 120 ve 300'de fark +3,3 puandır ve anlamlı değildir (P = 0,09 ve 0,11). 1,1 çarpanı da denendi; çarpansız
kural kuramın verdiği değer olduğu ve GREENBURST'te daha çok darbe bulduğu için seçildi. Northern Cross'ta tavan etkisi vardır: yeni kesme ayar darbelerinin hepsini bulur. Orada
sınanan şey rakiplere üstünlük değil, bugünkü kesmenin hatasının giderilmesidir.

## Sınama
Aynı parçalar, aynı darbeler, aynı arama; eşik gerçek gökyüzünde saatte 60 olaydan, öteki yarıdan (Northern Cross'ta öteki gözlemlerden) kurulur. Karşılaştırılan yöntem bugünkü 1,0 kat kesmedir;
H7-H9 koşusu onu iki kolda da ölçer.
- **H11a (Northern Cross, 62 parça):** yeni kesme eskisinden çok darbe bulur; tek yönlü McNemar P < 0,05.
- **H11b (GREENBURST, 74 parça):** yeni kesme eskisinden 5 puandan çok geride değildir; farkın %95 alt sınırı > -5 puan ve parça bootstrap'inde P < 0,05.
- **H11 desteklendi:** ikisi birden tutar. Biri kalırsa H11 desteklenmedi ve hangisinin kaldığı yazılır.

Sınırlar yuvarlanmadan karşılaştırılır. İki koşul birden istendiği için çoklu sınama düzeltmesi yapılmaz.

## İkincil, karara girmez
Saatte 120 ve 300; H7-H9'da elle ayarlanan kesmeyle ve bütün rakiplerle fark; kalan akı; silinen kip sayısı; gerçekleşen eşikler.

## Bilinen sınırlar
- Düzeltme kanal ilintisi içindir. Zamanda ilintili gürültüde kenar yine düşük kalabilir; GREENBURST'te bugün silinen kiplerin çoğu böyledir.
- Darbeler yapaydır. Northern Cross bandı dardır (14,85 MHz) ve tek alettir; başka süzgeç bankalarına genelleme sınanmaz.
- H11 tutarsa bile yayımlanmış sonuçlar eski kesmeyle elde edilmiştir ve öyle kalır.

## Koşu kuralı
MATLAB çapraz kontrolü (`matlab/kenar_capraz.m`) 30 Aralık'ta geçti; yazar çalıştırdı (en büyük fark 4,8e-07, kip sayıları aynı). Kod dondurulur (`h11_donmus.json`), bu belge ve H7-H9 dondurma
kaydı yüklenir, sonra test dosyaları indirilir. Her kol bir kez koşar; H7-H9 ve H11 koşuları bitmeden özet alınmaz. Hata veren parça sessizce atılmaz.

## Donmuş kod (SHA-256, satır sonu LF)
- `gercek/kenar_onay.py`: 78520226d18c2887685dc2096a26ab96c357cf6f90e5192ab7ff6db3c5c0eae1
- `moduller/rf/kenar.py`: 3c30d286daafbac192371b83a923d9a74cc58419fc2719e6fafea335fc0aa9a5
