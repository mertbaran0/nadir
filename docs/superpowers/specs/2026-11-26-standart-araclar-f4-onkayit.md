# 70. Dal (F4) — Standart araçlarla karşılaştırma: Heimdall + FETCH, Lovell (ön kayıt)

Tarih: 26 Kasım 2026. **Heimdall ve FETCH bu veride hiç koşulmadan yazıldı.** Bu dosya, sonuçtan önce açık depoya da konacak
(hakem raporu 2: gelecek ön kayıtlar herkese açık); depo henüz yüklenmediyse yükleme tarihi sonuçla birlikte yazılır.

## Neden

Hakem raporu 2 (§2, F4): standart araçlarla aynı veride, aynı yanlış alarm hızında karşılaştırma yok; temel çizgi motorun
kendi yeniden yazımı. "En olası ret nedeni."

## Veri ve neden Lovell

Lovell: 31 dosya, Zenodo'dan (10.5281/zenodo.3974768) Colab'a doğrudan iner. Makalenin 24/24 sonucu (donmuş ağ, 23 sınama
dosyası) burada. Arecibo dosyalarının (≈ 9 GB) açık kaynak adresi depoda yok; Arecibo bu ön kaydın dışında.

## Dünyalar (standart hat için)

Ham kanal çözünürlüğünde aynı aile: dosyadaki aktif kanallar (zaman boyunca varyansı sıfır olmayan kanallar) 5 bitişik
bloğa bölünür, blok içi ters çevrilir, bloklar `gercek.dunya.SIRALAR[k − 1]` sırasıyla dizilir (hiçbiri yerinde kalmaz).
Eşik dünyaları d9–d16, denetim dünyaları d21–d24 (40. dal ile aynı kimlikler). Dünya dosyası: başlık aynen, veri kanal
ekseninde permütasyonla yazılır. Parlak ileri maskesi: motorun ileri taramasında S/N ≥ 15 adayların ±2 s'si (40. dal maskesi),
iki hatta da aynı.

## Hatlar

- **Motor (karşılaştırma tabanı):** 40. dalın donmuş ağ puanları (pA) ve sonucu (24/24), değişmeden.
- **F4a — FETCH, motorun adaylarıyla.** Motorun ileri ve dünya adayları (eşik 173, denetim 105, ileri 46) için FETCH girdisi
  `your` kütüphanesinin aday işleme adımlarıyla (get_chunk, dmtime, dedisperse, decimate, crop, resize 256 × 256; dünya
  adaylarında dünya dosyasından) üretilir; FETCH önceden eğitilmiş model **a** puanlar.
- **F4b — Heimdall + FETCH, tam standart hat.** Heimdall (DM 450–650 pc cm⁻³, algılama eşiği S/N 6, öteki ayarlar
  varsayılan) ileri dosyalarda ve her dünya dosyasında; adaylar FETCH model a ile puanlanır.
- Her iki hatta eşik, 40. dalın kuralıyla: eşik dünyalarında saatte 1 yanlış alarm (`siniflandirici.puan_esigi`, maskeli
  dünya saati). Liste darbesiyle eşleşme ±0.05 s (40. dal TOL_S). Değerlendirme `gercek.lovell_ag_analiz.degerlendir` ile.

## Kapılar

