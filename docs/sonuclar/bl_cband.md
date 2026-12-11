# 73. dal — GBT 4–8 GHz kör test (iki tarama): sonuç

Ön kayıt: `docs/superpowers/specs/2026-11-28-bl-cband-onkayit.md` (cdf58fd; GitHub'a veriden önce yüklendi, depo commit
43c1ac4, 28 Kasım 2026). Veri: Breakthrough Listen, FRB 121102, MJD 57991, taramalar 0011 ve 0012 (her biri 1800 s).
Colab BL73-2 (`colab/bl_cband.py`) → `data/bl73/`.

## Eşikler (liste açılmadan; `esik_dondur` → `data/bl73/esikler.json`; commit 016ccbe, depo 72bea5e, 29 Kasım 2026)

| Kapı | Yöntem | Eşik | Eşik dünyaları d9–d16 (7.92 sa maskeli) üstü | Denetim d21–d24 (3.96 sa) üstü | P | Karar |
|---|---|---|---|---|---|---|
| K1 | S/N kuralı (S) | 6.10 | 7 | 3 | 1.00 | **TUTTU** |
| K2 | Ağ (N) | 0.0032 | 7 | 4 | 1.00 | **TUTTU** |

Aday sayıları: ileri 29, eşik dünyaları 27, denetim 7. Ağın eşiği 0.0032: Lovell/Arecibo'da eğitilmiş ağ bu bantta
neredeyse her adaya sıfıra yakın puan veriyor; ön kayıt N'yi ikincil saymış ve eşiğinin aktarılmadığını yazmıştı.

## Liste (Zhang ve ark. 2018 Tablo 2; https://seti.berkeley.edu/frb-machine/Zhang_et_al_2018_CNN_Table_2.csv, CC BY 4.0)

Kullanıcı indirdi (`data/bl73_liste/zhang2018_tablo2.csv`, 93 darbe, 14406 bayt). `degerlendir` → `data/bl73/sonuc.json`.

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| A0 | Tek MJD sütunu; taramaya düşen darbelerin en az yarısında ±0.2 s içinde ileri aday | Sütun `Bary_TOA(MJD)` bulundu; taramaya düşen darbe **0** | **TUTMADI** |

**Neden:** sütundaki değerler 0.4099–0.6023 (gün kesri; tam MJD değil) ve barisentrik. Başvuru günü dosyada da sayfada da
yazılı değil. 57991 eklenirse liste 57991.41–57991.60'a düşer; dosya başlıklarına göre tarama 0011 57991.5776'da, 0012
57991.5986'da başlar (sayfadaki tarama tablosu 11 için 57991.49905 yazar; başlıkla da uyuşmuyor), yani ilk darbe ilk
taramadan ≈ 4.0 sa önce görünür. `Bary_TOA(sec)` sütunu MJD sütunuyla tam tutarlı (fark 0), dolayısıyla ikisi aynı
bilinmeyen başvuruyu paylaşıyor. Ön kayıt kuralıyla **B1, Y1, Y2 hesaplanmadı**; sonuç 16. daldaki gibi bildirilir.

**Yorum sınırı:** bu, motorun C bandında darbe bulup bulmadığı hakkında bir şey söylemez; listenin zamanını taramalara
bağlayamadık. Bir kaydırma ya da barisentrik düzeltme tahmin etmek ön kayıt dışı olurdu ve yapılmadı.

## Sapma

Okuyucu düzeltmesi ce222ac (başlıkta boş `rawdatafile` dizgisi; `signed`, `nbins`, `fchannel` alanları) Colab koşusunun ilk
denemesi başlıkta durunca, hiçbir aday görülmeden yapıldı. Motor ayarı değişmedi.

## MATLAB çapraz doğrulaması

