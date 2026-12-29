# Ön kayıt — H7-H9: resmî ve ayarlı rakiplerle temizleme kıyası, iki teleskopta

Tarih: 29 Aralık 2026. Kod: `gercek/h7_kiyas.py`, `h7_yontem.py`, `h7_veri.py`. Tohum 2912. H2'nin sonucu (28 Aralık: desteklendi, low-rank
büyük farkla önde) olduğu gibi kalır; bu deney onun üç açığını kapatmak için sonradan tasarlandı: rakipler yeniden yazılmıştı, ayarlanmamıştı ve eşik sıfır dünyadandı.

## Sorular
1. Yoğun parazitte low-rank, **resmî ve ayarlı** rakiplerden de çok darbe bulur mu?
2. Sakin veride zarar verir mi?
3. Daha az kip silmek, **yanlış alarm sabitken**, daha çok darbe bırakır mı?

## Veri
| Kol | Kaynak | Darbeler | Yanlış alarm nerede sayılır |
|---|---|---|---|
| gb, parazitli | GREENBURST boş gökyüzü, Zenodo 24848476; 99 parça x 16 s | bizim eklediğimiz, P3 dağılımı, yeni tohum | eklemesiz aynı parçalar |
| nc, sakin | Northern Cross 401-416 MHz, Zenodo 24718005 (CC-BY 4.0) | **veri sahibinin eklediği** (Geminardi 2026) | iki kopyadan geri kurulan darbesiz gökyüzü |

nc'de 97 gökyüzü parçası arşivde birden çok kez, farklı darbelerle yer alır. Darbe yalnız eklediği için kopyaların hücre hücre en küçüğü darbesiz kaydı
verir. Yalnız bu 97 parçanın 198 dosyası indirilir (53 GB). Kayıtların SHA-256 özeti denetlenir; darbe tablolarının özeti
yayımlanmamıştır, boyu denetlenir. Kopyaların en az yarı hücresi birebir aynı değilse parça hata verir.

**Roller.** gb: her dört parçadan biri ayar (25), üçü test (74). nc: gözlemlerin üçte biri ayar (26 gözlem, 35 parça), kalanı test (53 gözlem, 62 parça). Aynı
gözlem iki role girmez. Eşiğin iki yarısı gb'de dörtlü parça bloklarıyla, nc'de gözlemle ayrılır.

**Görülen.** GREENBURST'ün bütün parçaları P2b ve P3'te arandı; gb kolu kör değildir, yalnız ayar ile test ayrıdır. P3'ün 20 parçalık kip taraması 2,0 kat kesmenin ve
20-50 kipin daha çok darbe bıraktığını göstermişti; soru 3 oradan doğdu ve o parçaların bir bölümü test rolündedir.
Bu ön kayıttan önce kod yalnız bir ayar parçasında (41. parça; temizlemesiz, Zero-DM, low-rank) çalışıyor mu diye denendi.
**Görülmeyen.** nc'nin hiçbir örneği ve darbe satırı. Görülen: açıklama, dosya listesi, dosya başına darbe sayısı, tablo sütun adları, tar başlıkları.

## Yöntemler: her aileye altı ayar
| Aile | Kaynak | Ayarlar |
|---|---|---|
| IQRM | `iqrm` 0.2.0, yöntemin yazarının paketi (Morello) | istatistik std ya da ACF1; eşik 2, 3, 4; yarıçap %10, blok 1 s |
| SK + Savitzky-Golay | `your` 0.6.7, `sk_sg_filter` | SK 3, 4, 6 sigma; SG 0 ya da 5 sigma |
| MAD | `jess` 0.3.1, `mad_spectra_flat` (Kania; GREENBURST verisinin sahibi) | alt bant 64, 256; 3, 4, 5 sigma |
| Çarpıklık-basıklık | `jess` 0.3.1, `kurtosis_and_skew` | blok 0,25 s, 1 s; 3, 4, 5 sigma |
| IQRM + Zero-DM | Hombal ve ark. 2026'nın en iyi birleşimi | IQRM'nin altı ayarı |
| Zero-DM eşleşmiş; temizlemesiz | ayarı yok | 1'er |
| **low-rank** | bizim | Marchenko-Pastur kenarının 1; 1,5; 2; 3 katı; en büyük 5 ya da 20 kip |

Ayar, ayar rolünde saatte 60 alarmda en çok darbe bulandır; eşitlikte tablodaki ilk sıra. Seçim iki kolda ayrı yapılır. Low-rank'e rakiplerinden fazla hak
verilmez. İşaretlenen kanal-blok sıfırlanır (kanalın medyanı).

