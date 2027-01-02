# Ön kayıt — H14: seyrek alarmda (saatte 3 ve 1) temizleme, Parkes PMPS

Tarih: 2 Ocak 2027. Kod: `gercek/h14_seyrek.py`. Ölçüm, eşik ve eşleştirme H7'nin donmuş kodudur (`gercek/h7_kiyas.py`); kayıt okuma ve ölçekleme H6'nınkidir (`gercek/pmps_ayna.py`).

## Soru
Gerçek taramalar saatte birkaç alarmla çalışır. Önceki temizleme kıyasları kısa kayıtlarda, saatte 60 alarmda yapıldı. Seyrek alarmda hangi temizleme daha çok darbe bulur?

## Geliştirmede görülen zayıflık ve düzeltmesi
On geliştirme kaydında (5,8 saat, 1310 parça, 1980 yapay darbe) düşük ranklı temizleme seyrek alarmda açıkça geride kaldı. Nedeni, bütün kanallarda aynı anda görülen kısa parlamalardır
(DM 0). Kipleri zayıf olduğu için düşük rank onları silmez; aramanın alt sınırı olan DM 20'ye sızıp eşiği S/N 12'ye çıkarırlar. Zero-DM süzgeci tam olarak bunları siler. Düzeltme,
Zero-DM'i düşük rankla birleştirmektir. Üç birleşim denendi, saatte 3'te en çok bulan seçildi: **önce Zero-DM, sonra alıcı kesmeli düşük rank** ("birleşim").

| Geliştirme, bulunan / 1980 | saatte 3 | 1 | 10 | 60 |
|---|---|---|---|---|
| Temizlenmemiş | 0 | 0 | 0 | 1036 |
| IQRM (ayar 0) | 0 | 0 | 0 | 1089 |
| Zero-DM | 1024 | 888 | 1427 | 1585 |
| IQRM + Zero-DM, saatte 3 için seçilen (ayar 1) | **1169** | 890 | 1442 | 1581 |
| IQRM + Zero-DM, saatte 1 için seçilen (ayar 5) | 1132 | **935** | 1446 | 1587 |
| Düşük rank, 1,0 kat | 126 | 68 | 357 | 1344 |
| Düşük rank, alıcı kesmeli | 139 | 61 | 388 | 1341 |
| Düşük rank 1,0 kat, sonra Zero-DM | 1071 | 887 | 1211 | 1350 |
| Alıcı kesmeli düşük rank, sonra Zero-DM | 1091 | 881 | 1226 | 1336 |
| **Zero-DM, sonra alıcı kesmeli düşük rank (birleşim)** | **1102** | 918 | 1281 | 1399 |

Geliştirmede birleşim rakibi geçmedi: saatte 3'te 3,4 puan geridedir [-5,1; -1,6]. Saatte 10 ve 60'ta fark büyür (-8,1 ve -9,2 puan), çünkü düşük rank darbe akısının üçte birini siler.
Bu yüzden "birleşim daha iyidir" iddiası sınanmaz.

## Veri
Zenodo 15399789 (CC-BY 4.0), H6'daki test kümesi: 57 kayıt, 51 gözlem işareti, 33,2 saat, 7467 parça. Her yedinci parçaya üç yapay darbe eklenir (yaklaşık 3200 darbe): S/N 6-20,
genişlik 2,5-50 ms, bant genişliği 60-288 MHz, DM 100-1500; tohum 101. Darbesiz gökyüzü bütün parçalarda sayılır.

**Görülen.** Bu kayıtlar H6'da (ayna eşiği) ve H10'da (bilinmeyen sinyaller) işlendi; 1,0 kat düşük rankın bu gökyüzünde kaç alarm verdiği bilinmektedir.
**Görülmeyen.** Zero-DM, IQRM, alıcı kesmesi ve birleşimlerin bu kayıtlardaki hiçbir sonucu; bu darbeler hiçbir kolda.

