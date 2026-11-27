# Donmuş hattın doğrulanacağı yeni gözlem verisi — adaylar

Tarih: 11 Kasım 2026. Amaç: 15. dalın keşif niteliğindeki sonuçlarını (`docs/sonuclar/sifir_dunyalar_yorum.md` § 6) hiç bakılmamış bir gözlemde, ön kayıtla sınamak. Hat `hat-v1` etiketiyle donduruldu.

Aranan: sürekli (kesintisiz) arama kipinde kayıt (SIGPROC `.fil`), açık lisans, bu bilgisayarda işlenebilir boyut ve bir "bilinen cevap".

## Bulunanlar

| # | Veri | Erişim | Boyut | Bilinen cevap | Durum |
|---|---|---|---|---|---|
| 1 | **PSR J1935+1616 filterbank kayıtları** (Kania; Zenodo 10.5281/zenodo.16737518) | Açık, CC-BY-4.0 | `J1935.tar.gz` 35.7 GB (7 `.fil`, 2020-06 – 2021-09); `cut_lots_zerodm.tar.gz` 1.21 GB (çok sıfır DM parazitli tek kesit) | Atarcanın dönme periyodu: gerçek darbeler yalnız belirli dönme evrelerinde gelir | Kayıtta teleskop, bant, kanal sayısı, örnekleme yazmıyor; ancak dosya başlığından öğrenilir |
| 2 | FRB 121102, Green Bank 4–8 GHz (Breakthrough Listen, 26 Ağustos 2017) | Açık | 10 tarama; taramaların çoğu 76 GB | Yayımlanmış darbe listeleri (Gajjar 2018: 21; Zhang 2018: +72) | Çok büyük; binlerce kanal |
| 3 | FRB 121102, Arecibo 2016 fırtınası (Hewitt ve ark. 2022; 56 gözlem, ~59 saat, 478 darbe) | **Yalnız istek üzerine** | Bilinmiyor | 478 darbelik tablo | Bizim iki günümüz bu kampanyanın parçası; ideal veri, ama yazarlara yazmak gerekir |
| 4 | Küçük sınama dosyaları (Zenodo 3905426: `B0329+54.fil`, `FRB180417.fil`) | Açık | ~35 MB | İki atarca darbesi, bir FRB | İstatistik için çok küçük; yalnız okuyucu denemesi |

Açık olarak bulunamayanlar: FRB 121102'nin başka Arecibo günleri; FAST ve ATA'nın FRB kayıtları (istek üzerine); CHIME (yalnız darbe kesitleri).

## Değerlendirme (hipotez)

**1 numara en uygun görünüyor**, üç nedenle:

- **Bilinen cevap katalogdan değil fizikten gelir.** Atarca düzenli döner; gerçek darbeler dönme evresinin dar bir penceresine düşer, yanlış alarmlar evreye rastgele dağılır. Böylece her eşikte "kabul edilen adayların kaçı yanlış" sorusu, hiçbir kataloğa güvenmeden ölçülür. Bu, q değerlerinin (H8 türü iddia) doğrudan sınanmasıdır.
- **Çok sayıda olay.** Periyot ~0.36 s; saatte ~10 000 dönme. Zayıf darbeler için bol istatistik.
- **Farklı koşullar.** Başka teleskop, başka DM (~158), başka parazit ortamı; "ikinci kamera" sınaması. Küçük dosya özellikle sıfır DM parazitiyle dolu: prizma için zor bir durum.

Riskler:
- Teleskop ve kayıt ayarları bilinmiyor. Atarca çok parlaksa her darbe kolayca bulunur ve sınama anlamsızlaşır; çok sönükse hiç darbe bulunmaz. Küçük dosyanın başlığı ve ilk bakış bunu söyler.
- Evre penceresini belirlemek için periyodun veriden uydurulması gerekir (parlak darbelerle uydurulur, zayıf darbelerde sınanır; ön kayıtta yazılacak).
- Hattın veri setine özgü sabitleri (DM aralığı, kanal blokları, seyreltme) yeni veriye bir kuralla taşınmalı; kural veriye bakmadan yazılmalı.

**3 numara paralel yürütülebilir:** yazarlara e-posta ile veri istemek. Aynı yazışma adaylarımız hakkında görüş almak ("itiraf") için de fırsat olur. E-postayı kullanıcı gönderir; taslağı hazırlanabilir.

## Önerilen sıra

