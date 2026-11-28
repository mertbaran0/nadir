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
