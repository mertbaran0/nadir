# Ön kayıt — H6: ayna dünyanın yanlış alarm öngörüsü (görülmemiş gökyüzü)

Tarih: 29 Aralık 2026. Kod: `gercek/pmps_ayna.py`. Tohum 3012. H1'in olumsuz sonucu (GREENBURST, 26 Aralık: kanal karıştırma eşiği, 0,35 [0,16-0,67])
geçerliliğini korur; bu, ondan sonra geliştirilen eşiğin ayrı sınamasıdır. H1-H4 ailesinin ve Holm düzeltmesinin dışındadır.

## Soru ve iddianın sınırı
Zamanı ters çevrilmiş kayıttan ("ayna") kurulan eşik, aynı kaydın düz yöndeki alarm oranını tutturur mu? Ayna araması, negatif DM taramasıyla aynı
ölçümdür; yeni bir arama yöntemi değil, yanlış alarm denetimi olarak sınanır. Gökyüzündeki alarm "yanlış" varsayılır: kayıtlarda etiketsiz bir pulsar ya
da gerçek darbe varsa oran yükselir ve sonuç aynanın aleyhine olur.

## Veri
Zenodo 15399789, `pmps_obs_sample_v3.tar.gz` (MD5 2eef4748c910d73e39d9edde8304eb8e, CC-BY 4.0): Parkes çok hüzmeli pulsar taramasının seyreltilmiş örneği.
70 kayıt x 35 dakika; 48 kanal x 6 MHz (1516,5 MHz'den aşağı), 2,5 ms, 8 bit. Özgün veri: Lyne ve ark. 2012, CSIRO, doi:10.4225/08/583746ac2c4de.

| Küme | Kayıt | Kullanım |
|---|---|---|
| Geliştirme | 10 (etiket tablosunda bilinen pulsar var) | prova, ayar |
| Ortak | 3 (geliştirme kaydıyla aynı anda alınmış) | hiç kullanılmaz |
| **Test** | **57 (etiketsiz), 51 ayrı işaret, 33,2 saat, 7467 parça** | bir kez |

**Görülen:** bütün dosyaların adı, boyutu, başlığı ve etiket tabloları; geliştirme kayıtlarının kanal profili ve her onuncu parçasının araması (131 parça).
**Görülmeyen:** test kayıtlarının örnekleri; hiçbiri çizilmedi, özetlenmedi ya da aranmadı.

## Yöntem (donmuş)
1. 16 s'lik parçalar. Dosyanın sonundaki yarım örnek (28 bayt, 70 dosyada da aynı) okunmaz.
2. Örnekler 5 dolayında küçük tam sayılardır. Medyan mutlak fark basamakta takıldığı için temizleyici, yapay saf gürültüde 48 kipin 48'ini siliyordu. Bu
   nedenle önce [-0,5; 0,5) titreme eklenir, sonra kanal başına medyan/MAD ölçeklenir. Test verisi görülmeden, yapay veride bulundu.
3. Low-rank temizleme ve arama: `gercek/hizli_ara.py`, DM 20-2000, arama tabanı S/N 5.
4. Kollar: düz (gökyüzü), ayna, C5 x 4 ve C16 x 2 (kanal karıştırma). Hepsi aynı temizlenmiş parçadan.
5. S/N 15 ve üstü olayın 2 s çevresi silinir. Düz ve ayna yönün parlakları **her** kolda silinir; yalnız düz yöndekini silmek yan tutardı.
6. 0,5 s içindeki adaylar bir olaydır.

## Karar
Eşik: dünyanın saatte N olay bıraktığı S/N. Oran = eşiği aşan gökyüzü olayı / dünya olayı (kopya başına). %95 aralık, aynı anda alınan hüzmeler tek birim
sayılarak işaretlerin yeniden örneklenmesiyle (2000 tekrar) ve eşik her tekrarda yeniden kurularak bulunur. Tolerans P1'deki gibidir:
aralık [0,5; 2] içindeyse **uyumlu**; değilse ve 1'i dışlıyorsa **uyumsuz**; öbür durumda **belirsiz**.

- **H6 desteklendi:** ayna saatte 60 **ve** 10 olayda uyumlu.
- **H6 desteklenmedi:** ikisinden en az biri uyumsuz. **Belirsiz:** uyumsuz yok, en az biri belirsiz.
- **Sınanamadı:** birinde beklenen olay 50'den az ya da eşik arama tabanında (tekrarların %1'inden çoğu tabana değerse de).

Sınırlar yuvarlanmadan karşılaştırılır (H5'te yuvarlanmış sınır bir ölçütü yanlış geçirmişti; bunun testi var). "Uyumlu", oranın 1 olduğu anlamına
gelmez: tolerans iki kat sapmaya izin verir, bu yüzden oran ve aralık her zaman birlikte yazılır.

**Güç (yapay sayım, 40 tekrar):** olaylar işaretler arasında orta derecede kümelenirse gerçek oran 1 ve 1,5 iken hep "uyumlu", 2,5 iken hep "uyumsuz".
Kümelenme çok güçlüyse saatte 10'da tekrarların %5-15'i "sınanamadı" olur.

## İkincil, betimleyici (karara girmez)
- C5 ve C16 aynı tabloda. H1'deki sapma burada da var mı? C5 de uyumlu çıkarsa bu yazılır; aynanın karıştırmadan üstün olduğu bu deneyden söylenmez.
- Saatte 30 ve 3 olay.

## Bilinen sınırlar
Tek teleskop, 1997 gözlemleri, seyreltilmiş örnek: 2,5 ms'den kısa darbeler ve tam bant çözünürlüğü sınanmaz. Kayıtları veri sahibi, sinir ağı eğitimi için seçti;
seçim ölçütü bilinmiyor. Kısmen gökyüzünün aynı bölgeleridir. Sonuç başka bir teleskoba kendiliğinden taşınmaz.

## Koşu kuralı
MATLAB çapraz kontrolü (`matlab/pmps_ayna_capraz.m`) geçtikten sonra kod dondurulur (SHA-256), bu belge yüklenir, sonra test bir kez koşar. Koşu bitmeden özet
alınmaz. Hata veren parça sessizce atılmaz: koşu durur, nedeni eke yazılır. 16'dan az canlı kanalı olan parça süreye katılmaz ve sayısı yazılır.
