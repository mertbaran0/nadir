# 8. Dal — Gerçek veri: FRB 121102 (Arecibo, 2 gün) — Tasarım ve Plan

Tarih: 9 Kasım 2026 · Dal: `dal-8-gercek-veri` · Onay: [onay] (genel onay, soru sorulmadan).

## Amaç

Sistemimizin (genelleştirilmiş RF modülü, sentetikte geliştirilip kalibre edildi) gerçek bir gözlemde, bağımsız bir
ekibin yayımladığı 133 darbeyi (Aggarwal ve ark. 2021) ne kadar bulduğunu ölçmek. Gerçek veri **ispat** içindir: kod
FRB 121102'ye özel ayar içermez; yalnız DM arama aralığı makaledeki birinci aramayla aynıdır (450–650 pc/cm³).

## Veri

- İki `.fil` (8 bit, 64 kanal, 81.92 µs, 5967 s ve 5545 s); yazarlar bozuk kanalları 0'a çekmiş (alt 11 kanal her gün).
  Ayrıntı: `docs/veri/frb121102.md`.
- Katalog: `data/gercek/katalog/all_bursts_bary.csv` (GitHub `thepetabyteproject/FRB121102`, indirme 9 Kasım 2026,
  MD5 `2c23484dcd163a9c1212c03254f0b637`); 144 bileşen = 133 darbe (56 + 77). Her satırın `cand_id`'si tespit zamanını
  (dosya başından saniye, bandın tepesine göre — bizim dedispersiyon referansımızla aynı), Heimdall DM'ini ve S/N'sini taşır.

## Yöntem

1. **Parçalı okuma** (`moduller/rf/okuyucu.py`, yazıldı): 8 s parça + örtüşme (en büyük DM gecikmesi + en geniş kutu).
2. **Ön işleme:** sıfır (maskeli) kanallar dışarıda; zaman 8 kat seyreltme (655 µs; makalenin en kısa darbeleri ~ms);
   kanal başına sağlam normalleştirme (medyan / MAD).
3. **Temizleme — üç yol yan yana** (kıyas): `ham`, `zdmf` (yaygın yöntem), `rf_korumali` (bizim zincir).
4. **Çok adaylı arama** (`aday_ara`): her DM denemesinde kutu süzgeçli S/N serisi; DM boyunca en büyük; eşik üstü yerel
   tepeler zamanda kümelenir (bir darbe = bir aday). Mevcut `tek_darbe_ara` parça başına yalnız en iyi adayı verir; bir
   parçada güçlü bir parazit zayıf bir darbeyi gölgeleyebileceği için çok adaylı sürüm gerekir.
5. **Eşleştirme:** aday ↔ katalog darbesi, |Δt| ≤ 50 ms (katalog tcand ile), en yakın; bir katalog darbesi en çok bir aday.
6. **Eşik kalibrasyonsuz rapor:** S/N eşiğine göre geri kazanım (katalogdaki darbelerin bulunan kesri) ve katalog dışı aday
   sayısı. **Negatif kontrol** (bakış açısı değiştirme): aynı veri DM 150–350'de aranır — burada darbe beklenmez (makale
   başka DM'de darbe bulmadı), aday sayısı yanlış alarm hızını verir; eşik buradan seçilir.
7. Katalog dışı yüksek S/N adaylar ayrı listelenir: yeni darbe mi parazit mi — **hipotezdir, bulgu değildir**; imza tarayıcı
   ve dinamik tayf çizimiyle incelenir.

## Dosyalar

- `gercek/katalog.py` — katalog ayrıştırma (`Darbe`: kimlik, gün, t_s, dm, snr).
- `moduller/rf/arama.py` — `aday_ara` (çok adaylı).
- `gercek/tarama.py` — parçalı tarama (kaldığı yerden devam eden CSV, paralel), üç ön işleme yolu, negatif kontrol.
- `gercek/kiyas.py` — eşleştirme, geri kazanım eğrisi; `gercek/rapor.py` → `docs/sonuclar/frb121102.md`.

## Testler (önce)

- katalog: 133 darbe, 56/77, kimlik tabanı (B3.1 → B3), zaman/DM ayrıştırma.
- aday_ara: sentetik vektörde iki ayrı darbe → iki aday, doğru DM/zaman; saf gürültüde eşik üstü aday yok/az.
- tarama: parça sınırında ikiye bölünen darbe tek aday olarak sayılır (örtüşme + birleştirme).
- eşleştirme: zaman toleransı, bire bir.

## Başarı ölçütü (önceden yazılı)

Negatif kontrolden seçilen eşikte (yanlış alarm ≤ 1 / saat), `rf_korumali` ile geri kazanım ≥ %80 ve `ham`/`zdmf`'den
düşük değil. Makalede darbelerin önemli kısmı S/N 6–8 aralığında ve ML sınıflandırıcı + elle doğrulamayla bulunmuş; bu
yüzden %100 beklenmez. Tutmazsa olduğu gibi yazılır.
