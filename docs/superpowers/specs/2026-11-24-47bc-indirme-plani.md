# 47b / 47c — İndirme planı (bilim döngüsü, alt proje 7; ön kayıttan önce)

Tarih: 24 Kasım 2026. **Hiçbir dosya indirilmedi; boyutlar sunucu başlıklarından (HTTP HEAD) okundu.** İndirmeyi
kullanıcı kendi komutuyla yapar (onay = komutu çalıştırmak). Her iki modül için ön kayıt, veriden hiçbir özellik
hesaplanmadan yazılır.

## Neden bu iki veri

İkisinde de **cevabı bilinen** bir "vardı / yok" değişimi var. 47a'da gerçek Lovell verisinde doğru cevap bilinmiyordu,
Z5 yalnız enjeksiyonla ölçülebildi. Bu iki veri ise motoru gerçek, bilinen bir değişimle sınar.

| | 47b Breakthrough Listen (RF, yeni alet) | 47c Kepler ışık eğrisi (yeni veri türü) |
|---|---|---|
| Ne | GBT, Voyager-1 gözlem dizisi: 6 tarama (ON/OFF düzeni dosya başlığından okunacak) | KIC 8462852, 18 çeyrek, uzun kadans (llc) |
| Bilinen cevap | Voyager taşıyıcısı: hedefe bakılan taramalarda var, öbürlerinde yok (kontrol) | Q8 civarı ve Q16–Q17'de belgelenmiş derin sönümler |
| Motor sorusu | 47a çekirdeği tarama sırası boyunca "beliren / kaybolan" deseni yakalıyor mu? | Çeyrek serisinde değişim, biçim (geçici) ve zaman doğru mu? |
| Biçim | HDF5 (.h5; muhtemelen bitshuffle sıkıştırmalı) | FITS (astropy zaten kurulu) |
| Boyut | 6 × ≈ 50 MB = **≈ 302 MB** | 18 dosya, ilki 77.8 KB; arşivin tamamı (tar) 7.5 MB → **≈ 7.5 MB** |
| Kaynak | `http://blpd14.ssl.berkeley.edu/voyager_2020/single_coarse_channel/` | `https://archive.stsci.edu/missions/kepler/lightcurves/0084/008462852/` |

Not: BL sunucusu yalnız http veriyor (https sertifikası süresi dolmuş). Bu yüzden indirilen her dosyanın SHA-256'sı
kaydedilir ve dosya güvenilmez veri sayılır.

## 47b dosyaları (yalnız `.0000.h5`, ince frekans çözünürlüğü)

| Dosya | Bayt |
|---|---|
| single_coarse_guppi_59046_80036_DIAG_VOYAGER-1_0011.rawspec.0000.h5 | 49 768 391 |
| single_coarse_guppi_59046_80354_DIAG_VOYAGER-1_0012.rawspec.0000.h5 | 50 191 861 |
| single_coarse_guppi_59046_80672_DIAG_VOYAGER-1_0013.rawspec.0000.h5 | 50 676 185 |
| single_coarse_guppi_59046_80989_DIAG_VOYAGER-1_0014.rawspec.0000.h5 | 51 913 001 |
| single_coarse_guppi_59046_81310_DIAG_VOYAGER-1_0015.rawspec.0000.h5 | 49 483 521 |
| single_coarse_guppi_59046_81628_DIAG_VOYAGER-1_0016.rawspec.0000.h5 | 49 866 964 |

Gereken paketler: `h5py` ve `hdf5plugin` (bitshuffle çözücü). Bu ikisi PyPI'den kurulur; `blimpy` ve `turboSETI`
kurulmaz, okuyucuyu kendimiz yazarız.

## Güvenlik ve düzen

- Her veri kendi boş klasörüne iner: `data/bl/indirilen/` ve `data/kepler/indirilen/`. `data/` git'te değil.
- Özgün dosyalar asla değişmez; okuma salt okunur yapılır (h5py `"r"`, astropy `memmap`).
- Bu dosyaları okuyan Python her zaman `-I` ile çalışır, pickle açılmaz. Kepler için tar açılmaz, tek tek FITS indirilir.
- SHA-256 listesi `data/bl/indirilen/sha256.txt` ve `data/kepler/indirilen/sha256.txt` dosyalarına yazılır.

## Sonraki adımlar (indirme bittikten sonra, sırayla)

1. A0 profil: başlıktan kaynak adı, zaman, frekans ve kanal sayısını okuyup "doğrulanmış / bilinmiyor" diye etiketlemek.
   ON/OFF düzeni başlıktan doğrulanamazsa bilinmiyor yazılır.
2. Ön kayıt (47b, 47c): kapılar, tohumlar ve bilinen cevap ölçütü, özellik hesaplanmadan commit edilir.
3. Modül (`moduller/bl/`, `moduller/isik/`): önce testler. Çekirdek `cekirdek/zaman_degisim.py` aynen kullanılır.