1. Kullanıcı onayıyla küçük dosyayı (1.21 GB) indir; başlığı oku, uygunluğu değerlendir. Hiçbir arama sonucu yorumlanmadan önce ön kayıt yazılır.
2. Uygunsa büyük arşiv (35.7 GB) için ayrıca onay istenir.
3. Uygun değilse 2 numaranın tek taraması ya da 3 numara değerlendirilir.

## Kaynaklar

- PSR J1935+1616 Filterbanks: [Zenodo 16737518](https://zenodo.org/records/16737518)
- Aggarwal ve ark. veri seti (mevcut): [Zenodo 5029530](https://zenodo.org/records/5029530)
- Hewitt ve ark. 2022, Arecibo 2016 fırtınası: [arXiv:2111.11282](https://arxiv.org/abs/2111.11282)
- Breakthrough Listen FRB 121102: [teknik sayfa](https://seti.berkeley.edu/frb-machine/technical.html), [Gajjar ve ark. 2018](https://arxiv.org/abs/1804.04101), [Zhang ve ark. 2018](https://arxiv.org/abs/1809.03043)
- Snelders ve ark. yeniden üretim paketi (GBT temel bant ürünleri): [Zenodo 8112803](https://zenodo.org/records/8112803)
- Küçük sınama dosyaları: [Zenodo 3905426](https://zenodo.org/records/3905426)

---

## Kayıt: deneme dosyası indirildi ve tanındı (11 Kasım 2026)

- **İndirme:** kullanıcı onayıyla, `cut_lots_zerodm.tar.gz`, 1 214 478 332 bayt, Zenodo 10.5281/zenodo.16737518. MD5 `26802cca40134dab2a651c1497659d72`, Zenodo'daki değerle aynı.
- **Arşiv:** açılmadan listelendi; tek düz dosya (`cut_lots_zerodm.fil`, 2 147 484 045 bayt), göreli yol. `data/gercek2/acik/` içine açıldı. Orijinal arşiv `data/gercek2/indirilen/` içinde, değiştirilmez.
- **Bakılan:** yalnız başlık ve beş adet 2 saniyelik parçanın kanal istatistikleri (`araclar/veri_tani.py`). Darbe ya da aday aranmadı.

| Alan | Değer |
|---|---|
| Biçim | SIGPROC, 8 bit, 1 IF, başlık 397 bayt |
| Kanal | 4096 × 0.234375 MHz; 960.1–1919.9 MHz |
| Örnekleme | 256 µs; 524 288 örnek; **134 saniye** |
| Zaman | MJD 59320.0445 (Nisan 2021) |
| Kaynak adı / konum | `TEMP`; RA 17:17:22.5, Dec +46:34:05 (J1935+1616 **değil**) |
| `telescope_id` | 6 |
| Ölü kanal | 93 / 4096 |
| Ortak zemin oranı | 2.3–2.8 (bağımsız gürültüde 1; Arecibo verimizde ~1.7) |

**Çıkarım (hipotez).** Bant, kanal sayısı ve örnekleme, Green Bank Teleskobu'nun (100 m) L bandındaki GREENBURST kayıt sisteminin yayımlanmış ayarlarıyla örtüşüyor. Doğrulanmadı; kayıtta yazmıyor.

**Bunun sonuçları:**
- Bu kesit bir atarca kaydı değil; 134 saniyelik, ortak zemini güçlü bir parazit örneği. Tek başına sınama için çok kısa: 24 dünyayla bile ~0.9 saatlik kontrol eder.
- Büyük arşivdeki atarca kayıtları da aynı sistemdense, J1935+1616 100 metrelik bir teleskopta **çok parlak** görünür (kaba hesap: tek darbe S/N'si yüzlerce). O zaman her darbe kolayca bulunur ve "zayıf sinyal" sınaması olmaz. Bu, önceden yazılan risklerden biriydi.
- Kesin bilmek için büyük arşivin tamamını indirmek gerekmez: baştaki küçük bir bölümü (ilk dosyanın başlığı ve birkaç saniyelik veri) yeterlidir.

---

## Kayıt: asıl arşivin başı incelendi — J1935 verisi UYGUN DEĞİL (11 Kasım 2026)

- **İndirme:** kullanıcı onayıyla `J1935.tar.gz`'nin yalnız ilk 209 715 200 baytı (aralıklı istek; tamamı 35.7 GB). `data/gercek2/indirilen/J1935_ilk200MB.tar.gz.part`.
- **Çıkarma:** `araclar/tar_bas_ac.py` ile kısmi arşivin başındaki ilk düz dosyanın eldeki bölümü alındı (arşivdeki ada güvenilmeden, sabit adla): `data/gercek2/acik_kismi/j1935_ilk_dosya_basi.fil`, 361 MB, **22.6 saniye**.
- **İlk dosya:** `J1935/data_2021-02-09_11-19-11.fil`, tam boyutu 8.59 GB (~537 saniye). Ayarlar deneme dosyasıyla aynı: 4096 kanal, 960–1920 MHz, 256 µs, 8 bit. Başlıktaki gök konumu iki dosyada da aynı ve atarcanınki değil; başlık konumuna güvenilemez.

**Parlaklık ölçümü** (bilinen DM 158.52 ve periyot 0.3587 s ile; yalnız bu 22 saniyede, temizleme yok):

| Ölçü | Değer |
|---|---|
| Beklenen dönüş sayısı | ~61 |
| S/N ≥ 5 tepe sayısı | 63; ardışık aralıklar tam 1 periyot, evre sabit |
| Tek darbe S/N'si | medyan ~330, en büyük ~506 |

**Karar: bu veri "zayıf sinyal" sınamasına uygun değil.** Atarca burada her dönüşte S/N ~300 ile görünüyor; bulunmayan darbe yok.
- Kanal sayısını 64'e indirmek S/N'yi ancak ~8 kat düşürür (~40); hâlâ çok parlak.
- Arka plan olarak da kullanılamaz: dispersiyon süpürmesi (~0.53 s) periyottan (~0.36 s) uzun, yani her an bantta darbe enerjisi var; darbeler zamanda maskelenemez ve sıfır dünyalarda kırıntı bırakır.

**35.7 GB'lık arşiv indirilmeyecek.** İndirilen iki parça (1.21 GB + 200 MB) ve açılmış hâlleri `data/gercek2/` altında duruyor; istenirse silinebilir.

## Kalan seçenekler (güncel)

| Seçenek | Ne sağlar | Bedel |
|---|---|---|
| **A. Hewitt ve ark. 2022'nin darbe listesiyle karşılaştırma** | Aynı iki günü başka bir ekip, başka bir hatla taramış (478 darbe, 56 gözlem). Listelerinde olup Aggarwal kataloğunda olmayan darbeler bizim katalog dışı adaylarımızla çakışıyorsa, bu adaylar için bağımsız bir ekibin teyidi olur | Küçük bir tablo; yeri doğrulanmalı (makalenin ek verisi ya da kurumsal arşiv). Aynı veri olduğundan gürültüye karşı bağımsız değildir; parazite, hat hatasına ve sınıflandırıcı yanlılığına karşı bağımsızdır |
| B. Yazarlardan Arecibo ham verisini istemek | Donmuş hattın 54 yeni gözlemde tam doğrulaması; en güçlü yol | E-posta; cevap süresi belirsiz. Kullanıcı gönderir |
| C. Green Bank 4–8 GHz, tek tarama | Başka teleskop ve bantta gerçek FRB darbeleri, yayımlanmış liste | 76 GB indirme; binlerce kanal |
| D. Zayıf bir atarcanın açık kaydı (ör. Parkes arşivi) | Evreden gelen kesin "bilinen cevap", zayıf darbelerle | Uygun kayıt aranmalı; yeni okuyucu (2 bit / PSRFITS) gerekebilir |

---

## Güncelleme: yeni arama (12 Kasım 2026)

| Veri | Ne | Boyut | Değerlendirme |
|---|---|---|---|
| **Lovell, FRB 121102** (Rajwade ve ark. 2020; Zenodo 3974768, CC-BY-4.0) | Aynı kaynak, başka teleskop (Jodrell Bank 76 m, 1.4 GHz), SIGPROC `.fil` kesitleri + darbe zaman listesi | 4.1 GB + 1.3 kB | **Seçildi.** Kimlik (DM 565) ve yan bant yöntemi doğrudan uygulanır; bilinen cevap bağımsız ekipten |
| FRB 20240619D (Ould-Boukattine ve ark. 2026; Zenodo 18184163) | Dwingeloo, Stockert, Nançay, Westerbork; yalnız darbe kesitleri | 36.5 GB | Başka kaynak; kesit |
| FRB 20201124A (Kirsten ve ark. 2024; Zenodo 10006350) | Biçim sayfada yazmıyor | 47.5 GB | Belirsiz, büyük |
| FRB 20200120E (Nimmo ve ark.; Zenodo 7555187) | 5 µs çözünürlüklü darbe dosyaları | ~1.5 TB | Çok büyük |

Ön kayıt taslağı: `docs/superpowers/specs/2026-11-12-lovell-dogrulama-design.md`. Donmuş hat etiketi: `hat-v2`.
