# Dondurma kaydı — H13: Kania bileşik süzgeci

2 Ocak 2027. Ön kayıt: 2027-01-01-h13-kania-onkayit.md (SHA-256 729214f2ec06451da8c3ebc2be3c78948794743ff22c04a68520255f2ba9e670). Bu kayıt test koşusundan önce yazıldı; Kania süzgecinin test sonucu yoktur.

Ön kaydın tam metni, henüz yayımlanmamış bir sonucu andığı için makaleyle birlikte açılacaktır; yukarıdaki özet metni bugünden sabitler.

## Soru ve karar kuralları (ön kayıttan)
Soru: düşük ranklı temizleme, GREENBURST ekibinin bileşik süzgecinden (Kania ve ark., arXiv:2207.04653; MAD, Fourier alanında MAD, bant boyunca yüksek geçiren) çok darbe bulur mu?
Veri, yapay darbeler, arama ve eşik H7'nin donmuş düzenidir. Düşük rankın bu gökyüzündeki test sonucu önceden bilinmektedir; kör olan yalnız Kania süzgecinin sonucudur.
- **H13 (GREENBURST, birincil), saatte 60 alarm:** üç koşulun hepsi gerekir: bulunan darbe farkı > 0; tek yönlü McNemar P < 0,05; farkın parça bootstrap'iyle %95 alt sınırı > 0.
  Tutmazsa "desteklenmedi" yazılır. %95 üst sınır 0'ın altındaysa "Kania süzgeci daha iyidir" yazılır ve makalede aynı yerde, aynı büyüklükte verilir.
- **İkincil (Northern Cross):** düşük rank 5 puandan çok geride değildir (alt sınır > -5 puan). Karara girmez.
- Her zaman verilir: saatte 30, 120 ve 300 alarm; yayımlanan ayar; kalan akı; silinen pay; süre.

## Ayar koşusu ve seçim
İki kol tam bitti: GREENBURST 25 parça x 12 ayar, 150 darbe; Northern Cross 35 parça x 12 ayar, 190 birincil darbe. Eksik ya da hatalı satır yok.
Seçim kuralı ön kayıttaki gibidir. Bulunan darbe sayıları saatte 60 / 120 / 300 alarm içindir.

| Ayar | GREENBURST (150) | Northern Cross (190) |
|---|---|---|
| 64 kanal, 3 sigma, 1 kip | 2 / 6 / 69 | 185 / 189 / 189 |
| 64 kanal, 3 sigma, 6 kip | 12 / 24 / 84 | 174 / 174 / 174 |
| 64 kanal, 4 sigma, 1 kip | 3 / 5 / 66 | 185 / 189 / 189 |
| 64 kanal, 4 sigma, 6 kip | 9 / 22 / 80 | 174 / 174 / 174 |
| 64 kanal, 5 sigma, 1 kip | 2 / 5 / 64 | 185 / 189 / 189 |
| 64 kanal, 5 sigma, 6 kip | 12 / 19 / 76 | 172 / 174 / 174 |
| 256 kanal, 3 sigma, 1 kip | 3 / 8 / 79 | 186 / 189 / 189 **seçildi** |
| 256 kanal, 3 sigma, 6 kip | 31 / 38 / 44 | 173 / 174 / 174 |
| 256 kanal, 4 sigma, 1 kip | 4 / 9 / 81 | 186 / 189 / 189 |
| 256 kanal, 4 sigma, 6 kip (yayımlanan) | 34 / 37 / 46 | 173 / 174 / 174 |
| 256 kanal, 5 sigma, 1 kip | 4 / 7 / 81 | 186 / 189 / 189 |
| 256 kanal, 5 sigma, 6 kip | 35 / 37 / 45 **seçildi** | 173 / 173 / 174 |
| Düşük rank (H7'nin kayıtlı ayar satırları) | 69 / 75 / 82 | 190 / 190 / 190 |

## Ön kayıttan sonra değişenler
- **Kod düzeltmesi.** İlk ayar koşusu hata verdi ve sonuç yazmadan durdu: açık kanal sayısı tek olduğunda (GREENBURST'te 3813) paketin yüksek geçiren adımı bir kanal eksik döndürüyordu.
  Son kanal yinelenip süzgeçten sonra atıldı; zaman ekseninde zaten kullanılan çözümün aynısıdır. Düzeltme hiçbir sonuç görülmeden yapıldı. Çift kanal sayısında eski ve yeni kod on iki
  ayarda bit bit aynı çıktıyı verir. Bir parçanın hatası artık öbür parçaların sonucunu silmez ve koşunun sonunda bildirilir.
- MATLAB kontrolüne tek kanal sayısı durumu eklendi.
- Ayar listesi, ölçütler ve karar kuralları değişmedi.

## Test öncesi bilinenler (ayar verisi, karar değildir)
- GREENBURST'te seçilen sigma (5) denenen aralığın üst ucundadır; 3, 4 ve 5 sigmada 31, 34 ve 35 darbe bulundu. Aralığın dışında biraz daha iyi bir ayar bulunabilir. Liste önceden yazıldığı için genişletilmedi.
- Ayar verisinde düşük rank önde görünmektedir. Northern Cross'ta iki yöntem de tavana yakındır.

## MATLAB çapraz kontrolü
`matlab/h13_capraz.m` 2 Ocak 2027'de geçti; yazar çalıştırdı. En büyük fark 256 açık kanalda 5,2e-05, 255 açık kanalda 4,6e-05 (sınır 1e-3). Kod bundan sonra donduruldu.

## Sıradaki koşu
GREENBURST 74 parça ve Northern Cross 62 parça birer kez koşar. İki kol bitmeden özet alınmaz. Hata veren parça sessizce atılmaz.

## Donmuş kod (SHA-256, satır sonu LF)
Paketler: jess 0.3.1, numpy 2.5.4, scipy 1.18.1.
- `docs/revizyon/h13_ayar.json` (seçilen ayarlar): 0c0ee303f6399e4979cd4f3cf676399f886777f1e1bb42949eaec4be2532cf11
- `gercek/h13_kania.py`: 50af7d4bf2f933bbd47c0fa76d40579897b315b9f6478b136203640a9b2d1af6
- `gercek/h7_kiyas.py`: 6c1050dd6fcec80e79e1ca2c03c31e82d6b255ddf46b14bc55822eabba2c5e41
- `gercek/h7_yontem.py`: a7a94ebb722e6fbf15279b73ef99e62228836d468141741338eeaf350daeb76a
- `gercek/h7_veri.py`: 4192151b547c3f34c24f30cf495709f1daef1f60b95e6980095066e13e7aa492
- `gercek/p3_temizleme.py`: b4b9d5c0b9e8f585c70dbaa0a19971b4dbec38d21645b4414b5ccb1ea57b25a2
- `gercek/temizleyiciler.py`: 0931bf46bf7b5d1f5054ba12ade7523ad3c0aefc1682b1bcb3647da413ffa4b1
- `gercek/hizli_ara.py`: e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7
- `gercek/greenburst_far.py`: 705fcbe7b6e2720b0401ad3e424d03fefe6928e58ec01292464a5efcb79a60d9
- `gercek/null_aileleri.py`: 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc
- `gercek/teori_sizinti.py`: 9696887deb8e32c1ebc9462bd11cce80f299227dd3508a18e51d5af48b2a88a3
- `moduller/rf/okuyucu.py`: f47c20b2dc14e96272db24c802a1d0b0012784bfc008093b678071948a4cfb13
- `sentetik/fizik.py`: b7535227d68ffe4fcfa751eed0ea6597d979138024bea68b6855032b2cfcf323