## Yöntem
- Kollar: temizlenmemiş; Zero-DM; IQRM; IQRM + Zero-DM (iki ayar); düşük rank 1,0 kat; düşük rank alıcı kesmeli; birleşim. IQRM yazarların paketidir (`iqrm` 0.2.0).
- Rakibe altı ayar hakkı verildi; birleşime üç. Ayar yalnız geliştirme kayıtlarında seçildi: en çok bulan, eşitlikte ilk ayar.
- Eşik: gözlem işaretleri sırayla iki yarıya ayrılır; bir yarının eşiği öbür yarının darbesiz gökyüzünden kurulur. Saatte 3 alarm yaklaşık 50, saatte 1 yaklaşık 16 olaya dayanır.
- Bir darbe, adayın S/N'si eşiği aşar ve darbesiz verideki değeri en az 0,5 geçerse bulunmuş sayılır.

## Kararlar (saatte 3 alarm; üç P'ye Holm)
Güven aralıkları gözlem işaretlerinin yeniden örneklenmesiyle bulunur (5000 tekrar).
- **H14a, zayıflık:** IQRM + Zero-DM (ayar 1), alıcı kesmeli düşük ranktan çok darbe bulur. Fark > 0, tek yönlü McNemar P < 0,05, %95 alt sınır > 0. Bu, bizim yöntemimizin aleyhine bir
  hipotezdir; desteklenirse makalede aynı büyüklükte yazılır.
- **H14b, düzeltme:** birleşim, alıcı kesmeli düşük ranktan çok darbe bulur. Aynı üç koşul.
- **H14c, geride kalmama:** birleşim, IQRM + Zero-DM'den (ayar 1) 5 puandan çok geride değildir. Farkın -5 puandan küçük olmasına karşı tek yönlü bootstrap P < 0,05 ve %95 alt sınır > -5 puan.
- H14c tutmazsa "geride kalmadığı gösterilemedi" yazılır. Farkın üst sınırı 0'ın altındaysa, H14c tutsa bile, "rakip daha iyidir" ayrıca yazılır.
- Her zaman verilen, karara girmeyen: saatte 1, 10 ve 60; bütün kollar; saatte 1'de rakibin o düzey için seçilen ayarı; birleşimin yalnız Zero-DM'e karşı farkı; eşikler; kalan akı.

**Güç.** Geliştirmedeki etki a ve b'de 49-52 puandır, güç 1'e yakındır. H14c'de gerçek fark 0 ya da -2 puanken güç yaklaşık 1; -3,4 puanken (geliştirmedeki değer) 0,64; -4,5 puanken 0,12.
Yani H14c'nin tutmaması olasıdır.

## Sıra
1. Bu belge yerel kayda girer. 2. MATLAB çapraz kontrolü (`matlab/h14_capraz.m`). 3. Kod, ayar ve paketler dondurulur; belge ve dondurma kaydı herkese açık depoya yüklenir.
4. Test bir kez koşar. Donmuş özet tutmazsa kod testi başlatmaz; eksik parça varken özet alınmaz. 16'dan az canlı kanalı olan parça işlenmez, sayısı yazılır.

## Bilinen sınırlar
- Tek teleskop, 1997 gözlemleri, 2,5 ms örnekleme, 48 kanal; darbeler yapaydır.
- Kayıtlarda etiketsiz pulsar darbesi varsa bütün kolların eşiğini yükseltir. Geliştirme kayıtlarından birinde (PM0008_02751) DM 250 dolayındaki parlak adaylar büyük olasılıkla böyledir.
- Alıcı kesmesi uzak kanal ilintisini 24-60 kanal aralıkta ölçer; 48 kanalda 48 ve ötesi yoktur ve sıfır sayılır. 51 geliştirme parçasında bunun kesmeye etkisi en çok %0,6'dır; birleşimde
  silinen kip sayısını hiçbirinde değiştirmedi. Kesmenin kodu H12'de donduğu için değiştirilmedi.
- Aralıklar eşiğin belirsizliğini içermez.
