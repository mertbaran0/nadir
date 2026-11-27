# 2a — Tür tanıma: sonuç

Tarih: 25 Kasım 2026. Mühendislik adımı (bilimsel iddia yok, ön kayıt yok; kabul ölçütü testlerde:
`testler/test_tur_tanima.py`). Kod:
- `moduller/isik/modul.py` (Kepler),
- `moduller/bl/modul.py` (Breakthrough Listen),
- `moduller/kayit.py` (varsayılan kayıt defteri).

Yarışma 45. dalda kurulan `cekirdek/kayit_defteri.py` ile yapılır:
- En yüksek puan 0.5'in altındaysa ya da ilk iki puan 0.1'den yakınsa karar "bilinmiyor" olur.
- Tahmin yapılmaz; karar insana bırakılır.

## Ne eklendi

- **Kepler ışık eğrisi modülü.**
  - Tanıma: TELESCOP = Kepler ve LIGHTCURVE tablosu (TIME, PDCSAP_FLUX, SAP_QUALITY). TESS ya da başka bir FITS 0 alır.
  - Okuma: PDCSAP akısı. Kalite ≠ 0 ya da sonlu olmayan kadanslar zarfın kayıp kaydına yazılır.
  - Ayrıştırıcı: yaklaşık 1 günlük kayan medyan taban. Korunum testte ≤ 1e-9.
- **Breakthrough Listen modülü.**
  - Tanıma: HDF5 imzası, kök CLASS = FILTERBANK, başlık alanları ve üç boyutlu veri; veri çözülmez.
  - Okuma: 47b'nin saf Python bitshuffle/LZ4 okuyucusu.
  - Ayrıştırıcı: kanal başına zaman medyanı (bant geçiş biçimi).
- **Varsayılan kayıt.** RF, parçacık, BL ve Kepler modülleri tek bir yerde toplanır.

## Değerlendirme (`py -I gercek/tur_tanima.py` → `data/tur_tanima/sonuc.json`)

Elimizdeki bütün gerçek veri dosyaları ve tuzaklar kullanıldı. Tuzaklar:
- 2 181 JSON, MATLAB CSV'si, şekil ve sha256 dosyası,
- içi rastgele baytlarla dolu .fil, .h5, .fits, .csv, .npz ve .txt,
- yanlış sütunlu bir CSV.

| Beklenen → karar | Sayı |
|---|---|
| rf → rf (Lovell 31, Arecibo 1) | 32 |
| bl → bl (Voyager 1 dizisi) | 6 |
| isik_kepler → isik_kepler (KIC 8462852 ve KIC 3542116, 18'er çeyrek) | 36 |
| parcacik_iki_muon → parcacik_iki_muon (CMS) | 1 |
| bilinmiyor → bilinmiyor (tuzaklar) | 2 188 |

**2 263 dosyanın 2 263'ü doğru. Yanlış kabul 0, kaçan 0.**

## Sınırlar

- Tanıma biçime dayalıdır (başlık, imza, sütun). Biçimi doğru ama içeriği bozuk bir dosya, okuma ya da denetim aşamasında
  yakalanır (45. dal tür profili).
- GBT'nin SIGPROC .fil çıktısı RF modülüne gider. Bu doğrudur, çünkü aynı türde zaman–frekans verisidir. On/off dizisi
  bilgisi ise dosya adından değil başlıktan alınmalıdır (47b).
- Arayüz henüz bu kaydı kullanmıyor; ayrı bir tanıma yolu var. Canlı arayüz adımında bağlanacak.
