# Sistem nasıl çalışır?

Sade dille, her aşamanın ne yaptığı, hangi dosyada olduğu ve şu anki durumu. Son güncelleme: 8 Kasım 2026 (0. dal sonu).

Durum etiketleri: **yazıldı** (testli çalışıyor) · **yer tutucu** (arayüz hazır, basit kural var, gerçek hali sonra) · **yazılmadı**.

## Büyük resim

```
Veri dosyası → [A0 tanı] → [A1 zarf] → [A3 döngü: ayrıştır → korunum → puanla → kova] → günlük
                                              ↑ modül (oyuncak, ileride RF, parçacık...)
```

Çekirdek (`cekirdek/`) veri türünü bilmez. Her veri türü bir modül (`moduller/`) olarak takılır ve
çekirdeğe 6 parça sağlar: tanıyıcı, okuyucu, ayrıştırıcılar, imzalar, birleştirme (korunum) kuralı, gürültü modeli.
Sözleşme: `cekirdek/modul_arayuzu.py`.

## Aşamalar

| Aşama | Ne yapar (sade dille) | Dosya | Durum |
|---|---|---|---|
| **A0** Tanıma | Tüm modüllere "bu veri senin mi?" diye sorar. Skor düşükse ya da iki modül berabereyse tahmin etmez, "bilinmiyor" der. Eksik parçalı modülü hiç kabul etmez. | `cekirdek/kayit_defteri.py`, `moduller/kayit.py` (54. dal), `cekirdek/tur_profili.py` (45. dal) | yazıldı ve sınandı; motor yoluna bağlanması 76. dal |
| **A1** Güvenli kopya | Veriyi bir "zarfa" koyar: kopyasını alıp kilitler, SHA-256 özetini çıkarır. Her meta alanı doğrulanmış / belgelenmiş / bilinmiyor / çelişkili diye etiketlenir; bilinmeyen tahmin edilmez. Sensörün önceden kaybettikleri ayrı kaydedilir. | `cekirdek/zarf.py` | yazıldı |
| **A2** Karar yöneticisi | Veri parçalarını risk sınıfına (yeşil/sarı/kırmızı) ayırır, yanlış alarm bütçesini sınıflara dağıtır; gerekmiyorsa küresel eşikte kalır. | `cekirdek/yonetici.py`, `gercek/yonetici_frb.py` | yazıldı (56. dal, 3/3 kapı); motor yoluna henüz bağlı değil |
| **A3** Adım adım ayrıştırma | Önce bloklarda yerel olaylar, sonra tüm veride küresel olaylar çıkarılır. Her adımdan sonra 6 korunum denetimi; geçmeyen adım geri alınır. Bütçe ve durma kuralı gürültüden desen uydurmayı sınırlar. | `cekirdek/dongu.py`, `cekirdek/korunum.py`, `cekirdek/bloklama.py`; RF ayrıştırıcıları `moduller/rf/ayristiricilar/` | yazıldı |
| **A4** İmza taraması | Her bileşen için imzalar üzerinde olasılık dağılımı; "BİLİNMİYOR" her zaman yarışır. Adaylar iki eksenli kovalara (güven × sınanma) yerleşir, hiçbiri silinmez. | `cekirdek/puanlayici.py` (`OgrenenPuanlayici`, `BirlesikPuanlayici`), `cekirdek/ogrenme.py`, `moduller/rf/ozellikler.py`, `cekirdek/kovalar.py`, `gercek/ogrenen_puanlayici.py` | öğrenen puanlayıcı yazıldı (7. dal, sentetikte); 23. dalda FRB adaylarının gerçek özellikleriyle eğitildi (katalog = gerçek, sıfır dünya = yanlış) ve kural tabanlıyla birleştirildi: kural türü söyler, öğrenen "FRB / yanlış alarm / BİLİNMİYOR" olasılığını verir; kova kararı aday / bilinen / BİLİNMİYOR. Ön kayıtlı 4 sınama tuttu, kazanç tek günden geliyor (`docs/sonuclar/ogrenen_puanlayici.md`) |
| **A5** Hipotez üreteci | Açıklanamayanlar için aday açıklamalar üretir. | `cekirdek/fikir.py`, `moduller/rf/sablonlar.py` (fikir = çalıştırılabilir şablon) | yazıldı (44. dal; 44c'de 4/4 kapı); zincire bağlandı (80. dal) |
| **A6** Hipotez testleri | Hipotezlerin öngörülerini veriyle sınar: en bilgili testi seçer, olasılıkları günceller, tutmayanı eler. | `cekirdek/hipotez.py`, `gercek/hipotez_frb.py` | yazıldı (21. dal; FRB'de keşif) |
| **A7** Örüntü analizi | Açıklanamayanları (K4) bağımsız gözlemler arasında kümeler; bilinmeyen dedektörü alışılmadığı ölçer. | `cekirdek/terfi.py`, `cekirdek/bilinmeyen.py`, `cekirdek/kalinti_muayene.py` | yazıldı (42., 46b., bilinmeyen dalları); motor yoluna henüz bağlı değil |
| **A8** Bilgi bağlama | Adayları kataloğa köken kaydıyla bağlar (eşleşme / uyuşmazlık / yeni / kaçırılan / çelişkili). | `cekirdek/katalog_bag.py` | yazıldı (45. dal, 6/7 kapı); motor yoluna henüz bağlı değil |
| **A9** Arayüz ve rapor | Ayrıştırma haritası, kovalar, kararların gerekçesi; canlı tarama. | `cekirdek/gunluk.py`, `arayuz/` | yazıldı (20.–22. dallar; yerel) |
| **A10** Geri besleme | Doğrulanan yeni imzalar insan onayıyla kitaplığa girer. Kitaplık sürümü değişince adaylar yeniden puanlanır. | `cekirdek/kovalar.py` (`rescore`), `cekirdek/terfi.py` (terfi önerisi, insan onayı) | yazıldı (46b. dal, 4/5 kapı); motor yoluna henüz bağlı değil |

## Korunum: "veri kaybetmeden" nasıl sağlanıyor?

"Kalıntı = orijinal − bileşenler" tanımı tek başına hep doğru çıkar (totoloji). Bu yüzden `korunum.py` gerçek kayıp yollarını ayrı ayrı denetler:

1. `hash` — orijinal değişmedi mi?
2. `shape` — hiçbir örnek/olay atılmadı mı?
3. `recombine` — bileşenler + kalıntı, float64'te bağımsız toplanınca orijinali veriyor mu? (tolerans 1e-10 × en büyük değer)
4. `finite` — hesaplamada yeni NaN/sonsuz çıktı mı? (orijinalde zaten olanlar sayılmaz)
5. `loss_record` — sensörün kayıp kaydı korunuyor mu?
6. `oversubtraction` — bileşen fazla çıkarılıp kalıntıda ters izi kaldı mı? (kendi hatasını anomali sanmayı önler)

MATLAB çapraz doğrulaması (`matlab/korunum_dogrulama.m`): 3. ve 6. denetimin değerleri Python ile aynı çıktı
(fark 0 ve 6e-19).

## Diğer dosyalar

| Dosya | Ne işe yarar |
|---|---|
| `cekirdek/ayarlar.py` | Tüm eşikler tek yerde; hepsi keyfi başlangıç değeri, kalibre edilecek |
| `moduller/oyuncak/` | En basit modül: sabit kayma + sinüs ayırır. Çekirdeğin türden bağımsız olduğunu gösterir |
| `araclar/oyuncak_veri_uret.py` | Gerçek değeri bilinen oyuncak veri üretir |
| `araclar/matlab_icin_disa_aktar.py` | Sonuçları MATLAB doğrulaması için CSV'ye yazar |
| `testler/` | 102 test (`python -m pytest -q`) |

## Bilinen sınırlar (0. dal sonu)

- Eşikler ve olasılıklar kalibre değil; her aday `calibrated = False`.
- Gürültü modelleri basit: oyuncak modül periyodogram medyanı kullanıyor; renkli (kırmızı) gürültüde yanlış düzey verebilir. 4. dalda ölçülecek.
- Blok bileşenleri tam uzunlukta bellekte tutuluyor; büyük gerçek veride `memmap`'e geçilecek (3. dal).
- Windows Akıllı Uygulama Denetimi scipy'nin bir parçasını engelliyor; çekirdek ve oyuncak modül scipy kullanmıyor.

## Sentetik veri üreteci (1. dal) — `sentetik/`

Gerçek değeri bilinen radyo zaman-frekans verisi üretir. Veri katman katman kurulur, **her katmanın katkısı (Δ) ayrı
saklanır** ve hepsinin toplamı son veriye tam eşittir (üreteç de kayıpsız). Dizi biçimi `(hüzme, kanal, örnek)`,
kanal 0 = en üst frekans (1670 MHz tarafı).

| # | Katman | Ne yapar | Dosya |
|---|---|---|---|
| 1 | gürültü | Beyaz gürültü, σ = 1 (tüm şiddetler buna göre) | `katmanlar/gurultu.py` |
| 2 | darbe | Periyodik dizi / tek FRB / pulsar; DM gecikmesi, kanal içi yayılma, isteğe bağlı tayf indisi ve saçılma; akı korunur | `katmanlar/darbe.py` |
| 3 | parazit K1 | Hombal uyumlu: dar bant, geniş bant, periyodik | `katmanlar/parazit_k1.py` |
| 4 | parazit K2 | 50 Hz şebeke, radar, kayan uydu bandı | `katmanlar/parazit_k2.py` |
| 4b | örtüşme | FRB'nin üstüne dar bant parazit (çoklu görüş sınavı için) | `uretec.py` |
| 5 | kırmızı gürültü | P(f) ∝ f^−α, kanallar arası ortak kısım ρ | `katmanlar/kirmizi.py` |
| 6 | kazanç | Bant geçirgen × yavaş sürüklenme (ÇARPIMSAL) | `katmanlar/kazanc.py` |
| 7 | kırpılma | ADC doyması (DOĞRUSAL DEĞİL); maske kaydedilir | `katmanlar/kirpma.py` |

- **Tohumlar:** her katman/hüzme kendi adlı rastgele akışını kullanır (`tohum.py`); bir katmanı kapatmak diğerlerini
  bit düzeyinde değiştirmez.
- **Çoklu hüzme:** gökteki kaynak yalnız kendi yönündeki hüzmede güçlü; yersel parazit her hüzmede (`fizik.py`, `katmanlar/_ortak.py`).
- **Gerçekleşen S/N:** son veride dedispersiyon + **yerel taban (kayan medyan) çıkarılarak** kutu süzgeçle ölçülür
  (`olcum.py`). Genel medyan kullanılsaydı kırmızı gürültü S/N'yi rastgele bozardı.
- **Çıktı:** `uretim.json` (ayarlar, tohum, sürüm, hash'ler), `gercek.json` (gerçek değerler), isteğe bağlı
  `katmanlar.npz`, `veri.npz`, 8 bit `huzme_k.fil` (`sigproc.py`).
- **Izgara:** `ayarlar/hombal2026.json` → 3360 vektör; `python sentetik/calistir.py ayarlar/hombal2026.json <cikti> [--sinir N] [--sakla]`.
  Varsayılan "sil" modu dizileri siler, JSON'ları tutar; her vektör ayarlarından birebir yeniden üretilir.
- **Ölçek:** `kucuk` (256 kanal, 1.024 ms) ≈ 6 s/vektör; `tam` (Hombal) yalnız Colab/sunucuda.
- **MATLAB:** `matlab/sentetik_dogrulama.m` DM gecikmesini ve S/N ölçümünü bağımsız tekrarlar.

Bilinen sınırlar: sintilasyon ve frekansa bağlı hüzme genişliği yok; uydu gerçek yörünge değil; `kucuk`/`orta`
ölçekte sonuçlar Hombal ile yalnız eğilim olarak karşılaştırılır; Hombal'in 21 parazit senaryosu birebir değil.

## RF modülü (3. dal) — `moduller/rf/`

Radyo zaman-frekans verisini çekirdeğe takar. Veri `(kanal, örnek)`; bloklar **zaman** bloklarıdır.
Okuma: 8 bit `.fil` (nicemleme + 0/255 doyma maskesi kayıp kaydına) ya da sentetik kayıpsız klasör.

| Sıra | Ayrıştırıcı | Kapsam | Ne yapar | Pulsu nasıl korur |
|---|---|---|---|---|
| 1 | `dar_parazit` | yerel | Kanal istatistikleri (komşuya göre seviye, yayılım, ACF1) ile aykırı kanallar; 0.2 s kayan medyanla parazit seviyesi | Dispers darbe tek kanalda kısa; medyana girmez |
| 2 | `arka_plan` | yerel | Kanal başına 2 s kayan medyan taban (bant geçirgen, kazanç, kırmızı gürültünün yavaşı) | Pencere en geniş darbenin ≥ 2.5 katı |
| 3 | `genis_parazit_korumali` | yerel | Sıfır-DM **ortancasında** aykırı olaylar; **dispersiyon sınavı** (DM>0 %10 daha güçlüyse korunur); kalanlar ZDMF ağırlığıyla | Basit ZDMF'nin düşük DM kaybına karşı |
| 4 | `periyodik_parazit` | küresel | Sıfır-DM ortalamasında güçlü periyot (50 Hz vb.); DM>0'da daha güçlüyse pulsar sayılır | Pulsara dokunmaz |
| 5 | `tek_darbe` | küresel | DM × kutu ızgarası (2^n'den sık) kaba-ince arama; parametrik bileşen | — |
| 6 | `pulsar` | küresel | DM ızgarasında FFT + harmonik toplamı, harmonik düzeltme, katlanmış S/N ile DM inceltme | — |

- **Çekirdek kancaları:** dispers darbe örnek başına gürültünün altındadır (S/N 42 → ~0.4σ/örnek). Modül
  `kalinti_gurultu_mu` ve `bilesen_onemi` ile bu kararları kanal ve zaman boyunca toplanmış serilerde verir.
- **Mini kıyas (64 kanal, W 40 ms):** DM 20'de korumalı yöntem darbenin %98'ini, basit ZDMF %14'ünü korur;
  DM 50'de ZDMF %30. Kayıp, darbe genişliği bant kaymasını aştığında (darbe neredeyse geniş bant) ortaya çıkar.
- **Bilinen sınırlar:** darbeye komşu parazit olayları "dispers olabilir" diye korunup kalıntıda kalabilir
  (örtüşme → çoklu hüzme/G1 gerekir); FFA yok; dedispersiyon hızlandırılmamış; tüm eşikler keyfi
  (`moduller/rf/ayarlar.py`), 4. dalda kalibre edilecek.
- **MATLAB:** `matlab/rf_arama_dogrulama.m` (+ `rf_dene.m`) tek darbe aramasını bağımsız tekrarlar.

## Kıyas (4. dal) — `kiyas/`

Parazit temizleme yöntemlerini aynı sentetik veride, **aynı 8 bit girdiyle** karşılaştırır.

| Dosya | Ne yapar |
|---|---|
| `kiyas/yontemler.py` | `ham`, `zdmf` (Men 2019), `iqrm` (`kiyas/iqrm.py`, Morello 2022 yeniden uygulaması), `iqrm_zdmf` (Hombal'in en iyisi), `rf_korumali` (bizim zincir) |
| `kiyas/olcum.py` | Bilinen konumda S/N; Fp (S/N ≥ 7), doğru geri kazanım (0.8–1.25 × referans), şişme, yenme, kalan parazit |
| `kiyas/kosu.py` | Paralel, sürdürülebilir koşu: `python kiyas/kosu.py --deney AD [--dm ..] [--w-ms ..] [--snr ..] [--p ..] --isci 6` |
| `kiyas/rapor.py` | `python kiyas/rapor.py AD` → `docs/sonuclar/AD.md` + SVG grafikler |

Sonuçlar: `docs/sonuclar/`. Bağımsız kod incelemesi (9 Kasım) bulguları ve düzeltmeleri: `.superpowers/sdd/kiyas/progress.md`
(çalışma kaydı) ve `testler/rf/test_inceleme_duzeltmeleri.py`.

## Çoklu hüzme (5. dal) — `moduller/rf_cok/`

Aynı gökyüzüne farklı yönlerden bakan N hüzme (yük `(hüzme, kanal, örnek)`). Model:
`x_k = g_k·parazit + G_k(θ)·gök + gürültü`. Parazit tüm hüzmelere ≈ aynı (g ≈ 1), gök kaynağı hüzme desenine göre
(G). İki bilinmeyen, N ölçüm → en küçük kareler ayırır; g ile G paralelse (**kör nokta**) ayıramaz ve bunu raporlar.

| Dosya | Ne yapar |
|---|---|
| `kazanc.py` | Parazit hüzme kazançları g: güçlü ortak anlarda/kanallarda hüzme kovaryansının ilk özvektörü |
| `gok_aday.py` | Hüzme farkı verisinde tek darbe araması; kaynak konumu θ hüzme deseni uyumuyla |
| `ayrisabilirlik.py` | g–G açısı, koşul sayısı, kör nokta kararı, açıyı en çok büyüten ek hüzme önerisi |
| `ayristiricilar.py` | `OrtakParazit` (g·r), `GokDarbe` (G·s); kör noktada hiçbir şey çıkarılmaz |
| `modul.py`, `imzalar.py` | Okuyucu (çok hüzmeli sentetik klasör), çekirdek kancaları, imzalar (`rfi_ortak`, `frb_cok_huzme`) |

Bulgular: örtüşen parazitte tek hüzme S/N'yi %118'e şişirirken çoklu hüzme %95–98 doğru geri kazanır; yoğun geniş
bant parazitte N=3 ayrıştırmanın gürültü bedeli var (%81), N=7'de yok (%104). Gauss hüzmede uzak kaynak kör nokta
değildir (G'nin yönü korunur); kör nokta = kaynağın hüzmelere eşit uzaklığı. En iyi ek hüzme önerisi kendiliğinden
"referans anten" çıkar (yalnız paraziti gören hüzme). Doğrusal hüzme dizilişinde dik yöndeki kaynak konumu ölçülemez.
MATLAB: `matlab/cok_huzme_dogrulama.m`.


## Kalibrasyon (6. dal) — `kalibrasyon/`

Eşiklerin bir kısmı artık ölçülerek seçildi (`moduller/rf/ayarlar.py`'de "KALİBRE" notlu). Rapor: `docs/sonuclar/kalibrasyon.md`.

| Eşik | Önce (keyfi) | Şimdi | Nasıl |
|---|---|---|---|
| Tek darbe S/N | 7.0 | 7.2 | Saf gürültüde kör aramanın en yüksek S/N'si (180 dosya) → Gumbel → 60 s'de %0.1 yanlış alarm |
| Dispersiyon üstünlüğü | 0.10 | 0.30 | 11 125 etiketli olayda ROC; yanlış koruma ≤ %0.5 iken en yüksek darbe koruması (%75 → %91) |
| Alt bant gecikmesi | 2.0 örnek | 0.75 örnek | aynı ROC |

Kalibre edilmeyenler (hâlâ keyfi): periyodik/pulsar ayrımı, arka plan maske eşiği, IQR katsayısı, çok hüzmeli açı/koşul eşikleri.
`python kalibrasyon/yanlis_alarm.py`, `python kalibrasyon/dispersiyon_roc.py`, `python kalibrasyon/rapor.py` ile yeniden üretilir.

## İmza tarayıcı (7. dal, yol haritası 6a) — `yapay_zeka/`, `cekirdek/ogrenme.py`

**Tek cümle:** bileşenin hangi ayrıştırıcıdan çıktığına değil, **kendi verisine** bakıp "bu ne?" sorusuna olasılıklarla
cevap veren, bilmediğini "BİLİNMİYOR" diyebilen küçük bir öğrenen model.

**Benzetme:** eski puanlayıcı paketin üstündeki etikete bakıyordu ("dar parazit kutusundan çıktı, demek dar parazit").
Yenisi paketi açıp içine altı yönden bakıyor (zaman, frekans, dispersiyon, sürüklenme, periyodiklik, genlik) ve hiç
görmediği bir şeyse "bunu tanımıyorum" diyor.

| Parça | Ne yapar | Dosya |
|---|---|---|
| Özellikler | Bileşenden 16 sayı: altı bakış açısı (ölçekten bağımsız, genlik hariç) | `moduller/rf/ozellikler.py` |
| Veri kümesi | Sentetik üreteçte tek tür açılır; o katmanın katkısı + biraz gürültü = etiketi kesin örnek. Eğitimde hiç görülmeyen K2 türleri (şebeke, radar, uydu) "bilinmeyen" sınavı | `yapay_zeka/veri_kumesi.py` |
| Model | numpy ile lojistik regresyon ve küçük sinir ağı (MLP); doğrulamada iyi olan seçilir | `cekirdek/ogrenme.py`, `yapay_zeka/egit.py` |
| Kalibrasyon | Sıcaklık ölçekleme: "%80 eminim" dediğinde gerçekten %80 doğru olsun; ECE ile ölçülür | `cekirdek/ogrenme.py` |
| BİLİNMİYOR | Bilinen sınıfların merkezlerine Mahalanobis uzaklığı; çok uzaksa pay BİLİNMİYOR'a gider | `cekirdek/ogrenme.py` (`MahalanobisAcikKume`) |
| Kıyas | Gerçek ayrıştırıcı çıktılarında kural tabanlı ile yan yana | `yapay_zeka/boru_hatti.py`, `yapay_zeka/degerlendir.py` |

PyTorch kullanılmadı (Windows Akıllı Uygulama Denetimi riski; problem küçük). Sonuçlar: `docs/sonuclar/imza_tarayici.md`.
Yeniden üretim: `python yapay_zeka/veri_kumesi.py 400`, `python yapay_zeka/boru_hatti.py 30`, `python yapay_zeka/degerlendir.py`.
MATLAB: `python araclar/imza_matlab_icin.py`, sonra MATLAB'da `matlab/imza_dogrulama.m`.

## Gerçek veri (8. dal) — `gercek/`, `moduller/rf/okuyucu.py`

**Tek cümle:** sistemi ilk kez gerçek bir gözlemde (FRB 121102, Arecibo, iki gün, ~3.2 saat) çalıştırıp, başka bir ekibin
bulduğu 133 darbenin kaçını bulduğumuzu ölçüyoruz.

**Benzetme:** sentetik veriyle antrenman bitti, şimdi gerçek maç; hakemin (yayımlanmış katalog) not defteriyle karşılaştırıyoruz.

| Parça | Ne yapar | Dosya |
|---|---|---|
| Parçalı okuyucu | 4–5 GB dosyayı belleğe almadan, istenen zaman parçasını okur | `moduller/rf/okuyucu.py` |
| Katalog | Makalenin 133 darbesini (zaman, DM, S/N) okur | `gercek/katalog.py` |
| Çok adaylı arama | Bir parçadaki tüm darbeleri bulur (yalnız en güçlüsünü değil) | `moduller/rf/arama.py` (`aday_ara`) |
| Tarama | 8 s'lik parçalar (örtüşmeli), 8× seyreltme, sağlam normalleştirme, üç temizleme yöntemi | `gercek/tarama.py` |
| Negatif kontrol | Aynı veri zamanda **ters çevrilip** aranır: gerçek darbe kaybolur, gürültü/parazit kalır → yanlış alarm hızı → eşik | `gercek/tarama.py`, `gercek/kiyas.py` |
| Kıyas ve rapor | Bire bir eşleştirme (±50 ms), geri kazanım, kaçırılanlar, katalog dışı adaylar (hipotez) | `gercek/kiyas.py`, `gercek/rapor.py` |
| Aday sınıflandırıcı (yapay zekâ) | Katalogu hiç görmeden öğrenir: "kesin yanlış" örnekler ters zaman adayları, "darbe" örnekleri ters veriye eklenen sentetik darbeler; bir günde eğitilip öbür günde sınanır | `gercek/kesit.py`, `gercek/aday_ozellik.py`, `gercek/egitim_kumesi.py`, `gercek/siniflandirici.py` |
| İnceleme | Katalog dışı adayların dinamik tayf galerisi (numpy ile PNG) ve "en yakın komşular darbe mi" ölçüsü | `gercek/gorsel.py`, `gercek/inceleme.py` |
| Doğrulama | Seyreltmesiz yeniden arama, alt bant tutarlılığı, yanlışların ölçülen DM dağılımıyla p değeri; testlerin gücü bilinen gerçek/yanlış gruplarda ölçülür | `gercek/dogrulama.py`, `gercek/dogrulama_calistir.py` |

Yeniden üretim: `python gercek/tarama.py <ham|zdmf|rf_korumali> <ileri|ters>`, sonra `python gercek/rapor.py`.
Sonuç: `docs/sonuclar/frb121102.md`.

## Zemin yarışı (11. dal) — `moduller/rf/zemin.py`, `gercek/zemin_yarisi.py`

**Tek cümle:** Gerçek veride tüm kanallarda birlikte dalgalanan "zemini", darbeye zarar vermeden ayırmak için altı yol denendi ve ZDMF'yle yarıştırıldı.

**Benzetme:** Kalabalık bir odada konuşan birini duymak gibi. Uğultuyu kesersen sesin bir kısmı da gider; asıl soru, hangi yöntemin uğultuyu çok, sesi az kestiği.

| Yöntem (fikir) | Ne yapar |
|---|---|
| medyan_zemin (antikor) | Kanalların medyanını zemin sayar, her kanaldan kazancıyla çıkarır |
| komsu_fark (diferansiyel) | Her kanaldan komşularının ortalamasını çıkarır |
| svd_prizma (prizma) | Veriyi "renklerine" (SVD kipleri) ayırır; gürültüden güçlü kipleri zemin sayar |
| hizli_avci (avcı) | Kanal başına kısa pencereli (0.25 s) kayan medyan taban |
| kalbur (koyun) | 0.1 s'den geniş yapıları elekte tutar, dar darbeyi geçirir |
| etiketle (virüs) | Ortak zeminin aşırı yükseldiği anları maskeler (silmez, saklar) |

Her yöntemde korunum geçerli: orijinal = temiz + bileşen. Yöntemler iki sınavdan geçer:

- **Ters zaman kontrolü:** saatte ≤ 1 yanlış alarm eşiğinde kaç katalog darbesi bulunuyor.
- **Ekleme sınavı:** gerçek veriye bilinen darbeler eklenir, temizlemeden sonra S/N'leri ölçülür (`gercek/ekleme_sinavi.py`).

Sonuç: `docs/sonuclar/zemin_yarisi.md` + `zemin_yarisi_yorum.md`. Ön kayıtlı ölçütü kimse geçemedi. SVD prizma yanlış alarm tabanını ~3 kat düşürdü (76/133 darbe), bedeli darbe S/N'sinde ~%2 kayıp oldu.

Yeniden üretim: `python gercek/zemin_yarisi.py [tarama|ekleme|rapor|hepsi]`.

## SVD prizma deneyi (12. dal) — `gercek/geri_bulma.py`

**Tek cümle:** Gerçek veriye bilinen 400 darbe gizleyip, her yöntemin aynı yanlış alarm sınırında kaçını geri bulduğunu ölçüyoruz.

**Benzetme:** Bir dedektörü sınamak için kuma bilinen yerlere madeni para gömmek. Kaç tanesini bulduğu, dedektörün duyarlılığını gösterir. Bunu yaparken "boş yere ötme" sayısı (yanlış alarm) her dedektörde aynı tutulur.

| Parça | Ne yapar | Dosya |
|---|---|---|
| Ekleme listesi | 8 S/N düzeyi × 50 darbe; katalog darbelerinden uzak, rastgele zaman, DM ve bant | `gercek/geri_bulma.py` (`ekleme_listesi`) |
| Geri bulma | Parçayı taramadakiyle aynı biçimde okur, darbeyi ekler, temizler, arar, kuralları uygular | `bulma_snr` |
| Karar | Eşleştirilmiş McNemar testi (aynı darbeler, iki yöntem) ve %50 bulma S/N'si | `mcnemar_tek_yonlu`, `snr50` |
| MATLAB | SVD prizmanın bağımsız yeniden hesabı | `araclar/svd_matlab_icin.py`, `matlab/svd_prizma_dogrulama.m` |

Sonuç: SVD prizma 296/400 darbe buldu, ZDMF 51/400. Ayrıntı: `docs/sonuclar/svd_prizma.md` + `svd_prizma_yorum.md`.

Yeniden üretim:
- `python gercek/tarama.py svd_zdmf ileri|ters`
- `python gercek/geri_bulma.py`

**Sınıflandırıcıyı SVD prizmaya taşıma (12. dal):** Önceki sınıflandırıcı hattı aynen kullanıldı, yalnız temizleme yöntemi ZDMF yerine SVD prizma oldu.
- Değişen yerler: `gercek/kesit.py` (`hazirla(..., yontem=)`), `gercek/egitim_kumesi.py 4000 svd_prizma`, `gercek/siniflandirici.py siniflandirici_svd_prizma`.
- Karşılaştırma: `gercek/svd_siniflandirici.py`.
- Sonuç: 93/133. Önceki en iyi 80/133 idi.

**Aday doğrulama, SVD ile (13. dal):** 9. dalın doğrulama zinciri ve galeri artık temizleme yöntemini parametre olarak alıyor.
- Çalıştırma: `python gercek/dogrulama_calistir.py svd_prizma`, `python gercek/inceleme.py svd_prizma`.
- Galeri: `data/gercek/inceleme_svd_prizma/galeri.html`.
- Sonuç: 29 adayın 20'si FRB'nin DM penceresinde; tahminen ~17–21'i gerçek darbe.

## Dava dosyası (14. dal) — `gercek/kanit.py`, `gercek/dava.py`, `gercek/kor_teshis.py`

**Tek cümle:** Bir adaya tek başına "gerçek" diyebilmek için birbirinden bağımsız kanıtları topluyoruz. Her kanıtın ne kadar güvenilir olduğunu, cevabını bildiğimiz örneklerde ölçüyoruz.

**Benzetme:** Bir mahkeme dosyası düşünün. Kamera kaydı, parmak izi, eşkal, tanık ifadesi... Hâkim her kanıta aynı güveni vermez; parmak izi, "ona benziyordu" ifadesinden ağır basar. Biz de her kanıtın ağırlığını bilinen suçlu ve masumlarda ölçüyoruz.

| Kanıt | Ne ölçer |
|---|---|
| K1 kesilmemiş kayıt | Temizlenmemiş veride de var mı; SVD'nin çıkardığı parçada mı yaşıyor |
| K2 parmak izi | Gecikme frekansın −2. kuvvetiyle mi artıyor (uzaydan gelen darbe böyle davranır) |
| K3 eşkal | Genişlik, tayf merkezi ve bant genişliği bilinen darbelere benziyor mu |
| K4 ses teşhisi | Resmi bilinen darbelerin resimlerine benziyor mu |
| K5 mazeret | DM 0'da ya da negatif DM'de de var mı; tek bir kanalda mı |
| K6 öncesi/sonrası | Çevresindeki ±30 s zaten çalkantılı mı |
| Kör teşhis | Kullanıcı etiketsiz resimleri işaretler; isabeti bilinen örneklerde ölçülür |

Sonuç: Dosya tek başına ön kayıtlı kesinlik ölçütünü (0.95) geçemedi; 0.85'te kaldı. Kanıtların naif toplamı aşırı güven üretiyor. Ayrıntı: `docs/sonuclar/dava_dosyasi_yorum.md`.

## Sıfır dünyalar (15. dal) — `gercek/dunya.py`, `gercek/dunya_deney.py`, `gercek/dunya_analiz.py`

**Tek cümle:** Aynı gözlemden, içinde darbenin var olamayacağı ama gürültü ve parazitin aynen kaldığı kopyalar üretiyoruz; bu kopyalarda bulunan her aday kesin yanlış olduğu için, sistemin ne sıklıkla yanıldığını doğrudan ölçebiliyoruz.

**Benzetme:** Elmanın kesinlikle olmadığı, ama masası, ışığı ve gölgeleri aynı olan 24 oda. Kameramız bu odalarda kaç kez "elma var" diyorsa, yanılma sıklığı odur.

**Nasıl kurulur:** 53 aktif kanal bitişik 5 dilime bölünür. Her dilim kendi içinde ters çevrilir ve dilimler, hiçbiri eski yerinde kalmayacak şekilde yeniden dizilir.
- Darbe bozulur: frekanstan frekansa düzgün artan gecikme merdiveni kırılır, hiçbir DM'de toplanamaz.
- Parazit kalır: tüm kanallarda aynı anda görülen bir olay, kanalların yeri değişse de aynı anda kalır.
- Zamana dokunulmaz; parazit ileri yöndeki haliyle durur.

| Parça | Ne yapar | Dosya |
|---|---|---|
| Dönüşüm | Kanal dilimlerini karıştırır; yön adları `d<k>` (ileri + dünya k), `td<k>` (ters + dünya k) | `gercek/dunya.py` |
| Sızıntı sınavı (S1) | Darbe ekle, sonra karıştır: kırıntı aday üretiyor mu | `gercek/dunya_deney.py` |
| Dünya taraması ve kümesi | 27 dünyayı tarar, adayların özelliklerini çıkarır, eğitim için dünyalara darbe ekler | `gercek/dunya_deney.py` |
| Analiz | Karıştırma tarafsız mı (S2), eski sınıflandırıcının gerçek yanlış alarm hızı (H9), yeni sınıflandırıcı (H7), aday başına yanlış alarm hızı ve q değeri (H8), denetimler (S3, S4) | `gercek/dunya_analiz.py` |
| MATLAB | Dönüşümün bağımsız yeniden kurulması | `araclar/dunya_matlab_icin.py`, `matlab/dunya_dogrulama.m` |

**Rol ayrımı:** d1–d8 eğitim, d9–d20 eşik, d21–d24 hiç kullanılmamış denetim. Böylece eşiğin doğru olup olmadığı taze veride sınanır.

Yeniden üretim:
- `python gercek/dunya_deney.py s1`
- `python gercek/dunya_deney.py tarama`
- `python gercek/dunya_deney.py kume`
- `python gercek/dunya_analiz.py`

**Önemli uyarı:** ters zamanda dilim içi çevirme yapılmaz (`tn<k>`). Zaman tersi ile dilim içi kanal tersi birlikte darbeyi geri getirir; `td<k>` dünyaları bu yüzden geçerli bir kontrol değildir.

Sonuç: `docs/sonuclar/sifir_dunyalar.md` ve `sifir_dunyalar_yorum.md`.
- Kontrol kopyaları, ters zaman kontrolüyle aynı yanlış alarm hızını verdi ve hiç kullanılmamış kopyalarda eşiği tuttu.
- Bu kopyalarla eğitilen sınıflandırıcı 133 darbenin 105'ini buldu (önceki 94) ve 31 katalog dışı adaya q ≤ 0.05 verdi.
- İki ön kayıtlı geçerlilik kapısı tutmadığı için bu son iki sonuç doğrulayıcı sayılmıyor; yeni bir gözlemde sınanmaları gerekiyor.
- Triyaj tavan ölçümü: `python gercek/triyaj_tavan.py`, sonuç `docs/sonuclar/triyaj_tavan.md`.

## İkinci alan: parçacık verisi (17. dal) — `moduller/parcacik/`, `parcacik/deney.py`

**Tek cümle:** Radyo teleskobu için kurduğumuz çekirdeği hiç değiştirmeden CERN'in çarpıştırıcı verisine uyguladık ve kuark–karşı-kuark parçacıklarının bıraktığı tümsekleri bulduk.

**Benzetme:** FRB'de kanalları bir fizik yasasıyla (dispersiyon) hizalayıp darbeyi tek bir anda topluyorduk. Burada iki müonu başka bir fizik yasasıyla (görelilik; değişmez kütle) birleştiriyoruz; aynı parçacıktan gelen çiftler hep aynı kütlede toplanıp bir tümsek yapıyor.

| Parça | Ne yapar | Dosya |
|---|---|---|
| Kütle histogramı | Her olayın iki müonundan değişmez kütle; logaritmik ızgara 2–110 GeV | `moduller/parcacik/tumsek.py` |
| Elmasız oda | Olay karıştırma (bir olayın müonu başka olayınkiyle) ve aynı-yüklü çiftler | `tumsek.py` (`karistir`) |
| Tümsek arama | Pürüzsüz zemin + Gauss çekirdekli tarama; eşik elmasız odalardan | `tumsek.py` (`tara`, `tumsekler`) |
| Çekirdek modülü | Zemin ve tümsekleri çekirdeğin bileşenleri olarak ayırır; PDG imzaları; BİLİNMİYOR yarışır | `moduller/parcacik/modul.py` |

Sonuç: J/ψ, ψ(2S), Υ(1S), Υ(2S) ve Z, tablo kütlelerine %0.4 içinde bulundu; sahte tümsek çıkmadı.

Yeniden üretim: `python parcacik/deney.py`.

## Derin öğrenme (18. dal) — `gercek/goruntu.py`, `colab/derin_ag.ipynb`, `gercek/derin_ag_analiz.py`

**Tek cümle:** Her adayın iki resmine bakıp "darbe mi" diye karar veren bir evrişimli sinir ağı. Katalog ya da insan etiketi görmeden, yalnız gözlemin kendi kontrol kopyalarıyla (sıfır dünyalar) eğitildi.

**Benzetme:** Röntgen filmi okuyan bir doktor. Bir resim yetmeyince ikinci açıdan çekilmiş film (DM–zaman) tanıyı çok kolaylaştırıyor.

| Parça | Ne yapar | Nerede çalışır |
|---|---|---|
| Resim üretimi | Her aday için frekans–zaman ve DM–zaman resmi | bu bilgisayar (`gercek/goruntu.py`) |
| Eğitim | Sabit mimarili evrişimli ağ; gün gün çapraz | Colab, GPU (`colab/derin_ag.ipynb`) |
| Karar | Eşik, kalibrasyon denetimi, katalogla karşılaştırma | bu bilgisayar (`gercek/derin_ag_analiz.py`) |

Sonuç: 133 darbenin 119'u, saatte ≤ 1 yanlış alarmda. Önceki en iyi 105'ti.

## Kimlik ekseni ve yan bantlar (19. dal) — `gercek/yan_bant.py`

**Tek cümle:** Hedef kaynağın gerçek darbeleri bir "kimlik" taşır (DM ≈ 565); kimliği olmayan adaylar gerçek verinin kendi yanlış alarmlarıdır, ve bunları sayarak sistemin gerçek yanılma hızını ölçeriz.

**Benzetme (kullanıcının):** Alarm çaldığında ev sahibi kimliğini gösterip kapatabilir, hırsız gösteremez. Kimlik gösteremeyenleri sayınca, evde kaç hırsız olduğunu öğreniriz.

Sonuç: gerçek verinin yanılma hızı, elmasız odaların öngördüğünün ~5 katı çıktı. Yan bantlarla kalibre edilince katalog dışı 86 adaydan ~7'sinin yanlış olması bekleniyor; 60 aday tek tek destekli.

## Ayırıcı tanı (21. dal) — `cekirdek/hipotez.py`, `gercek/hipotez_frb.py`

**Tek cümle:** Her aday için birkaç rakip açıklama (gerçek darbe, parazit/alet, işlemsel kalıntı, gürültü, BİLİNMİYOR) yarışır; sistem her adımda en çok bilgi verecek ucuz testi seçer, sonuca göre olasılıkları günceller ve tutmayan açıklamayı eler.

**Benzetme (kullanıcının):** Doktorun ayırıcı tanısı: önce ateş-tansiyon gibi ucuz ve ayırt edici testler, sonra gerekiyorsa pahalı olanlar; tutmayan teşhis listeden düşer.

Sonuç: gerçek darbelerin %93'ü "gerçek darbe" ile bitti (V1 tuttu). Sıfır dünya yanlışlarının %30'u da öyle bitti (V2 tutmadı): aynı veri üzerindeki ucuz testler, darbeye benzeyen gürültüyü ayıramıyor. Kararlar keşif niteliğinde.

## Arayüz (yol haritası 8) — `arayuz/`

**Tek cümle:** Sistemin sonuçlarını tarayıcıda gösteren, parçacık modülünü de tek tuşla canlı çalıştıran yerel bir uygulama. Yalnız standart Python kitaplığıyla yazıldı; ek kurulum gerekmez.

**Başlatma:**
- `python arayuz/sunucu.py` (port verilmezse 8765), sonra tarayıcıda `http://127.0.0.1:8765`.
- Uygulama yalnız bu bilgisayardan açılır.

**Sekmeler:**

| Sekme | İçerik |
|---|---|
| Özet | Bulunan darbe sayısı, ön kayıtlı sınamaların sonuçları, yöntemlerin gelişimi (80 → 119) |
| Canlı tarama | Üstte **tüm kayıt** genel bakışı (gün seçilir): kayıtlı sonuçlardan ağın kabul ettiği adaylar (x = zaman, y = DM; boyut = S/N, koyuluk = ağ puanı) ve katalog darbeleri (yeşil/kırmızı üçgen = ağ buldu/kaçtı); bir noktaya tıklayınca o bölge canlı işlenir (`/api/genel`, `veri.genel_bakis`). Altta gerçek kayıt 8 s'lik parçalar hâlinde işlenir ve her parça gelir gelmez çizilir: 1) ham, 2) SVD prizmayla temizlenmiş, 3) DM–zaman haritası, 4) (isteğe bağlı) SVD prizmanın çıkardığı zemin; korunum satırı "ham = temiz + zemin" farkının en büyük değerini gösterir (~1e-15). **Sıfır dünya yan yana** seçilirse aynı parçanın kanalları blok blok karıştırılmış kopyası (`gercek/dunya.py`, varsayılan d21) sağ sütunda işlenir: gerçek darbenin papyonu orada kaybolur (en parlak darbe S/N 108 → ≤ 10). **Öğrenen puanlayıcı canlı (25. dal):** her parçada S/N'si en yüksek 8 aday, eğitimdekiyle aynı özellik hesabıyla (adayın çevresindeki 5 s'lik kesit) çekirdeğin birleşik puanlayıcısından geçer; o günü görmemiş kat modeli ve 23. dalda dondurulmuş eşik kullanılır (`gercek/ogrenen_puanlayici.canli_puanlayici`). Halka rengi kovayı gösterir: turuncu = aday, gri = yanlış alarm, mor = BİLİNMİYOR, kesikli = puanlanmadı; dosya kenarında kesit sığmazsa "kenar" yazılır (aday sessizce atılmaz). Canlı ve kayıtlı puan 9 / 9 adayda aynı kovayı verdi. En parlak darbe (S/N 108) önceden BİLİNMİYOR çıkıyordu (model bu kadar parlağını eğitimde görmemişti); 26. dalda **asimetrik yabancılık** eklendi: "daha çok kanalda görünme" yönündeki fazlalık yabancılık sayılmıyor, aday "eğitim sınırı aşımı · S/N X" etiketiyle gösteriliyor. Benzetme: 41 °C ateş tuhaf bir hastalık değil, aynı ateşin şiddetlisidir. Halkaya ya da tablo satırına tıklayınca **aday kartı** açılır: canlı öğrenen puanı, kayıtlı ağ puanı ve ayırıcı tanı, yoksa "kayıtlı tanı yok" (`/api/kayitli`). Klavye: ← → parçalar arasında gezinir; tablo satırları Tab + Enter ile seçilir. Hazır bölge düğmeleri (en parlak darbe, katalog dışı adaylar, dosya sonu). `arayuz/canli.py`, `arayuz/veri.py` |
| FRB adayları | Derin ağın kabul ettiği adaylar. Süzme (gün, yalnız katalog dışı) ve sıralama (yan bant q, ağ puanı, zaman) yapılabilir. Bir satıra tıklayınca ağın gördüğü iki resim açılır: frekans–zaman ve DM–zaman (röntgen); altında ayırıcı tanı (hangi testler hangi sırayla seçildi, olasılıklar). |
| Parçacık (canlı) | Çekirdeği CERN verisinde çalıştırır (~1 s): önce kütle spektrumu, sonra zemin, sonra tümsekler çıkarılış sırasıyla tek tek eklenir (animasyon); tabloda her birinin imza olasılığı ve BİLİNMİYOR payı |
| Nasıl okunur | Kısa açıklamalar |

Arayüz yeni analiz yapmaz ve eşik değiştirmez. Canlı tarama, taramadaki zinciri (seyreltme, normalleştirme, SVD prizma, aday arama) aynen çalıştırıp yalnız gösterir; sonuç dosyalarına yazmaz. Parçacık sekmesi çekirdeği kayıtlı eşikle yeniden çalıştırır.

**Benzetme:** Canlı tarama, röntgen cihazının ekranı gibi: film banttan geçerken her kare anında görünür, doktor (sistem) şüpheli noktayı halkayla işaretler.

## Keşif stüdyosu (27. dal) — `arayuz/studyo.py`, `arayuz/studyo.html`

**Tek cümle:** Kullanıcı bir veri seçer ya da yükler; sistem verinin ne olduğuna kanıtla karar verir, kataloğunu bulur, taramayı pencereler hâlinde canlı gösterir, bulguları "anomali" ve "katalogla eşleşen" diye ayırır ve her bulgunun nedenini matematiğiyle açıklar.

**Benzetme:** Hastaneye gelen bir numune: önce etiketi okunur (ne olduğu), sonra hasta dosyası açılır (katalog), tahliller sırayla yapılır (pencereler), sonuçlar "bilinen hastalık" ve "açıklanamayan bulgu" diye ayrılır, en sonda doktor her kararın gerekçesini yazar.

**Başlatma:** `python arayuz/sunucu.py`, sonra tarayıcıda `http://127.0.0.1:8765/studyo` (eski panelde "Keşif stüdyosu ↗").

| Sayfa | Ne yapar |
|---|---|
| Veri girişi | Kütüphane (`data/` altındaki `.fil` ve `.csv`) ya da yükleme (en çok 4 GiB; `data/yuklenen/` altına YENİ dosya olarak yazılır, hiçbir dosyanın üstüne yazılmaz). Sistemin kararı: başlık, kanıtlar (biçim, geometri, arka uç, **gök konumu**, tarih, katalog) ve güven. Ör. başlıktaki konum FRB 20121102A'ya 0.05′ → "FRB 20121102A — tekrarlayan hızlı radyo patlaması". Tanınmayan biçim için "Tanınmayan veri" der ve taramaz. |
| Tarama | Üstte yatay şerit: sistemin koyduğu başlık, dört aşama (veri tanındı → katalog → algoritma → anomali araması), ilerleme ve sayaçlar. Ortada pencereler sırayla akar (radyo: 8 s'lik pencerelerin ham / temiz / DM–zaman görüntüleri; parçacık: kütle pencereleri). Sağda parametreler: başlangıç, pencere sayısı, S/N eşiği, DM aralığı, temizleme, öğrenen puanlayıcı, asimetrik yabancılık, sıfır dünya kopyası, renk ölçeği; parçacıkta z eşiği ve pencere sayısı. Kalibre değerden farklı her parametre sarı görünür ve taramada uyarı yazılır. |
| Bulgular | Bulgu haritası (radyo: zaman × DM; parçacık: kütle × z) ve kartlar: **Anomaliler** (katalog dışı; öğrenen puanlayıcıya göre aday ya da puansız aday), **Katalogla eşleşenler** ayrı; bilinmeyenler ve olası yanlış alarmlar katlanmış bölümde. |
| Açıklama | Seçilen bulgunun gerekçesi, sistem hesapları **yeniden yapar**: tespit (S/N formülü), dağılma gecikmesi (aktif banttan), kimlik, katalog, öğrenen puanlayıcı (12 özelliğin anlamı, değeri, gerçek/yanlış merkezlerine göre konumu ve Mahalanobis uzaklığına katkısı; P, T, U, eşik, kova kuralı), kayıtlı derin ağ puanı ve ayırıcı tanı, kalibrasyon. Parçacıkta değişmez kütle, z ve PDG karşılaştırması. Formüller KaTeX ile (internet yoksa düz metin). |

Uyarılar: öğrenen puanlayıcı yalnız FRB 20121102A'nın iki Arecibo gününde eğitildi; başka veride puan verilmez ve bu açıkça yazılır. Katalog dışı adaylar doğrulanmış keşif değildir.

## Yeni teleskopta sınama (28. dal) — `gercek/lovell.py`, `gercek/lovell_deney.py`

**Tek cümle:** Sistemi hiç ayarlamadan, başka bir teleskobun (Lovell) aynı kaynaktan kaydettiği verilere uygulayıp, başka bir ekibin bulduğu darbeleri ne kadar geri bulduğunu ölçtük.

**Benzetme:** Bir dedektifi hiç görmediği bir şehre gönderip, oradaki polisin zaten çözdüğü dosyaları ona vermek: önceden "en az şu kadarını çözmeli" diye çıta konur, sonra bakılır.

Sonuç: 24 darbenin 13'ü bulundu (çıta 0.31, geçti); kaçanların çoğu eşiğin hemen altında. Arşiv açılmadan listelenir, dosyalar sabit adlarla açılır (güvenilmeyen veri).

## Bilinmeyen dedektörü (30. dal) — `cekirdek/bilinmeyen.py`

**Tek cümle:** "Normal"i yalnız sıfır dünyalardan öğrenen bir model, yeni bir pencereyi kendi "normal sözlüğüyle" yeniden çizmeye çalışır; çizemediği en tuhaf küçük bölge büyükse, ne olduğunu bilmeden "bu normal değil" der (kalibre p ve yanlış alarm hızıyla).

**Benzetme (kullanıcının):** Doğal katil hücre: belirli bir virüs aramaz, "bu bedene aidim" etiketi bozuk hücreyi yakalar.

Aşama 1 sonucu: pencereye giren yeni türleri yakalıyor (trombon 39/40), ama FRB'ye göre kesilmiş görüntülere girmeyen uzun ve ters sinyalleri göremiyor; bu yüzden "bilinmeyeni yakalar" iddiası henüz yazılmıyor. Aşama 2'de türden bağımsız, çok ölçekli temsil.

## NADİR Keşif Motoru (31. dal) — `arayuz/motor.html`, `arayuz/motor.py`

**Tek cümle:** Ana sayfa (`http://127.0.0.1:8765/`) artık tek sayfalık bir deney motoru; aşağı kaydırarak altı adımda ilerlenir: veri yükleme → motorun veri türü kararı (değiştirilebilir) → katalog seçimi → parametreler → canlı test → sonuçlar.

**Slogan:** "Her sinyal, bildiklerimiz ile kalıntının toplamıdır. Keşif, kalıntıda başlar." (çekirdeğin korunum ilkesi: özgün = bilinen bileşenler + kalıntı)

| Adım | Ne olur |
|---|---|
| 01 Veri | Sürükle-bırak yükleme (boyut sınırı yok; yalnız disk boş yeri denetlenir; özgün dosya değişmez) ya da sunucudaki kütüphaneden seçim. |
| 02 Tanıma | Dosya adı, boyut, biçim ve motorun belirlediği tür; kararın kanıtları (biçim, geometri, arka uç, gök konumu, tarih, katalog). "Veri türünüz bu değil mi?" → RF ya da kuark/parçacık modülü elle seçilir; dosya o modülle okunamıyorsa açıklamalı uyarı. Onaylanınca sayfa kendiliğinden aşağı kayar. |
| 03 Katalog | Kayıtlı kataloglar (Aggarwal 2021, Rajwade 2020 Lovell, PDG, "katalog yok") ve `data/kataloglar/*.csv` (+ aynı adlı `.json`: ad, modül). Bu veriye uyanlar işaretli, kayıt sayısıyla. |
| 04 Parametreler | Basit (başlangıç, süre, duyarlılık düşük/orta-kalibre/yüksek) ya da gelişmiş (tüm parametreler; kalibre dışı olanlar sarı). |
| 05 Canlı test | Geniş ekranda okunan pencere (ham, temizlenmiş, DM–zaman); bulunan darbeler dörtgen (frekans–zaman) ve yuvarlak (DM–zaman) ile, katalog kayıtları üçgenle işaretli; okunan %, geçen süre, hız (gerçek zamanın katı), MB/s, kalan süre; zamanla büyüyen saçılım ve birikimli grafik; canlı katalog eşleşme akışı ("t = … saptandı → katalogda B121 ile uyuştu, Δt = 1 ms"). |
| 06 Sonuçlar | Sayılar; yeni anomaliler/keşif adayları kart olarak (kaydedilen işaretli görüntüyle) ve her biri için ek testler: DM eğrisi, alt bant, sıfır dünya, "Neden?" (matematiksel açıklama); katalogla eşleşenler tablosu; katalogda olup bulunamayanlar; tüm bulgu görüntüleri `data/kosular/<koşu>/bulgular/` klasöründe, ZIP olarak indirilebilir. |

Önceki panel `/eski`, stüdyo `/studyo` adresinde duruyor.



## 33. dal — Bilinmeyen dedektörü yeni teleskopta (Lovell)

**Tek cümle:** Arecibo'da "ters süpürmeyi yakalıyor" diye gördüğümüz şeyi, kuralları önceden yazıp başka bir teleskobun verisinde sınadık.

- Pencereler: `gercek/pencere_lovell.py`; Colab GPU hızlandırması `gercek/hizli_pencere.py` (aynı hesap, farklı sıra;
  hücre `colab/lovell_gpu_tek_hucre.py`). Puanlar: `colab/bilinmeyen_lovell_tek_hucre.py`. Analiz:
  `gercek/bilinmeyen_lovell_analiz.py`.
- Sonuç (`docs/sonuclar/bilinmeyen_lovell.md`): kalibrasyon ve ters süpürme tuttu; genel "bilinmeyeni yakalar" tutmadı.
  Ters süpürmeyi yakalamasının nedeni büyük ölçüde negatif DM'leri de taraması.


## 35. dal — Tek hat (B1): NADİR artık çekirdek döngüsünü kullanıyor

**Tek cümle:** Arayüzün her 8 saniyelik parçası, sistemin kalbi olan çekirdek döngüsünden geçiyor: zemin ve her aday birer "bileşen" olarak ayrılıyor, her adımda "ham = bileşenler + kalıntı" denetleniyor ve her aday bir kovaya giriyor.

- **Benzetme:** eskiden arayüz kendi kestirme yolunu kullanıyordu; şimdi her parça, gümrükten (korunum denetimi) ve sınıflandırma masasından (imzalar + BİLİNMİYOR yarışı) geçiyor.
- Dosya: `moduller/rf/parca_cekirdek.py` (ayrıştırıcılar `SvdZemin`, `AdayDarbe`; modül `RFParcaModulu`); bağlantı `arayuz/canli.py`.
- Doğrulama: adaylar eski yolla birebir aynı (sentetik test + Lovell 7 parça); korunum her parçada tuttu.
- Sınır: imza puanlayıcısı şimdilik kural tabanlı (her aday "FRB tek darbe", BİLİNMİYOR 0). Gerçek yarışı B2 (öğrenen puanlayıcı + bilinmeyen dedektörü) getirecek.


## 36. dal — Bulgu kartı (B2): ayırıcı tanı çekirdeğin puanlayıcısı

**Tek cümle:** Her aday için "gerçek darbe mi, parazit mi, işlem kalıntısı mı, gürültü mü, yoksa BİLİNMİYOR mu?" sorusu, sınanmış olabilirliklerle (Bayes) yanıtlanıyor ve aday bu yanıta göre kovaya giriyor.

- **Benzetme:** doktorun ayırıcı tanısı: birkaç ucuz testle (DM kaynağınkine uyuyor mu, DM 0'da da parlak mı, tek kanalda mı, dosya sınırında mı) olasılıklar güncellenir; "bilmiyorum" seçeneği her zaman masada.
- Dosyalar: `moduller/rf/tani.py` (puanlayıcı), `moduller/rf/tani_olabilirlik.json` (donmuş Arecibo tablosu; üretici `araclar/tani_tablosu.py`), bağlantı `moduller/rf/parca_cekirdek.py`, `arayuz/canli.py`, kart `arayuz/motor.html`.
- Sonuç: Arecibo'da 5/5 katalog darbesi "gerçek darbe" (kalibrasyon verisi). Lovell'de gerçek darbe "parazit" teşhisi aldı: tablo bu alete aktarılmıyor; kartta uyarı var. Sıradaki: Lovell için ön kayıtlı kalibrasyon.


## 37. dal — Tanının Lovell kalibrasyonu

**Tek cümle:** Ayırıcı tanının mantığı aynı kaldı; yalnız "her test sonucu hangi hipotezde ne sıklıkla görülür" tablosu Lovell'in kendi gerçek darbelerinden ve sıfır dünyalarından yeniden öğrenildi.

- **Benzetme:** aynı doktor, farklı hastane: testler aynı, ama o hastanenin cihazının "normal değer aralığı" yerel olarak ayarlanır.
- Dosyalar: `gercek/lovell_tani.py`, tablo `moduller/rf/tani_olabilirlik_lovell.json`; NADİR Lovell dosyalarında bu tabloyu seçer (`arayuz/motor.py`).
- Sonuç (`docs/sonuclar/lovell_tani.md`): gerçek darbeler 25/25 "gerçek", sıfır dünya adaylarının %16.5'i "gerçek" (eşik %20); dm0 testi kör değil.


## 38. dal — Sağlamlık (B4)

**Tek cümle:** Makaledeki her sayının nereden geldiği ve nasıl yeniden üretileceği yazıldı; tüm testler geçiyor; hızlı SVD yolu MATLAB'da bağımsız olarak doğrulandı.

- `araclar/sayi_denetimi.py`: ana sayıları kayıtlı çıktılardan okuyup belgelerle karşılaştırır (40. daldan sonra 10/10).
- `docs/yeniden-uretim.md`: her sonuç için komut, çıktı, yer ve süre.
- `matlab/gram_svd_dogrulama.m` (+ `araclar/gram_matlab_icin.py`): Gram yolu = tam SVD = Python (fark ~1e-14).
- Tam test takımı: 514/514.

## 40. dal — Öğrenen ağ yeni teleskopta (Lovell) — `gercek/lovell_ag.py`, `colab/ag_lovell_tek_hucre.py`, `gercek/lovell_ag_analiz.py`

**Tek cümle:** Arecibo'da eğitilen resim ağı, ağırlıkları hiç değiştirilmeden Lovell'de kullanıldı ve 24 katalog darbesinin
24'ünü buldu (S/N kuralı 19/24); ama yanlış alarm hızı dünyadan dünyaya tutarlı değil.

- Benzetme: bir dilde okumayı öğrenmiş birine başka yazı tipinde kitap vermek — harfler aynı, okumaya devam ediyor.
- 800 kanal 64 satıra gruplanır (`goruntu_genel`); 64 kanalda eski resimle birebir.
- (B) Lovell'de baştan eğitim başarısız (8/24): veri az, ağ yapay eklemelere aşırı uyuyor.
- Sonuç: `docs/sonuclar/lovell_ag.md`.

## Makale şekilleri — `makale_sekil/`

**Tek cümle:** Makalenin altı şekli, kayıtlı sonuç dosyalarından tek komutla (`python makale_sekil/hepsi.py`) yeniden
çiziliyor; hiçbir sayı elle girilmiyor (Arecibo'nun 80'i ve yan bandın 1.57'si gibi yalnız JSON'da olmayan iki sayı belgeden).

- `stil.py`: ortak biçim (180 mm, 300 dpi, PDF + PNG), renkler (mavi = bu çalışma, turuncu = karşılaştırma, gri = diğerleri),
  Wilson ve Poisson aralıkları.
- `sekil_1.py` … `sekil_6.py`: mimari, sıfır dünyalar, Arecibo, Lovell, bilinmeyen dedektörü, CMS.
- Çıktı: `docs/makale/sekiller/`. Şekil açıklamaları: `docs/makale/motor_taslak_v2.md` → "Figure legends".

## 41. dal — Kendini kalibre eden sıfır dünyalar (bilim döngüsü, alt proje 1) — `cekirdek/kalibrasyon_denetci.py`, `moduller/rf/sifir_aileleri.py`, `gercek/oz_kalibrasyon.py`

**Tek cümle:** Sistem artık yanılma payını ölçtüğü "sahte dünyaları" her koşuda kendisi sınıyor; bozuk olanı siliyor,
birbirini tutmayanlarda tek sayı yerine aralık söylüyor, hiçbiri güvenilir değilse "kalibrasyon yok" deyip terfiyi kapatıyor.

- Benzetme: üç farklı terazide tartmak. Biri bozuksa atılır; ikisi farklı gösteriyorsa "şu ile şu arası" denir.
- Aileler: C (kanal blokları karıştırılır), R (zaman ters çevrilir; frekans çevirmeyle birlikte yasak — darbeyi geri getirir).
- Sınamalar: (a) eklenen darbe sızıyor mu, (b) parazit davranışı korunuyor mu, (c) iki dünya kümesi tutarlı mı.
- Sertifika: durum (gecerli / aralikli / yok), eşik, hız aralığı, silinen aileler ve gerekçeleri, uyarılar.
- Kova: sertifika "yok" ise hiçbir aday K1/K2'ye terfi edemez (`moduller/rf/parca_cekirdek.kova_kisitla`).
- Sonuç: `docs/sonuclar/oz_kalibrasyon.md` (S2 tuttu: Lovell'deki sorunu sistem kendisi yakaladı).

## 42. dal — Kalıntı muayenesi (bilim döngüsü, alt proje 2) — `cekirdek/kalinti_muayene.py`, `moduller/rf/kalinti_karo.py`, `gercek/kalinti_muayene.py`

**Tek cümle:** Bilinen her şey çıkarıldıktan sonra geriye kalanı ("?") zaman × alt bant karolarına bölüp iki harita
çıkarır: "burada olay var mı?" ve "bu aletin olağan hâlinden farklı mı?". Seçilen bölgelere dört dönüşümle (zaman tersi,
frekans çevirme, kanal karıştırma, zaman karıştırma) bakıp parmak izi çıkarır ve hipotezlere olasılık verir.

- Benzetme: doktor muayenesi. Harita "nerede ağrı var" der; dönüşümler tahlillerdir; teşhis "büyük ihtimalle şu" der, ve
  "bilmiyorum" seçeneği her zaman masadadır.
- Olay haritası: karonun kendi alt bandındaki diğer karolara göre sağlam z'si. Hasta haritası: 40 sahte dünyaya göre p.
- Genel test: en küçük karo p'si, sahte dünyaların kendi en küçük p'leriyle karşılaştırılır (tek p, yanlış alarm denetimli).
- Teşhis olasılıkları eklemelerden sayılır, eğitim yok (`cekirdek.hipotez.AyiriciTani`).
- Sonuç (`docs/sonuclar/kalinti_muayenesi.md`): haritalar kalibre ve güçlü (M1 tuttu, gökyüzü türleri 0.72), ama teşhis
  zayıf (M3 0.20, tutmadı). Dar bant parazitin bölgesi 0.70 oranında bulundu (M2 tutmadı).

## 43. dal — Periyodiklik ayrıştırıcısı ve Z ailesi (bilim döngüsü, alt proje 3) — `moduller/rf/periyodiklik.py`, `moduller/rf/sifir_aileleri.py` (`zaman_blok`), `gercek/periyodiklik.py`

**Tek cümle:** Veriyi aday periyotlarda üst üste katlayıp (FFA) tekrarlayan darbeyi arar; "bu kadar güçlü bir katlama
şansla olur mu?" sorusunu, darbeler arası düzeni bozan sahte dünyalarla (Z: zaman bloklarını karıştırma) cevaplar.

- Benzetme: bir şarkıda ritmi bulmak. Kayıt ölçü ölçü üst üste konursa vuruşlar birikir; ölçüler karıştırılırsa ritim
  kaybolur ama tek tek sesler kalır.
- Ayrıştırma: x = taban + periyodik + kalan (korunum tam). "Tek parlak darbe" ve BİLİNMİYOR her zaman yarışır.
- Sonuç (`docs/sonuclar/periyodiklik.md`): 1 s altında güçlü, FFT'den ve analitik eşikten çok iyi; ama Z ailesi kırmızı
  gürültüyü bozduğu için kalibrasyon ve uzun periyot tutmadı. Lovell'de Crab yerine 50 Hz şebeke harmoniklerini buldu.
  43b (Z hazırlanmış seride, DM 0 periyodik parazit adayı): 2 s altında güç 0.9–1.0, alet korunumu düzeldi, ama yanlış
  alarm 0.175 (iyimser). Durum: **kalibre değil**, periyodik adaylar terfi edemez.

## 44. dal — Fikir motoru (A5; bilim döngüsü, alt proje 4) — `cekirdek/fikir.py`, `moduller/rf/sablonlar.py`, `gercek/fikir_motoru.py`

**Tek cümle:** Açıklanamayan bir bölge için fikir üretir; ama fikir bir cümle değil, çalıştırılabilir bir şablondur
(dağılmış süpürme, doğrusal kayma, darbe dizisi, dar bant) ve kabul edilmesi için sahte dünyalarda şansla aynı kazancı
bulamaması gerekir.

- Benzetme: dedektifin şüphelisi. Her şüphe bir deneyle sınanır; masum olduğu bilinen kalabalıkta (sahte dünyalar) aynı
  "kanıt" sık çıkıyorsa şüphe düşer.
- Fikir kaynakları tek arayüzden gelir: kural motoru (bağlı değil); açık model ve Claude API için JSON dışa aktar / içe al.
- Aletle ayırt edilemeyen fikirler silinmez, "sınanamaz" olur.
- Sonuç (`docs/sonuclar/fikir_motoru.md`): sahte keşif 0.04, korunum tam. Bütün şablonlar sınanınca tanımadığı türleri
  doğru parametrelerle 77/80 buldu (betimleyici). Ama kural motorunun önerileri rastgeleden iyi değil (tahlil bulguları zayıf).
- 44c (`bolge_isi_44c`, `bos_dunyalar_80`, yerel koşucu `araclar/yerel_44c.py`): kural motoru yok; dört şablonun hepsi 80
  sahte dünyada, eşik α/4. Yeni tohumlarla dört kapının dördü tuttu: sahte keşif 0.04, tanımadığı türlerde doğru şablon 0.95,
  parazitte kabul 0.025, korunum tam. Yani motorun "bütçesiz" biçimi kapı olarak geçerli; önceliklendirme (44b) ayrı iş.

## 44b. dal — Fikir kaynakları ve önceliklendirme — `gercek/fikir_motoru.py` (`bolge_isi_44b`, `secim_kazanc`, `butceli_karar`, `dil_istegi`), `moduller/rf/metin_ozet.py`, `colab/dil_modeli_44b_tek_hucre.py`

**Tek cümle:** Yalnız iki şablonu sınayacak bütçe varken hangi fikir kaynağının doğru şablonu ilk ikiye koyduğunu ölçer:
rastgele, kural motoru, ham kazanç sırası ve açık bir dil modeli (Qwen2.5-7B, Colab).

- Benzetme: dört şüpheliden yalnız ikisini sorguya alabilen dedektif; kime önce bakacağını kim daha iyi söylüyor?
- Dil modeli türü bilmez; bölgenin kaba metin haritasını ve dört uydurmanın kazancını görür. Önerisi bir hipotezdir; kabul
  yalnız motor kapısından (80 sahte dünya, α/2) gelir.
- Sonuç (`docs/sonuclar/fikir_motoru.md`): 6 kapının 6'sı tuttu. Kazanç sırası 0.99, dil modeli 0.96, rastgele 0.50,
  kural motoru 0.56 doğru. Dil modeli 190 cevabın hepsini geçerli biçimde verdi; seçimi kazanç sırasıyla yalnız %46 aynı
  kümeydi, yani sırayı kopyalamadı ama ondan iyi de değildi. Önceliklendirmede asıl işi ham kazanç görüyor.

## 45. dal — Katalog bağlama ve tür profili (A8, A0; bilim döngüsü, alt proje 5) — `cekirdek/katalog_bag.py`, `cekirdek/tur_profili.py`, `moduller/rf/denetim.py`, `moduller/parcacik/denetim.py`, `gercek/katalog_profil.py`

**Tek cümle:** Adayları kataloglara köken kaydıyla bağlar (eşleşme / uyuşmazlık / yeni / kaçırılan / çelişkili) ve
verinin üst bilgisini veriyle sınayarak "doğrulanmış" ya da "çelişkili" diye etiketler.

- Benzetme: nüfus kaydı. Kimlikteki bilgi (üst veri) kişinin kendisiyle (veri) karşılaştırılır; tutarsa onaylanır, tutmazsa
  işaretlenir. Kayıt defterinde de hangi defterden, hangi baskıdan bakıldığı yazılır (köken).
- Rastlantı eşleşmesi ölçülür: adaylar zamanda kaydırılınca katalogla kaç tane "şans eseri" eşleşiyor?
- .fil dosyasında kanal sayısı bağımsız olarak bayt akışını katlayarak denetlenir (bant geçiren şekli yalnız doğru periyotta
  belirir).
- Sonuç (`docs/sonuclar/katalog_profil.md`): 7 kapıdan 6'sı tuttu. Yeni bağlama eski kodlarla birebir aynı; çelişkiler
  %100 yakalandı; tanınmayan veri tahmin edilmedi. Tutmayan: ham aday listelerinde katalog eşleşmelerinin ≈ %5'i şans
  eseri (eşik 0.05, ölçülen 0.051); SVD yöntemlerinde %1'in altında. Bundan sonra her bağlamada bu oran raporlanır.

## 46a. dal — Kovalarda yanlış bulgu denetimi (A9; bilim döngüsü, alt proje 6) — `cekirdek/kova_fdr.py`, `araclar/p46a_degerlendir.py`

**Tek cümle:** Bir koşudaki tüm bölgelerin sahte-dünya kazançlarını kendi ölçeklerine normalleyip havuzlar; böylece p değeri
inceleşir ve koşu genelinde yanlış bulgu oranı (BH, q = 0.10) denetlenir. Her bölge bir kovaya düşer: K1 kitaplıktaki
imza, K2 başka şablon, K3 yalnız yerel kabul, K4 açıklanamayan.

- Benzetme: tek sınıfın notuyla değil, bütün okulun not dağılımıyla karar vermek; tek sınıfta "en iyi %1" seçilemez,
  okulda seçilebilir.
- Sonuç (`docs/sonuclar/kovalar_terfi.md`): 4 kapının 4'ü tuttu. Sıfır veride yanlış bulgu 0; güç 0.87; doğru şablon 0.99.
  Havuzlamadan (bölge başına p ile) güç 0 — havuzlamanın neden gerektiğini gösteriyor.

## 46b. dal — Bilinmeyenden imzaya terfi (A10; alt proje 6) — `moduller/rf/iz.py`, `cekirdek/terfi.py`, `gercek/terfi.py`, `moduller/rf/sablonlar.py` (T5)

**Tek cümle:** Kitaplığın açıklayamadığı (K4) sinyallerin serbest izini (kanal başına varış zamanı) çıkarır; bağımsız
gözlemlerde aynı biçim ≥ 5 kez tekrarlıyorsa yeni şablon önerir (insan onayı ister), önerilen şablonu ayrı veride sınar.

- Benzetme: tanınmayan bir kuş sesi beş ayrı ormanda aynı melodiyle duyulursa rehbere yeni bir tür eklemeyi önermek.
- Eşikler (iz puanı s0, biçim uzaklığı d0) yalnız sinyalsiz gözlemlerle kalibre edilir.
- Sonuç (`docs/sonuclar/kovalar_terfi.md`): 5 kapının 4'ü tuttu. Sıfır veride öneri 0; deney türünden (gülümseme) tek ve
  saf bir öneri (26/26); eski kararlar bozulmadı. Tutmayan: yeni şablon ayrı veride gülümsemelerin %75'ini yakaladı (hedef
  %80).

## 47a. dal — Çok dönemli değişim: "vardı, şimdi yok" (alt proje 7) — `cekirdek/zaman_degisim.py`, `moduller/rf/donem.py`, `gercek/zaman_degisim.py`, `matlab/zaman_degisim_capraz.m`

**Tek cümle:** Aynı aletin farklı günlerdeki gözlemlerinde her nesnenin (frekans alt bandı) seviyesini dönem dönem çıkarır,
günden güne doğal dalgalanmayı ayırır, en güçlü "öncesi/sonrası" farkını dönem sırası karıştırılmış dünyalarla sınar ve
değişimin biçimini söyler (kayboldu, belirdi, seviye, geçici, sürüklenme ya da bilinmiyor).

- Benzetme: bir sokağın yıllık fotoğrafları. Ağaç her yıl biraz farklı görünür (doğal saçılma); bir yıl kesilmişse
  (basamak) bu fark edilir. Fotoğrafların sırası karıştırılınca da aynı "fark" çıkıyorsa, kesilme yoktur.
- Sonuç (`docs/sonuclar/zaman_degisim.md`): 6 kapıdan 4'ü tuttu. Saptama iyi (yanlış alarm ölçüte uygun, güç 0.89).
  Tutmayan: biçim doğruluğu 0.55 (çoğunlukla "bilinmiyor" diyor) ve gerçek Lovell verisinde enjeksiyon gücü düşük.
  Lovell'de 84 sınamada değişim yok; ama başlıkta bir alet değişimi görüldü: 57636'dan sonra 128 kanal kayıtlarda yok.

## 47c. dal — Işık eğrisinde çok dönemli değişim (alt proje 7, yeni veri türü) — `moduller/isik/donem.py`, `gercek/isik_egrisi.py`, `matlab/isik_capraz.m`

**Tek cümle:** 47a'nın alana bağımsız çekirdeğini değiştirmeden Kepler ışık eğrisine uygular: her çeyrek bir dönemdir,
ölçü "sönüm doluluğu"dur (yıldızın kendi gürültüsüne göre 5σ'dan derin düşüşlerin oranı).

- Benzetme: bir lambanın her ay kaç dakika söndüğünü saymak. Ama kısa ve derin bir kararma, uzun ve hafif bir titremeden
  daha az dakika tutar.
- Yıldız her çeyrek başka bir CCD modülüne düştüğü için mutlak parlaklık karşılaştırılmaz; ölçü her çeyreğin kendi gürültüsüne
  göredir.
- Sonuç (`docs/sonuclar/zaman_degisim.md`): 4 kapının 2'si tuttu (korunum, merkez kontrolü; ikincisi bilgisiz). Bilinen derin
  sönümleri sıralamada öne çıkarmadı ve değişim testi reddetmedi (p 0.39). Neden: çekirdek kalıcı değişim arıyor, olaylar tek
  çeyreklik. Sıradaki fikir: tek dönemlik olay istatistiği.

## 47b. dal — Breakthrough Listen ON/OFF dizisi (alt proje 7, yeni alet) — `moduller/bl/okuyucu.py`, `moduller/bl/cadence.py`, `gercek/bl_cadence.py`, `matlab/bl_capraz.m`

**Tek cümle:** Teleskop hedefe (ON) ve başka yerlere (OFF) sırayla bakar. Motor, frekans bantlarında "yalnız ON'da var"
desenini 47a'nın ağırlıklı karşılaştırmasıyla ve 46a'nın havuzlanmış p'siyle arar.

- Benzetme: bir sesin odadaki radyodan mı yoksa evin her yerinden mi geldiğini anlamak için radyonun yanına gidip gelmek.
  Ses yalnız radyonun yanındayken duyuluyorsa kaynak radyodur.
- Dosyalar sıkıştırılmış HDF5'tir. Yerelde h5py engelli olduğu için çözücü saf Python ile yazıldı; 1 milyon kanalı yaklaşık
  1 saniyede çözüyor.
- Sonuç (`docs/sonuclar/zaman_degisim.md`): 5 kapının 4'ü tuttu. Voyager taşıyıcısı tek başına bulundu (z ≈ 26), başka yanlış
  bulgu yok ve DC alet çizgisi hedefe bağlanmadı. Zayıf enjeksiyonlar bulunamadı (0/100): saçılma kestirimi değişimin
  kendisini de saçılma sayıyor. Aynı zayıflık 47a'da da vardı; sıradaki düzeltme bu.

## 48. dal — Grup içi saçılma (τ²_iç) — `cekirdek/zaman_degisim.py` (`tau2_grup`, `_basamak_coklu_ic`, `sina(tau="ic")`), `moduller/bl/cadence.py` (`etiket_z(tau="ic")`, `iki_asama`)

**Tek cümle:** Dönemler arası doğal saçılmayı, değişimin iki yanının **kendi içinden** ölçer. Böylece değişimin kendisi
"saçılma" sayılıp gizlenmez.

- Benzetme: iki sınıfın not farkına bakarken "notlar ne kadar dağınık?" sorusunu her sınıfın kendi içinde sormak. İki sınıfı
  karıştırıp sorarsan, aradaki fark da dağınıklık gibi görünür ve fark küçülür.
- BL'de ayrıca iki aşamalı havuz var: güçlü sinyalin (Voyager) kendi karışık atamaları sıfır dağılımından çıkarılır.
- Sonuç (`docs/sonuclar/zaman_degisim.md`): 6 kapının 5'i tuttu. BL'de zayıf ton saptaması 0/100'den 100/100'e çıktı,
  Voyager'ın yan bantları bulundu, yanlış alarm artmadı. Tutmayan: Lovell'de seviye basamağı 0.71. Bedel: rastgele yürüyüş
  daha sık "seviye" sanılıyor.

## 49. dal — Tek (ya da iki) dönemlik olay — `cekirdek/olay.py`, `moduller/isik/donem.py` (`ceyrek_sayim`), `gercek/olay_49.py`, `matlab/olay_capraz.m`

**Tek cümle:** Dönem başına "kaç ölçüm eşiğin altında" sayımında, bir ya da iki komşu dönemin diğerlerine göre fazla olup
olmadığını sınar. Diğerlerinin referansı olay dönemleri dışarıda tutularak kestirilir.

- Benzetme: bir sınıfta kopya çeken öğrenciyi bulmak için ortalamayı o öğrenci (ve şüpheli diğerleri) **hariç** hesaplamak.
  Yoksa kopyacı ortalamayı kendi lehine kaydırır.
- Adımlar: (1) beta-binom (dağınıklığı olan binom) momentleri; (2) yinelemeli kırpma, aşırı dönemler referanstan çıkar;
  (3) her tek ve ikili blok için kuyruk p'si; (4) en uç blok O; (5) genel p parametrik önyüklemeyle; (6) olay dönemleri BH ile.
- Sonuç (`docs/sonuclar/zaman_degisim.md`): 8 kapının 7'si tuttu. Kör yıldız KIC 3542116'da bilinen 5 çeyreğin tamamı ve
  yalnızca onlar bulundu. Tutmayan: sıfırda yanlış alarm 0.097 (sınır 0.07). p'ler kalibre değil; neden hipotezi ρ̂'nin
  kırpmadan sonra küçük kalması.
- Ders: MATLAB çapraz denetimi scipy'nin küçük kuyrukta yanlış sonuç verdiğini yakaladı (≈ 10⁻¹¹ tabanı).
- **49b düzeltmesi** (`sina_olay(ref_esik=1e-6)`): sıfır dağılımını üreten simülasyonun referansı yalnız çok uç
  (p < 10⁻⁶) dönemleri atar. Benzetme: kopyacıyı ararken ortalamadan yalnız açıkça kopya çekeni çıkarmak; "biraz yüksek"
  olanları da çıkarırsan sınıf olduğundan uyumlu görünür ve herkes şüpheli olur. Sonuç: 5 kapının 5'i tuttu; yanlış alarm
  0.05'te 0.033, 0.01'de 0.009. Bedel: üç olaylı serilerde güç 0.998 → 0.95.
- **48b ve 48c** (`moduller/rf/donem.py` `niceleme`, `cekirdek/zaman_degisim.py` `perm_sayisi`, `oz_iliski_p`):
  - **48b:** 8 bitlik verinin medyanı tam sayıdır. Bu yüzden seviyenin standart hatası sıfıra düşüyordu; 1 sayımlık
    nicemleme tabanı eklendi.
  - **48c:** seçilen biçimin kalıntıları ardışık olarak ilişkiliyse (rastgele yürüyüş gibi) sonuç "bilinmiyor" olur.
  - Benzetme: bir öğrencinin notlarındaki artışı "bir kerelik sıçrama" diye açıklıyorsan, sıçramadan sonra kalan farklar
    rastgele olmalı. Hâlâ bir düzen gösteriyorlarsa açıklaman eksiktir.
- **43c düzeltmesi** (`cekirdek/birlesik_p.py`): genel p artık veriyi ve 40 sıfır dünyayı tek bir küme olarak, aynı kuralla
  sıralar. Benzetme: bir yarışmada kendi notunu 40 kişiyle, diğerlerinin notunu ise 39 kişiyle karşılaştırırsan, birinci
  olduğunda hep "en iyi" görünürsün. Herkesi aynı listede sıralamak gerekir. Sonuç: periyodiklik yanlış alarmı
  0.175'ten 0.05'e indi (ilk kez kalibre).

## 54. dal — Tür tanıma (2a) — `moduller/kayit.py`, `moduller/isik/modul.py`, `moduller/bl/modul.py`

**Tek cümle:** Bir dosya geldiğinde her modül "bu benim mi?" diye puan verir. En iyi puan yeterince yüksek ve açık ara
öndeyse o modül seçilir, değilse "bilinmiyor" denir ve tahmin yapılmaz.

- Benzetme: bir kargo deposunda her bölüm sorumlusu paketin etiketine bakıp "bu bizim" der. Kimse emin değilse paket
  danışmaya gider; rastgele bir rafa konmaz.
- Sonuç: 2 263 dosyanın hepsi doğru tanındı; 2 188 tuzak dosyanın hiçbiri bir modüle atanmadı.

## 55. dal — Bulgu kartı: tanı, dışlama raporu, bilinmeyen dedektörü — `moduller/rf/bilinmeyen_kart.py`, `moduller/rf/tani.py`, `arayuz/canli.py`

**Tek cümle:** Her aday için kartta üç şey birlikte görünür: doktorun tanısı (hangi açıklama kazandı), dışlama raporu
(öbürleri neden elendi) ve doğal katil hücrenin uyarısı (sıfır dünyalara göre ne kadar alışılmadık, kalibre p ile).

- Benzetme: hastanın dosyasında tanının yanında "neden grip değil, neden zehirlenme değil" gerekçeleri ve kan tahlilinde
  "bu değer 100 kişiden 1'inde görülür" notu.
- Sonuç: üç alet modelinin üçü de hiç görmediği sıfır dünyalarda kalibre (`docs/sonuclar/bulgu_karti.md`).

## 56. dal — Yönetici (triyaj) — `cekirdek/yonetici.py`, `gercek/yonetici_frb.py`

**Tek cümle:** Verinin her 8 saniyelik parçası, sıfır dünyalardaki yanlış alarm yoğunluğuna göre yeşil, sarı ya da kırmızı
alana konur. Saatte 1 yanlış alarm bütçesi sınıflara, eklenen darbelerin en çok yakalandığı biçimde dağıtılır.

- Benzetme (senin triyaj fikrin): acil serviste ateş ve tansiyona bakıp hastayı yeşil, sarı ya da kırmızı alana yönlendirmek.
  Gürültülü dakikalarda temkinli, sakin dakikalarda daha duyarlı olmak.
- Sonuç: aynı yanlış alarm oranında 105 yerine 110 katalog darbesi bulundu; hiçbiri kaybedilmedi (ön kayıtlı üç kapı tuttu).

## 57. dal — Periyodiklik gerçek veride: Kepler gezegenleri — `gercek/periyodiklik_kepler.py`

**Tek cümle:** Kalibre periyodiklik modülü hiç değiştirilmeden, veriyi indirmeden önce listesi çıkarılmış 12 bilinen gezegenin
Kepler ışık eğrilerinde geçiş periyotlarını aradı ve 12'sini de buldu.

- Benzetme: cevap anahtarını önce mühürlü bir zarfa koyup sonra sınava girmek.
- Ders: eski Crab sınaması, teleskobun bakmadığı bir pulsarı arıyordu. Sınamadan önce cevabın gerçekten veride olup olmadığı
  doğrulanmalı.

## 58. dal — Canlı arayüz bağlantısı — `arayuz/motor.py`, `arayuz/motor.html`, `arayuz/studyo.py`

**Tek cümle:** Arayüz artık dosyayı çekirdeğin kayıt defteriyle tanıyor (dört modül). Radyo koşularında her bulgunun
kartında tanı, dışlama raporu ve bilinmeyen dedektörünün p'si görünüyor.

- Benzetme: hastane bilgi ekranının, laboratuvar, radyoloji ve uzman görüşünü tek dosyada göstermesi.
- BL ve Kepler dosyaları tanınır; analizleri uzun sürdüğü için komut satırından koşulur ve arayüz komutu gösterir.
- Not: sunucu `.venv` ortamında çalışır. `pyfive` ve `astropy` oraya da kurulmalıdır (requirements.txt).


## 61. dal — Hakem raporu düzeltmeleri — `docs/makale/motor_taslak_v5.md`, `docs/makale/hakem_yaniti.md`

**Tek cümle:** Makaledeki cümleler projenin kendi kayıtlarından daha iddialıydı; kayıtlarla eşitlendi, sınırlar eklendi ve
depo indirildiği haliyle test edilebilir yapıldı.

- Benzetme: ameliyat raporunu hastanın dosyasıyla satır satır karşılaştırmak; dosyada ne yazıyorsa rapora o girer.
- Yeni kontrol: `araclar/lovell_tstart.py` Lovell dosya başlığındaki başlangıç zamanını okur; katalog hatasındaki ~1 s
  kaymanın kaynağı buydu (başlık, dosya adından 1.000 s sonra).
- İngilizce kapı tablosu: `docs/PREREGISTRATION_GATES.md`. Word üretimi: `araclar/word/` (atıflar numaralı).
- Yapılmayanlar (yeni deney ister): CNN için yan bant sertifikası, Lovell sızıntı sınaması, standart araçlarla karşılaştırma.

## 62. dal (F1) — Evrişimli ağ için sertifika — `gercek/oz_kalibrasyon_cnn.py`

**Tek cümle:** Makalenin manşetindeki ağın yanlış alarm hızı, sıfır dünyalardan çıkan sertifikayla ve DM yan bantlarından
çıkan fiziksel cetvelle karşılaştırıldı; motor, tüm adaylarla ikisinin uyuşmadığını kendisi işaretledi.

- Benzetme: tartıyı hem kendi ayar ağırlığıyla hem de bilinen bir paketle denemek; ikisi farklı çıkarsa tartı uyarı verir.
- Sonuç: sertifika 1.06/sa; cetvel 4.65/sa (2.0–9.2). Kümelenmiş 4 aday çıkınca fark istatistiksel olarak kayboluyor.
- MATLAB: `matlab/cetvel_capraz.m` (girdi `araclar/f1_matlab_icin.py`).

## 63. dal (F6) — Tanıya karşı yalnız-DM taban çizgisi — `gercek/yalniz_dm.py`

**Tek cümle:** Ayırıcı tanının "gerçek" kararı, yalnız "DM doğru aralıkta mı?" sorusuyla aday aday karşılaştırıldı; Lovell'de
ikisi her adayda aynı çıktı.

- Benzetme: uzun bir muayene listesinin, tek bir ateş ölçümünün söylediğinden fazlasını söylemediğini fark etmek.
- Sonuç: tanının bu verilerdeki değeri ayırt etmek değil, hangi açıklamanın neden elendiğini yazmak.
- MATLAB: `matlab/yalniz_dm_capraz.m`.

## 64. dal (F2) — Lovell sıfır dünyalarında sızıntı — `gercek/lovell_sizinti.py`

**Tek cümle:** Lovell verisine darbe ekleyip sonra sıfır dünyaya çevirdik; zayıf darbelerin hiçbiri dünyada iz bırakmadı,
parlaklar bıraktı (bu yüzden parlak adayların çevresi maskelenir).

- Benzetme: elmayı odadan çıkardığımızı sanıp gerçekten çıktığını, gölgesinin kalmadığını kontrol etmek.
- Sonuç: C ve R ailesinde S/N 8–15'te 0/80; sertifikanın "sızıntı ölçülmedi" uyarısı kalktı.
- MATLAB: `matlab/lovell_sizinti_capraz.m`.

## 65. dal (F5) — Olay istatistiği kontrol yıldızlarında — `gercek/kontrol_yildizlari.py`

**Tek cümle:** Olay olmadığı bilinen 20 sessiz yıldızda olay istatistiği yalnız 2'sinde birer çeyrek işaretledi; kör
yıldızdaki beş çeyreklik sonuç bu taban oranının çok üstünde.

- Benzetme: bir alarmı, hırsız girmediği bilinen 20 evde deneyip kaçında boşuna çaldığını saymak.
- Seçim veriye bakmadan katalogdan yapıldı (`araclar/f5_kontrol_sec.py`); indirme `py -I araclar/indir_47bc.py f5`.
- MATLAB: `olay_capraz(fullfile(pwd,'data','matlab_olay_f5'))`.

## 66. dal (C3) — Sıfır dünyaların bağımlılığı — `gercek/blok_yeniden.py`

**Tek cümle:** Sıfır dünyalar aynı verinin yeniden dizilişi olduğu için, kalibrasyon sayımlarını tek tek adaylar yerine
bütün zaman blokları (ya da dosyalar) halinde yeniden örnekledik; Arecibo'daki kalibrasyon bu daha dürüst hesapla da tuttu.

- Benzetme: aynı desteden karılmış 24 eli birbirinden bağımsız 24 deste gibi saymamak.
- Sonuç: manşet hızı aralığı 0.80–1.38'den 0.74–1.45 /sa'e çıktı; Lovell'de uyuşmazlık sürüyor ama kanıt zayıf (11 aday).
- MATLAB: `matlab/blok_capraz.m`.

## 67. dal — Hakem raporunun kalanları — `docs/makale/hakem_yaniti.md`, `colab/agirlik_e4.py`

**Tek cümle:** Makale FRB merkezine çekildi (öteki aletlerin ayrıntısı Ek Bilgi'ye), teşekkür ve beyanlar eklendi, ağ
ağırlıklarını yayımlanabilir yapan Colab betiği hazırlandı.

- Benzetme: tezin ana bölümünü tek soruya odaklayıp yan deneyleri eklere koymak.
- Yapılamayanlar ve gerekçesi yanıt belgesinde: geçmişin açılması (E5), dokunulmamış veri (F3), standart araçlarla karşılaştırma (F4).

## 69. dal — Hakem raporu 2 — `docs/makale/hakem_yaniti_2.md`

**Tek cümle:** İkinci rapordaki metin hataları düzeltildi, yeni deneyler Methods'a yazıldı, katalog denetimi 32 darbenin
hepsine genişletildi ve paketten özel notlar çıkarıldı.

- Benzetme: ikinci kontrolde, düzeltilen raporun yeni eklenen sayfalarının da ana dosyayla tutarlı olduğuna bakmak.
- Yeni: Results'ta Table 1 (yan bant cetveli üç değişke); Methods'ta "Use of AI tools".

## 70. dal — Standart araçlarla karşılaştırma (F4) — `colab/f4_standart.py`, `gercek/f4_standart.py`

**Tek cümle:** Motoru, alanın hazır araçlarıyla (Heimdall ile aday bulma, FETCH ile aday puanlama) aynı Lovell dosyalarında,
aynı sıfır dünyalarda ve aynı yanlış alarm hızında yarıştırdık.

- Benzetme: kendi yaptığın teraziyi, aynı ağırlıklarla piyasadaki teraziyle yan yana tartmak.
- Colab: Heimdall derlenir, dünya dosyaları ham kanal çözünürlüğünde yazılır, FETCH resimleri `your` adımlarıyla (DM–zaman
  adımı GPU'da, aynı algoritma, koşudan önce eşdeğerlik denetimi) üretilir. Kaldığı yerden devam eder (Drive'da işaretler).
- Yerel: `py -I -X utf8 gercek/f4_standart.py degerlendir` → `data/f4/sonuc.json`.
- Sonuç (24 sınama darbesi, saatte 1 yanlış alarm): motor 24, FETCH 17, Heimdall + FETCH 13; standart araçların bulup motorun
  kaçırdığı darbe yok. S1 ve S2 tuttu. Sınır: araçlar Lovell'e uyarlanmadı, motor bu dosyaları daha önce çok kez gördü.
- Ayrıntı: `docs/sonuclar/standart_araclar.md`.

## 71. dal — Hakem raporu 3 — `docs/makale/hakem_yaniti_3.md`

**Tek cümle:** Hakem, yöntemleri aynı sayıda yanlış alarmda karşılaştırınca ağın S/N kuralını ve FETCH'i geçmediğini gösterdi;
bu sonradan yapılan denetim makaleye ek tablo olarak girdi ve F4'ün iki kapısının tutmamazlık edemeyeceği yazıldı.

- Benzetme: iki koşucuyu karşılaştırırken birinin daha uzun ayakkabıyla koştuğunu fark edip aynı ayakkabıyla yeniden ölçmek.
- Betik: `araclar/lovell_esit_yanlis_alarm.py` (hakemin, değiştirilmedi) → Extended Data Table 4.
- Ders: bir kapıyı yazarken sonucu bilinen tarafın kaybedemeyeceği bir ölçüt kurmak, kapıyı bilgisiz yapar.
- Şekil 2c artık Tablo 1'in yan bant cetvelini gösteriyor; Şekil 1'de 177 kapı ve 704 test.

## 72. dal — Standart araçlar, taze dünyalarda eşit yanlış alarm — `gercek/standart_72.py`, `colab/standart_72.py`

**Tek cümle:** Dört yöntemin (ağ, S/N kuralı, FETCH, motorun temizliğinden sonra Heimdall + FETCH) eşiğini hiç kullanılmamış
sıfır dünyalarda (d33–d40) aynı kuralla koyup, öteki taze dünyalarda (d41–d44) denetleyip 24 darbede karşılaştırmak.

- Benzetme: dört koşucuyu, hiçbirinin daha önce koşmadığı yeni bir pistte, aynı ayakkabıyla yarıştırmak.
- Ön kayıt sonuçtan önce GitHub'da açık (İngilizce): `docs/superpowers/specs/2026-11-28-standart-araclar-2-onkayit.md`.
- Yerel: `tara` (motor, 372 iş), `topla` (ağ puanı; `gercek/ag_numpy.py` torch'suz ileri geçiş), `hazirla` (Colab girdisi),
  `degerlendir` (kapılar K1–K4, G1–G3). Colab: temiz 8 bit dosya → Heimdall → FETCH a–k; motor adaylarında FETCH a–k.
- Sonuç (28 Kasım): bulunan / 24 — ağ 19, S/N kuralı 22, FETCH 16, motorun temizliği + Heimdall + FETCH 23. Kalibrasyon
  kapıları K1–K4 tuttu; "ağ daha çok bulur" kapıları G1–G3 tutmadı. Ağın eşiği taze dünyalarda 0.71'den 0.98'e çıktı.
- Ders: Lovell'de motorun asıl katkısı ağ değil, ön uç (temizlik); standart araçlar o temizliğin üstüne konunca en iyisi.
- MATLAB: `py -I -X utf8 gercek/standart_72.py matlab` → `matlab/standart72_capraz.m` — GEÇTİ (fark 1.7e-16). Belge: `docs/sonuclar/standart_araclar.md`.

## 75a. dal — Bütün motor sınavı — `gercek/tam_motor_75.py`

**Tek cümle:** Motorun bütün parçalarını (çekirdek döngüsü, korunum, BİLİNMİYOR yarışı, kovalar, ayırıcı tanı) birlikte,
72. daldaki taze dünyalarda ve aynı eşit yanlış alarm kuralıyla 24 Lovell darbesinde sınamak.

- Benzetme: parçaları tek tek denenmiş bir arabayı ilk kez bütün olarak aynı pistte koşturmak.
- Ön kayıt: `docs/superpowers/specs/2026-12-09-tam-motor-75-onkayit.md`. Tanı tablosu yalnız "on" grubundan (sınama darbeleri girmez).
- Komutlar: `tara` (403 iş, iş başına diske), `topla` (ağ puanı), `degerlendir` (K, C_E, C_EN, G1, G2), `matlab`.
- Sonuç (10 Aralık): korunum 3224 parçada tuttu (2.8e-14); kalibrasyon tuttu; bütün motor 24/24 (G1 tuttu); tanıdan geçen
  ağ 24/24, ağın kaçırdığı 5 darbeyi kurtardı (G2 tuttu, P = 0.031).
- Ders: kazanç tanının kimlik testinden, yani kaynağın bilinen DM'inden geliyor (tanı kararı DM penceresiyle 321/321 aynı).
  Bilinen kaynak izlemede işe yarar; kör aramada bu kazanç yoktur. Belge: `docs/sonuclar/tam_motor.md`.
- MATLAB: `py -I -X utf8 gercek/tam_motor_75.py matlab` → `matlab/tam_motor75_capraz.m` — GEÇTİ (fark 2.2e-16).

## 75b. dal — Kör bütün motor ve ağın ince ayarı — `gercek/kor_motor_75b.py`, `colab/ince_ayar_75b.py`

**Tek cümle:** 75a'daki bütün motoru kaynağın DM'ini bilmeden (tanıdan kimlik testi çıkarılmış) aynı kuralla sınamak ve
ağı motorun kendi temizlediği resimlerle (d25–d32 dünyaları + motor yolundan eklenmiş darbeler) ince ayarlamak.

- Benzetme: aranan kişinin fotoğrafı olmadan kalabalıkta onu bulmaya çalışmak.
- Ön kayıt: `docs/superpowers/specs/2026-12-10-kor-motor-75b-onkayit.md`. Komutlar: `tara` (899 iş), `egitim`, `degerlendir`, `matlab`.
  İnce ayar `colab/ince_ayar_75b.py` (Colab'da ya da bilgisayarda; burada CPU'da 25 saniye).
- Sonuç (10 Aralık): 75a tutarlılığı tuttu (24/24); korunum ve kalibrasyon tuttu. Kör tanı 18/24 (G1 tutmadı); ince ayarlı ağ
  da 18/24 (G2, G3 tutmadı). Tanısız S/N 22/24.
- Ders: kayıp tanıda; kimlik testi olmadan kalan testler darbeyi girişimden ayıramıyor, ağ yalnız tanının bıraktığını sıralıyor.
  Kör aramada tanı süzgeç değil etiket olmalı. Belge: `docs/sonuclar/kor_motor.md`.
- MATLAB: `py -I -X utf8 gercek/kor_motor_75b.py matlab` → `matlab/kor_motor75b_capraz.m` — GEÇTİ (fark 2.2e-16).

## 76. dal — Zincir adım 1: A0 + A1 motor yolunun başında — `gercek/zincir_bas.py`

**Tek cümle:** Dosya motora girmeden önce tanınır, başlığı veriyle denetlenir, okuyucunun geometrisi başlıkla
karşılaştırılır ve orijinalin SHA-256 kilidi işten önce ve sonra alınır. Tanınmayan ya da çelişkili dosya işlenmez.

- Benzetme: hastaneye giren hastanın önce kimliğine bakılır, dosyasındaki bilgiler kendisiyle karşılaştırılır. Tutmazsa
  ameliyathaneye alınmaz.
- Ön kayıt: `docs/superpowers/specs/2026-12-10-zincir-a0-onkayit.md`. Aşama tablosundaki eski "yazılmadı" satırları bu
  dalda düzeltildi: A2, A5, A7, A8 ve A10 ayrı dallarda yazılmıştı. Eksik olan, hepsinin tek bir yolda bağlanmasıydı.
- Sonuç (10 Aralık): 5/5 kapı tuttu.
  - 31/31 dosya tanındı, çelişkisiz çıktı ve orijinallerine dokunulmadı.
  - Adaylar 75a ile birebir aynı.
  - 3/3 tuzak reddedildi. Bozuk kanal sayısında denetim doğru değeri (800) veriden buldu.
- Belge: `docs/sonuclar/zincir_bas.md`.
- MATLAB: `matlab/zincir76_capraz.m` — GEÇTİ (bağıl fark 2.3e-11).

## 77. dal — Zincir adım 2: A8 kaynak bağlama — `moduller/rf/kaynaklar.py`, `gercek/zincir_a8.py`

**Tek cümle:** Başlıktaki gökyüzü konumu bilinen kaynaklar tablosuna bağlanır. Bağlanan kaynağın DM penceresi başka
teleskobun darbe kataloğundan ve motorun kendi DM ölçüm hatasından hesaplanır. Böylece 75a'da elle verilen bilgi
zincirden gelir.

- Benzetme: hastanın adresine bakıp aile hekiminin dosyasını çekmek. Dosya yoksa tahmin yürütülmez, muayene sıfırdan yapılır.
- Sonuç (11 Aralık gecesi): 4/4 kapı tuttu.
  - 31/31 dosya bağlandı; tuzak bağlanmadı.
  - Pencere 550.1–582.1 (elle verilen 540–600'den dar); darbeler yine 24/24.
- Belge: `docs/sonuclar/zincir_a8.md`. MATLAB: `matlab/zincir77_capraz.m` — GEÇTİ.

## 78. dal — Zincir adım 3: A2 yönetici motor yolunda — `gercek/zincir_a2.py`

**Tek cümle:** 56. dalın triyaj yöneticisi değiştirilmeden Lovell zincirine bağlandı. 8 saniyelik bloklar sıfır dünyalardaki
aday yoğunluğuna göre yeşil, sarı ya da kırmızı oluyor. Saatte 1 yanlış alarm bütçesi sınıflara, eklenen darbeleri en çok
yakalayacak biçimde dağıtılıyor.

- Benzetme: acil serviste sakin saatte daha dikkatli bakmak, kalabalık saatte temkinli olmak.
- Sonuç (11 Aralık gecesi): 3/3 kapı tuttu.
  - Kör modda 24/24 buldu; küresel eşik 22/24'te kalıyordu.
  - Ayrı tutulan eklemelerde 63'e karşı 1 kazanç; zarar yok; kalibrasyon tuttu.
- Ders: motor kaynağın DM'ini bilmeden de bütün darbeleri buldu. Kazanç sakin dakikalarda duyarlı olmaktan geliyor.
- Belge: `docs/sonuclar/zincir_a2.md`. MATLAB: `matlab/zincir78_capraz.m` — GEÇTİ.

## 79. dal — Zincir adım 4: A7 + A10, açıklanamayanlar — `gercek/zincir_a7a10.py`

**Tek cümle:** Zincirin açıklayamadığı (K4) adayların biçimleri dosyalar arasında kümelenir. Aynı biçim en az 5 ayrı
gözlemde tekrarlarsa "yeni şablon önerisi" çıkar; bu öneri insan onayı ister.

- Benzetme: tanınmayan bir kuş sesi beş ayrı ormanda aynı melodiyle duyulursa rehbere yeni tür eklemeyi önermek.
- Sonuç (11 Aralık gecesi): 3/3 kapı tuttu.
  - Sıfır dünyalarda öneri yok.
  - İleri veride yalnız 1 açıklanamayan aday var; sıfır dünyalardan beklenen 3.5'ten az.
  - Uyarı: kapılar zayıf (s0 yüksek, d0 ızgara tavanında); pozitif denetim yalnız sentetikte (46b).
- Belge: `docs/sonuclar/zincir_a7a10.md`. MATLAB: `matlab/zincir79_capraz.m` — GEÇTİ.

## 80. dal — Zincir adım 5: A5 fikir motoru, açıklanamayan bölgelerde — `gercek/zincir_a5.py`

**Tek cümle:** Zincirin açıklayamadığı her bölgeye dört şablon (pozitif DM, negatif DM, ton, periyot) uydurulur. Bir şablon
ancak 80 sıfır dünyanın hepsinden daha iyi uyuyorsa kabul edilir. Kabul edilen şablon bir hipotezdir, bulgu değildir.

- Benzetme: tanınmayan bir sese dört olası açıklamanın her birini denemek; bir açıklama ancak sessiz kayıtların hepsinde
  daha kötü uyuyorsa "aday" sayılır.
- Ana analiz 64 kanal grubunda yapıldı (44c'nin doğrulama ayarı). Tam çözünürlük sağlamlık denetimi de yapıldı (4 bölge).
- Sonuç (11 Aralık): F1–F3 tuttu.
  - Sıfır bölgelerde 1/48 yanlış kabul.
  - Pozitif denetimde 17/20 doğru.
  - İleri bölgede hiçbir şablon kabul edilmedi.
  - F4: tam çözünürlükte 16/16 aynı karar (hepsi "kabul yok"; zayıf kapı).
- Belge: `docs/sonuclar/zincir_a5.md`. MATLAB: `matlab/zincir80_capraz.m` — GEÇTİ.

## 81. dal — Bütün zincir sınavı — `gercek/zincir_sinav.py`

**Tek cümle:** Bütün zincir tek komutla ve donmuş parametrelerle, hiçbir parametresinin görmediği 8 taze dünyada çalıştırıldı.
Yanlış alarm oranı ve yöneticinin kazancı yeniden sınandı.

- Benzetme: Ayarları kilitlenmiş bir cihazı hiç görmediği bir odada denemek.
- Sonuç (11 Aralık): 7/7 kapı tuttu.
  - Yöneticinin kazancı taze verilerde tekrarlandı (62'ye 4).
  - Taze dünyalarda Y_E aşımı T'deki 3'e karşı 9; kapı tuttu ama bu bir sınırlama olarak yazıldı.
  - A5 taze K4 bölgelerinde 3/24 kabul verdi; bu, beklenen orana uyuyor.
- Belge: `docs/sonuclar/zincir_sinav.md`. MATLAB: `matlab/zincir81_capraz.m` — GEÇTİ.


## Tek komutla çalıştırma — `gercek/calistir.py`

**Tek cümle:** Bir dosya ya da klasör verilir; motor bütün zinciri sırayla çalıştırır ve bir rapor yazar.

- Zincirin sırası:
  1. Tanıma ve kilit
  2. Kaynak ve DM penceresi
  3. Çekirdek döngüsü ve tanı (ileri veri ile 8 risk dünyası)
  4. Parlak maske
  5. Parça sınıfları ve donmuş eşikler
  6. Son etiket
  7. Açıklanamayan adaylar için terfi ve fikir motoru
- Benzetme: Fabrikadaki bant. Dosya bir uçtan girer, her istasyon kendi işini yapar, öbür uçtan rapor çıkar.
- Komut:

  ```
  py -I -X utf8 gercek/calistir.py <dosya veya klasör> --cikti <klasör> [--isci 6] [--fikirsiz]
  ```

- Çıktı:
  - `rapor.json`: her aday için etiket, sınıf ve maske bilgisi.
  - `rapor.md`: kısa özet tablo.
  - Reddedilen dosyalar da nedeniyle birlikte rapora girer.
- Sınır: Eşikler ve tanı tablosu Lovell verisinde kalibre edildi. Başka bir teleskopta rapor bunu uyarı olarak yazar.
- Heimdall ve FETCH zincirin parçası değildir; yalnızca karşılaştırma için Colab'da ayrı çalışırlar.
- Kabul denetimi: `gercek/calistir_denetim.py`. Ön kayıt: `docs/superpowers/specs/2026-12-11-calistir-onkayit.md`.