## Ölçüm
- Arama bütün yöntemlerde aynıdır (`hizli_ara`), taban S/N 5; DM 20-2000 (gb), 20-1100 (nc). nc zamanda 4 örnek ortalanır.
- **Eşik sıfır dünyadan değil, gerçek gökyüzünden:** öteki yarının darbesiz kaydında olay sayısını saatte 60'ta tutan en küçük S/N. 0,5 s içindeki adaylar bir olaydır.
- Bulundu: zaman ±(50 ms + 3w), DM ±max(10, %10) içinde, S/N eşiğin üstünde ve darbesiz verideki değerden en az 0,5 büyük (P3 ile aynı).
- Birincil darbeler DM >= 100. nc'de DM 20-100 darbeleri ayrı verilir, karara girmez.
- Kalan akı: darbenin temizleme sonrası izdüşümü. Darbenin kendisi iki kolda da tam bilinir (darbeli eksi darbesiz kayıt).

## Kararlar (birincil nokta saatte 60; Holm, aile hatası 0,05)
- **H7 (gb):** seçilmiş low-rank, yedi rakip kolunun **her birinden** çok darbe bulur; en büyük tek yönlü McNemar P'si Holm sonrası < 0,05.
- **H8 (nc):** seçilmiş low-rank hiçbir rakipten, temizlemesiz veri dahil, 5 puandan çok geride değildir: her farkta %95 aralığın alt sınırı > -5 puan ve Holm sonrası
  P < 0,05 (gözlem bootstrap'i). 5 puan, "zarar vermez" denebilecek en büyük kayıp olarak sonuçtan önce seçildi.
- **H9 (gb):** seçilmiş kesme, bugün kullanılan 1,0 kat kesmeden çok darbe bulur (McNemar). Ayar verisi 1,0'ı seçerse H9 desteklenmez.
- Sınırlar yuvarlanmadan karşılaştırılır. Ölçüt tutmazsa "desteklenmedi" yazılır; H7 tutmazsa yayında low-rank'in üstünlüğü "yeniden yazılmış rakiplere karşı"
  sınırında bile öne çıkarılmaz ve yeni sonuç aynı yerde, aynı büyüklükte verilir.

**Güç (benzetim).** H7, H9 (666 darbe, 74 parça): gerçek fark 3 puanken 0,56; 5 puanken 0,92. H8 (677 darbe, 53 gözlem): fark 0 iken 1,00; low-rank 2 puan
gerideyken 0,82; 5 puan gerideyken 0,02.

**İkincil (karara girmez):** saatte 30, 120, 300; gerçekleşen alarm oranı; S/N, genişlik ve DM dilimleri; kalan akı; silinen veri; süre; nc'de low-rank'in üstünlüğü.
Bir yöntemin eşiği tabana (5,0) dayanırsa yazılır.

## Sıra
1. Bu belge yüklenir. 2. Paketler ayrı bir ortama kurulur, resmî yöntem testleri geçer. 3. nc'nin yalnız ayar dosyaları indirilir; geri kurma ve zaman tanımı orada
denetlenir. 4. Ayar koşusu ve seçim. 5. MATLAB çapraz kontrolü (low-rank kesmeleri, gökyüzü geri kurma). 6. Kod, seçilen ayarlar ve paket sürümleri dondurulur; kayıt yüklenir.
7. nc test dosyaları indirilir, test bir kez koşar. Donmuş özet tutmazsa kod testi başlatmaz; koşu bitmeden özet alınmaz.
2-5. adımlarda ortaya çıkan her değişiklik dondurma kaydında nedeniyle yazılır. Ayar ızgarası ve kararlar değişmez.

## Bilinen sınırlar
- Darbesiz süre kısadır: saatte 60 alarm, her yarıda yaklaşık 10 olay demektir. Eşik bu yüzden gürültülüdür ve bootstrap aralıkları eşiğin belirsizliğini
  içermez; saatte 120 ve 300 sonuçları bu nedenle her zaman yanında verilir.
- iqrm-apollo ve PulsarX/filtool çalıştırılmadı (Linux/C++); IQRM'nin maske kararı yazarın Python paketinden, blok ve istatistik seçimi bizdendir.
- Zero-DM eşleşmiş süzgeç yayındaki formüldür, resmî kod değildir. AOFlagger (resmî SumThreshold) yoktur.
- nc'nin bandı dardır (14,85 MHz); darbelerin S/N tanımı veri sahibinindir ve bizim S/N'mizle birebir değildir. Darbeler yapaydır, gökyüzü gerçektir.
- gb tek teleskop, iki gün, üç dosyadır; test süresi 0,33 saattir. Kaydedilmemiş gerçek bir darbe varsa bütün yöntemlerde yanlış alarm sayılır.
