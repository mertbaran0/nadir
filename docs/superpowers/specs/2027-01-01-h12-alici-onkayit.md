# Ön kayıt — H12: düşük ranklı temizlemenin alıcı kesmesi, görülmemiş iki veride

Tarih: 1 Ocak 2027. Kod: `gercek/alici_onay.py`, `moduller/rf/kenar_alici.py`. Önceki ön kayıtların hiçbiri değişmez; H11'in kararı olduğu gibi kalır.

## Neden
H11'in kesmesi (`uyarlanan`) iki teleskopta ölçütlerini geçti. Sonra motora bağlanıp görülmüş Lovell verisinde denendi ve geriye gitti: S/N kuralıyla 24 patlamanın 18'i;
eski kesme (`sabit`) 22. Neden: komşu kanal ilintisi bütün parçadan ölçülüyor; geçici parazit komşu kanalları benzetince bu, alıcının özelliği sayılıyor ve parazit içeride kalıyor.

## Yöntem
`alici` kesmesi ilintiyi ve gürültü düzeyini 256 örneklik zaman dilimlerinde, zaman farkı alınmış veride ölçer, dilimlerin ortancasını alır. Kenar formülü H11'deki gibidir.
Elle ayarlanan katsayı yoktur. Dilim uzunluğu (256) görülmüş veride seçildi.

## Ne görüldü, ne görülmedi
- Görülen: yöntem; 31 Lovell dosyası (FRB 20121102A), GREENBURST ve Northern Cross AYAR parçalarında kuruldu. Oradaki sonuçlar: Lovell 23/24 (`sabit` 22, `uyarlanan` 18);
  Northern Cross 190/190 (38, 190); GREENBURST 82/150 (69, 77).
- **lv, görülmeyen:** üç Lovell kaydı (Zenodo 5256885: B0919+06, B0611+22, B0531+21; 672 kanal, 1396-1732 MHz). 19 Aralık 2026 ön kaydında "görülmedi" diye listelenmişti; o günden
  beri hiçbir analizde işlenmedi. Yalnız dosya başlıkları okundu. Aynı arşivdeki J1819-1458 kaydı daha önce işlendiği için alınmadı. Kayıtları yayımlayanların Heimdall sayıları literatürden biliniyordu.
- **nc, görülmeyen:** Northern Cross'un (Zenodo 24718005) H7-H11'de hiç kullanılmamış 87 gözleminden sabit tohumla seçilen 40'ı, gözlem başına bir dosya (10,7 GB). İndirilmedi.
  Liste `h12_donmus.json` içindedir.