`matlab/bl73_capraz.m` (R2015a; liste CSV'sini kendisi okur, başlık zamanları ve sayımlar `data/bl73/matlab_girdi.txt`):
listede 93 darbe, taramaya düşen 0; S T 7, C 3, P = 1.000000; N T 7, C 4, P = 1.000000 → **GEÇTİ** (29 Kasım 2026).

## ERRATUM (30 Kasım 2026; hakem raporu 5, Bulgu 1–2) — yukarıdaki A0 kararı koşulduğu gibi kalır

Yukarıdaki "Neden" ve "Yorum sınırı" paragrafları ile ağ yorumu yanlıştı:

1. **Kod hatası.** `gercek/bl_cband.py::degerlendir` (satır 183) listedeki `Bary_TOA(MJD)` değerine (57991'in gün kesri) günü
   eklemeden tam MJD'li başlık zamanından çıkarıyordu; bütün zamanlar negatif çıktı. `n_liste_taramada = 0` verinin değil bu
   satırın sonucudur. Ön kayıtlı kod ve sonucu değiştirilmedi; düzeltilmiş hesap `gercek/bl73_sonradan.py` (testler
   `testler/test_bl73_sonradan.py`) → `data/bl73/sonradan.json`.
2. **Yanlış okuma.** Başvuru günü belirtilmemiş değil: değerler MJD 57991'in kesridir. Veri sayfasındaki "49905" dosya adındaki
   gün içi saniyedir; 49905/86400 = 0.5776042, başlıkla aynı. Sayfa ile başlık arasında uyuşmazlık yok.
3. **Gün eklenince (sonradan):** 6 darbe iki taramaya düşer (0011'de 5, 0012'de 1); hiçbirinin ±0.2 s içinde ileri adayı yok.
   Neden: listenin MJD sütunu verinin barisentrik zamanından (astropy; başlık + aday zamanı, GBT konumu, kaynak koordinatı)
   sabit **4 sa + 1.338 s** farklı (ATel ile eşleşen 14 darbe, std 1.6 ms). Nedeni bilinmiyor. 4 saat ABD Doğu yaz saati
   farkına (UTC−4) eşit; bu bir **hipotezdir**, yazarlara sorulmalı. Doğru yapılsaydı bile A0 bu sütunla tutmazdı.
4. **Yayımlanmış öteki zamanlarla (sonradan, kör değil):**
   - ATel #10675 (Gajjar ve ark.; tarama başından saniye; `data/bl73_liste/atel10675.csv`): iki taramadaki 15 darbenin
     **15'i** dondurulmuş S/N eşiğinin (6.10) üstünde bir ileri adayla eşleşir; en büyük fark 4.1 ms. Bütün liste rastgele
     kaydırılınca (2 000 deneme) ortalama 0.05, en çok 2 eşleşme.
   - Zhang Tablo 2 "saniye" sütunu: 63 darbe iki taramaya düşer; olduğu gibi 25 (her S/N) / 24 (eşik üstü); ATel ile ortak 14
     darbeden uydurulan doğrusal kayma (9.11 × 10⁻⁵ s/s, artık 1.5 ms; barisentrik düzeltmenin değişimiyle uyumlu) çıkarılınca
     27 / **26** (0.41). A0'ın "en az yarı" ölçütü bu sütunla da tutmazdı (0.43); B1 sınırı (0.25) sonradan bakışla aşılıyor.
5. **Ağ yorumu yanlıştı.** Ağ "her adaya sıfıra yakın" puan vermedi: ileri adaylar ortanca 0.999 (29'un 26'sı > 0.5), eşik
   dünyaları ortanca 0.003 (en yüksek 0.30), denetim 0.05 (en yüksek 0.88). Eşiğin küçük çıkmasının nedeni sıfır dünya
   adaylarının düşük puanı. ATel'in 15 darbesinin hepsi ağ eşiğinin üstünde (en küçük 0.998). Sonradan bakışla ağ bu bantta
   darbeleri boş dünyalardan iyi ayırıyor.
6. **MATLAB** doğrulaması (`bl73_capraz.m`) aynı varsayımı (günü eklememeyi) tekrar ettiği için bu hatayı yakalayamazdı.
   Sonradan hesabın MATLAB denetimi: `matlab/bl73_sonradan_capraz.m`.

**MATLAB (sonradan hesap, 30 Kasım 2026):** `bl73_sonradan_capraz.m` — gün eklenince 6 / 0, ATel 15/15, Zhang 63 / 24 / 26, kayma 9.111e-05; en büyük fark 1e-17 → **GEÇTİ**.

## Not (30 Kasım 2026; hakem raporu 6, Bulgu 1) — keşif makalesinin 21 darbesi (sonradan, kör değil)

Yukarıda "ATel 15/15" ATel #10675 için doğrudur, ama keşif makalesi (Gajjar ve ark. 2018, ApJ 863, 2, Tablo 1) iki taramada
**21** darbe listeler (11A–11R, 12A–12C; barisentrik, MJD 57991+; değerler Zhang CSV'si ile aynı, aynı 4 sa kayıklık).
`data/bl73_liste/gajjar2018_tablo1.csv`; `gercek/bl73_sonradan.py` (ATel ile ortak 14 darbeden doğrusal eşleme):
herhangi S/N'de 19, dondurulmuş S/N eşiği üstünde **18**, ağ eşiği üstünde 19; en büyük fark 7.9 ms; rastgele kaydırmada
ortalama 0.08, en çok 3 (2 000 deneme). Eşleşmeyen: 11G (580.63 s, pencerede aday yok), 11I (691.03 s, aday yok; 0.80 s
sonraki aday ATel'in 691.83 s girdisi), 11P (1257.41 s, aday S/N 6.06, eşiğin hemen altında). ATel'in 11E ve 11F girdileri
bir örnek arayla aynı adaya düşer: 15 girdi 14 ayrı aday.

**MATLAB (Gajjar 21 darbe eklendi, 30 Kasım 2026):** `bl73_sonradan_capraz.m` — Gajjar 21 / 19 / 18; öteki sayılar aynı; en büyük fark 1e-17 → **GEÇTİ**.

**Not (30 Kasım 2026, yeniden dağıtım):** Gajjar 2018 Tablo 1 depodan çıkarıldı (`gajjar2018_tablo1.csv` silindi; v1.0.4 ve
v1.0.5 arşivlerinde var). Yerine `data/bl73_liste/gajjar2018_zhang_satir.csv`: 21 darbenin Zhang listesindeki satır numarası
(iki tablonun MJD değerleri 21'inde 0.07 ms içinde aynı). Sonuçlar değişmedi (19 / 18 / 19; en büyük fark 7.88 ms).

**MATLAB (Zhang satır eşlemesiyle, 30 Kasım 2026):** Gajjar 21 / 19 / 18; öteki sayılar aynı; en büyük fark 1e-17 → **GEÇTİ**.
