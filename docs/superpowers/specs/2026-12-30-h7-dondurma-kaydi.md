# Dondurma kaydı — H7-H9 temizleme kıyası

30 Aralık 2026. Ön kayıt 2026-12-29-h7-resmi-rakip-onkayit.md (SHA-256 d9d59a2977623083c68979bfd0513866c9122acb180463cbad6d8de771ab1d92) ve ek 1
2026-12-29-h7-ek1.md (SHA-256 1f84ddd76a257ca5e9db2448d1013142cded9edb78ac801252c60e0b6634d110). Bu kayıt test koşusundan önce yazıldı. Test sonucu yoktur; Northern Cross'un test dosyaları ve darbe
tabloları indirilmedi.

## Ayar koşusu ve seçim
İki kol tam bitti: GREENBURST 25 parça x 38 ayar, 150 darbe; Northern Cross 35 parça x 38 ayar, 190 birincil darbe. Eksik ya da hatalı satır yok.
Seçim kuralı ön kayıttaki gibidir: saatte 60 alarmda en çok darbe bulan ayar, eşitlikte tablodaki ilk sıra. Bulunan darbe sayıları saatte 60 / 120 / 300 alarm içindir.

| Yöntem | GREENBURST ayarı | bulunan (150) | Northern Cross ayarı | bulunan (190) |
|---|---|---|---|---|
| Temizlemesiz | - | 0 / 0 / 0 | - | 136 / 180 / 188 |
| Zero-DM eşleşmiş | - | 0 / 2 / 18 | - | 164 / 187 / 188 |
| IQRM | std, eşik 2 | 0 / 0 / 0 | std, eşik 2 | 168 / 189 / 189 |
| SK + Savitzky-Golay | SK 3, SG 0 | 0 / 0 / 0 | SK 3, SG 0 | 174 / 187 / 189 |
| MAD | alt bant 64, 3 sigma | 0 / 0 / 30 | alt bant 64, 4 sigma | 184 / 189 / 189 |
| Çarpıklık-basıklık | 0.25 s, 3 sigma | 0 / 0 / 0 | 0.25 s, 3 sigma | 184 / 189 / 189 |
| IQRM + Zero-DM | std, eşik 2 | 15 / 24 / 67 | std, eşik 2 | 190 / 190 / 190 |
| Low-rank | kenarın 1 katı | 69 / 75 / 82 | kenarın 1.5 katı | 190 / 190 / 190 |

## Test öncesi bilinenler (ayar verisi, karar değildir)
- **H9 artık desteklenemez.** GREENBURST ayar verisi low-rank için bugün kullanılan 1,0 kat kesmeyi seçti. Ön kayda göre bu durumda H9 desteklenmez.
- **GREENBURST'te beş rakip ve temizlemesiz veri saatte 60'ta hiçbir ayarda darbe bulmadı.** Onların ayarı bu yüzden eşitlik kuralıyla, tablodaki ilk sıra olarak
  belirlendi; bu yöntemler o noktada gerçekte ayarlanmış sayılmaz. Saatte 120 ve 300 sonuçları bu nedenle testte de yanında verilir.
- **1,0 kat kesme sakin veride darbeyi siler.** Northern Cross ayarında bu kesmeyle 190 darbenin 38'i bulundu ve darbe akısından ortanca %2 kaldı; 1,5 katta 190'ı
  bulundu ve %98 kaldı. Kesme alete göre ayarlanmadan kullanılmamalıdır. Testte 1,0 kat kesme de koşar ve sonucu her zaman verilir.
- **Northern Cross'ta tavan etkisi vardır:** low-rank ve IQRM + Zero-DM ayar darbelerinin hepsini buldu. H8 bir üstünlük değil, "zarar vermez" sınamasıdır.
- MATLAB çapraz kontrolü (low-rank kesmeleri, gökyüzü geri kurma) geçti; yazar 29 Aralık'ta çalıştırdı.

## 2-5. adımlarda değişenler
Yalnız ek 1'de yazılanlar. Kod, ek 1'den ve ayar koşusundan sonra değişmedi. Ayar ızgarası, ölçütler ve karar kuralları aynıdır.

## Sıradaki koşu
GREENBURST 74 parça ve Northern Cross 62 parça (128 dosya) birer kez koşar. İki kol bitmeden özet alınmaz.

## Özetler
Paketler: iqrm 0.2.0, your 0.6.7, jess 0.3.1, numpy 2.5.4, scipy 1.18.1. SHA-256 (dosyanın kendisi; `okuyucu.py` ve `fizik.py` CRLF satır sonludur, bu yüzden
özetleri satır sonunu LF yapan önceki kayıtlardakinden farklıdır, içerikleri aynıdır):

| Dosya | Özet |
|---|---|
| docs/revizyon/h7_ayar.json (seçilen ayarlar) | 5fd2eb91d6f499919ef5003d2f013c7c56bf5b85aad275ad40df7bef318e4125 |
| gercek/h7_kiyas.py | 6c1050dd6fcec80e79e1ca2c03c31e82d6b255ddf46b14bc55822eabba2c5e41 |
| gercek/h7_yontem.py | a7a94ebb722e6fbf15279b73ef99e62228836d468141741338eeaf350daeb76a |
| gercek/h7_veri.py | 4192151b547c3f34c24f30cf495709f1daef1f60b95e6980095066e13e7aa492 |
| gercek/p3_temizleme.py | b4b9d5c0b9e8f585c70dbaa0a19971b4dbec38d21645b4414b5ccb1ea57b25a2 |
| gercek/temizleyiciler.py | 0931bf46bf7b5d1f5054ba12ade7523ad3c0aefc1682b1bcb3647da413ffa4b1 |
| gercek/hizli_ara.py | e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7 |
| gercek/greenburst_far.py | 705fcbe7b6e2720b0401ad3e424d03fefe6928e58ec01292464a5efcb79a60d9 |
| gercek/null_aileleri.py | 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc |
| gercek/teori_sizinti.py | 9696887deb8e32c1ebc9462bd11cce80f299227dd3508a18e51d5af48b2a88a3 |
| moduller/rf/okuyucu.py | 4c6318975dab430735eab215e6b2cb2a9d5e2954649eebe5b2d8ab9ab955df67 |
| sentetik/fizik.py | b6dd692ebaa536169e378df7060d766d0c8ff28acb8253cefa26fcc46187aad2 |