## Deney
- **lv:** 685 parça (8 s), 1,52 saat, 1370 yapay darbe (parça başına iki; H7'nin dağılımı: S/N 5-30, 0,5-30 ms, DM 100-1500, bant genişliği 60-336 MHz). Veri 0,768 ms'ye ortalanır. Zaman ekseni ters
  çevrilir: kaydedilen pulsarın darbeleri negatif DM'ye düşer, alarm sayılmaz; parazit ve temizleme değişmez. Çok parlak darbelerin bir bölümü yine alarm verebilir; bu üç kesmeyi
  birlikte etkiler. Eşik, darbesiz gerçek gökyüzünde saatte **10** olaydır; 32 s'lik bloklar sırayla iki yarıya gider, her yarının eşiği ötekinden kurulur.
- **nc:** tablodaki birincil darbeler (DM >= 100, genişlik <= 30 ms). Dosyaların darbesiz kopyası yoktur; eşik bu veriden kurulmaz. Her kesmenin eşiği, 35 ayar parçasının darbesiz
  gökyüzünde saatte 60 olaydan önceden sabitlendi: `sabit` 6,00, `uyarlanan` 7,54, `alici` 7,44.
- Arama, darbe eşleştirme ve bulunma ölçütü H7-H11'deki donmuş koddur. lv'de darbeli ölçüm darbesizi en az 0,5 geçmelidir; nc'de bu koşul uygulanamaz.

## Deney hatayı yakalayabiliyor mu? (görülmüş Lovell, karar değildir)
Aynı deney önce 31 görülmüş dosyada koştu (217 parça, 0,48 saat, 434 darbe):

| Saatte alarm | `sabit` | `uyarlanan` | `alici` | `uyarlanan` - `sabit` | `alici` - `sabit` |
|---|---|---|---|---|---|
| 10 | 206 | 173 | 219 | -7,6 puan [-16,1; -0,2] | +3,0 puan [-2,3; +7,9] |
| 60 | 256 | 243 | 260 | -3,0 [-6,9; +0,5] | +0,9 [-0,2; +4,0] |

Bilinen hata saatte 10'da görünüyor, saatte 60'ta büyük ölçüde gizleniyor; lv'nin nominali bu yüzden 10 seçildi.

## Ölçütler
- **H12a (lv):** `alici`, `sabit`ten 5 puandan çok geride değildir: farkın %95 alt sınırı > -5 puan ve P(fark <= -5) < 0,05. Aralık, 32 s'lik blokların bootstrap'idir (4000 çekiliş); eşikler her
  çekilişte yeniden kurulur, yani eşiğin belirsizliği içeridedir.
- **H12b (nc):** `alici`, `sabit`ten çok darbe bulur: tek yönlü McNemar P < 0,05 ve fark > 0.
- **H12 desteklendi:** ikisi birden tutar. Biri kalırsa desteklenmedi ve hangisinin kaldığı yazılır. İki koşul birden istendiği için çoklu sınama düzeltmesi yapılmaz.
  Sınırlar yuvarlanmadan karşılaştırılır.

## Okuma kuralı (sonuçtan önce)
- lv'de `uyarlanan` da `sabit`in gerisine düşmezse, bu kayıtlarda bilinen hata oluşmamıştır. O zaman H12a yalnız "zarar yok" der; "hata düzeldi" denmez.
- `alici`nin `sabit`ten iyi olduğu lv'de ancak ikincil sonuç olarak yazılır. H12 desteklenirse motorun sonraki sürümünde varsayılan kesme `alici` olmaya adaydır; yayımlanmış sonuçlar değişmez.
- H12 kalırsa neden aranır; bu veriler o andan sonra görülmüş sayılır.

## İkincil, karara girmez
`alici` ile `uyarlanan`, `uyarlanan` ile `sabit` farkları; lv'de gerçekleşen eşikler; kalan akı; silinen kip sayısı.

## Bilinen sınırlar
- Darbeler yapaydır. lv, hatanın bulunduğu teleskop ve banttır: kayıtlar yenidir, alet yeni değildir.
- nc dar bantlıdır, tavan etkisi beklenir ve eşiği aynı aletin ayar gözlemlerinden taşınır. Oradaki soru bir hatanın giderilmesidir, rakiplere üstünlük değil.
- Yoğun girişimli GREENBURST bu sınamada yoktur; orada yalnız görülmüş ayar parçalarının sonucu vardır.

## Koşu kuralı
MATLAB çapraz kontrolü (`matlab/kenar_alici_capraz.m`) 1 Ocak 2027'de geçti; yazar çalıştırdı (dört durumda kip sayıları aynı, en büyük fark 2,3e-06). Kod donduruldu. Bu belge yüklenir, sonra lv koşar ve
nc dosyaları indirilip koşar. Her kol bir kez koşar; iki kol bitmeden özet alınmaz. Hata veren parça sessizce atılmaz.

## Donmuş kod (SHA-256, satır sonu LF)
- `gercek/alici_onay.py`: 7a6fee0ae8f1813c50e37a17b38771b8d7e3ebc973aee1c9c3b27e554fe9033e
- `gercek/h7_kiyas.py`: 6c1050dd6fcec80e79e1ca2c03c31e82d6b255ddf46b14bc55822eabba2c5e41
- `gercek/h7_yontem.py`: a7a94ebb722e6fbf15279b73ef99e62228836d468141741338eeaf350daeb76a
- `gercek/h7_veri.py`: 4192151b547c3f34c24f30cf495709f1daef1f60b95e6980095066e13e7aa492
- `gercek/p3_temizleme.py`: b4b9d5c0b9e8f585c70dbaa0a19971b4dbec38d21645b4414b5ccb1ea57b25a2
- `gercek/hizli_ara.py`: e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7
- `gercek/null_aileleri.py`: 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc
- `gercek/teori_sizinti.py`: 9696887deb8e32c1ebc9462bd11cce80f299227dd3508a18e51d5af48b2a88a3
- `moduller/rf/kenar.py`: 3c30d286daafbac192371b83a923d9a74cc58419fc2719e6fafea335fc0aa9a5
- `moduller/rf/kenar_alici.py`: 4027f15201d85fb08ccdca60d353be75ce40c0f6e2e50d2d0a85a351501ed3a5
- `moduller/rf/okuyucu.py`: f47c20b2dc14e96272db24c802a1d0b0012784bfc008093b678071948a4cfb13
- `sentetik/fizik.py`: b7535227d68ffe4fcfa751eed0ea6597d979138024bea68b6855032b2cfcf323