- **S1 (F4a):** motorun donmuş ağı, aynı adaylarda ve aynı dünya hızında FETCH'ten az bulmaz: sınama grubunda (24 darbe)
  b − c ≥ 0 (b = yalnız motorun bulduğu, c = yalnız FETCH'in bulduğu).
- **S2 (F4b):** motor, Heimdall + FETCH hattından az bulmaz: aynı ölçüt.
- Öngörü yok. İki yön de yazılır; eşitlikte "standart hatla aynı" denir.

## Betimleyici

- Her hattın denetim dünyalarında kalibrasyonu (binom P, 40. dal K2 ile aynı).
- FETCH'in standart çalışma noktası (olasılık ≥ 0.5): bulunan liste darbesi ve dünya saati başına yanlış alarm.
- İki yönlü McNemar P (eşleştirilmiş, 24 darbe).
- Ön ölçüm grubu (8 dosya) aynı hesapla, ayrı raporlanır.

## Makaleye yazma kuralı

Sonuç, kapı ne çıkarsa çıksın, Results'ın Lovell paragrafına ve Discussion'a yazılır; Discussion'daki "standart hatlarla
karşılaştırmadık" cümlesi kaldırılıp yerine sayılar konur. Motor daha az bulursa özet de bunu söyler.

## Uygulama

`colab/f4_standart.py` (kullanıcı, Colab GPU). Önce `ASAMA = "deneme"`: kurulum (your, FETCH, Heimdall derlemesi) ve ön ölçüm
grubundan tek dosyada deneme; sınama dosyalarına dokunmaz. Sonra `ASAMA = "tam"`. Girdi: `py -I gercek/f4_standart.py hazirla`
(aday tablosu). Değerlendirme: `py -I gercek/f4_standart.py degerlendir`.

## Sınırlar

- FETCH ve Heimdall başka teleskoplar için ayarlandı; Lovell'e uyarlanmadı (motorun da donmuş ağı Arecibo'da eğitildi).
- Heimdall Colab'da derlenemezse S2 "yapılamadı" diye yazılır; S1 yine koşulur.
- Dünyaların ham çözünürlükteki aktif kanal tanımı motorunkinden (normalleştirme maskesi, kanal ortalaması sonrası) biraz
  farklıdır.

## Ek 1 (26 Kasım 2026; hiçbir sonuç değerlendirilmeden, f4a/f4b tablosu oluşmadan)

Colab denemesinde Heimdall varsayılan en büyük kutuyla (`-boxcar_max 4096`, Lovell'de ≈ 1.05 s) taban dalgalanmalarını
4096 örnek genişlikte aday olarak verdi; FETCH hazırlığı genişlikle orantılı pencere aldığı için aday başına dakikalar sürdü.
Karşılaştırmanın adil olması için Heimdall'ın genişlik aralığı motorunkine denk getirilir: motorun en geniş adayı 0.098 s;
**`-boxcar_max 512`** (512 × 256 µs = 0.131 s, motoru kapsayan en küçük ikinin kuvveti). Öteki ayarlar değişmez. Eski ayarla
işlenmiş birkaç parçanın (ön ölçüm grubunun ilk dosyası) Heimdall satırları atılır ve yeniden işlenir; hiçbir sınama
dosyası eski ayarla işlenmedi. Kapılar ve yazma kuralı değişmez.

## Ek 2 (26 Kasım 2026; hiçbir sonuç değerlendirilmeden)

`your` kütüphanesinin CPU yolunda DM–zaman resmi 256 DM × kanal sayısı kadar saf Python döngüsüyle hesaplanıyor; Lovell'de
(800 kanal, geniş adaylarda 65 536 örneklik pencere) aday başına dakikalar sürdü. `dmtime` ve `dedisperse` adımları **aynı
algoritmayla** (aynı gecikme formülü ve yuvarlama, `concatenate([x[-d:], x[:-d]])` = dairesel kaydırma, kanallar üzerinden
toplam, DM ± DM'de 256 adım) torch ile GPU'da hesaplanır; öteki adımlar (get_chunk, decimate, crop, resize, save_h5) `your`'un
kendisidir. Koşudan önce ön ölçüm grubunun ilk dosyasında Heimdall'ın en dar üç adayında GPU yolu ile `your`'un CPU yolu
karşılaştırılır; iki resimde en büyük göreli fark 1e-4'ü aşarsa koşu durur. Kapılar ve yazma kuralı değişmez.
Not (Ek 2'ye): `your`'un `concatenate([x[-d:], x[:-d]])` biçimi |d| ≥ pencere uzunluğu olduğunda kanalı kaydırmaz (dairesel
değildir); GPU yolu bunu aynen uygular. Yerel denetim (numpy, üç boyut: 3000×64, 700×800, 65536×40): DM–zaman en büyük göreli
fark ≤ 1.5e-6, frekans–zaman fark 0.

## Ek 3 (26 Kasım 2026; hiçbir sonuç değerlendirilmeden)

Heimdall adayının zamanı kutu filtresinin bir ucuna göre verilebilir; en büyük kutu 512 örnek (0.131 s) ±0.05 s eşleşme
toleransını aşar ve gerçek darbeyi "kaçırılmış" gösterebilir. Heimdall adaylarında (F4b) eşleşme toleransı ±(0.05 s + kutu
genişliğinin yarısı) alınır. Motor ve F4a için tolerans 0.05 s olarak kalır (motorun zamanı zaten kutunun ortası). Öteki
her şey değişmez.
