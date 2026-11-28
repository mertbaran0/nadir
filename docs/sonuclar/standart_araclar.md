# 70. dal (F4) — Standart araçlarla karşılaştırma: sonuç

Ön kayıt: `docs/superpowers/specs/2026-11-26-standart-araclar-f4-onkayit.md` (8ff3694, Ek 1–3; hepsi sonuçtan önce).
Koşu: `colab/f4_standart.py` F4-15, Colab L4 GPU, 26–27 Kasım 2026. Değerlendirme: `py -I -X utf8 gercek/f4_standart.py
degerlendir` → `data/f4/sonuc.json`. Betimleyiciler: aynı kural, `data/f4/f4a.csv`, `data/f4/f4b.csv`.

## Girdi bütünlüğü

- F4a: 324 motor adayının 324'ü puanlandı (idx kümesi `adaylar.csv` ile birebir, tekrar yok, olasılıklar [0, 1]).
- F4b: 31 dosya × 13 dünya (ileri, d9–d16, d21–d24) = 403 çiftin hepsi; 33 903 Heimdall adayı; genişlik 1–512 örnek (Ek 1).
- Koşu öncesi eşdeğerlik denetimi (Ek 2): GPU dmtime/dedisperse ile `your` CPU yolu farkı < 1e-4 — geçti.
- Zaman denetimi: Heimdall'ın sınama darbelerine eşleşen adayları liste zamanından 0–17 ms uzakta; sistematik kayma yok.

## Kapılar (sınama grubu, 24 darbe, eşik dünyalarında saatte 1 yanlış alarm)

| Hat | Eşik | Bulunan | Yalnız motor | Yalnız standart | McNemar (iki yönlü) | Kapı |
|---|---|---|---|---|---|---|
| Motor (donmuş ağ, 40. dal) | 0.712 | 24/24 | — | — | — | — |
| F4a: FETCH (model a), motorun adayları | 0.016 | 17/24 | 7 | 0 | 0.016 | **S1 TUTTU** |
| F4b: Heimdall + FETCH | 0.978 | 13/24 | 11 | 0 | 0.001 | **S2 TUTTU** |

Denetim dünyalarında kalibrasyon (binom P): F4a 0/3 → 0.56; F4b 1/4 → 1.0 (ikisi de tutarlı; sayılar küçük).

MATLAB çapraz denetimi (`matlab/f4_capraz.m`, girdi `py -I -X utf8 gercek/f4_standart.py matlab`; kullanıcı, 27 Kasım):
üç hatta eşik, bulunan, B/C üstü, yalnız motor/standart ve McNemar P birebir aynı (en büyük fark 0); **GEÇTİ**.

## Betimleyici

- FETCH standart çalışma noktası (olasılık ≥ 0.5): F4a 16/24, eşik + denetim dünyalarında 0 yanlış alarm (5.96 maskeli
  dünya saati); F4b 13/24, 8 yanlış alarm (1.34 / dünya saati).
- F4b'nin kaçırdığı 11 darbenin 6'sında Heimdall (S/N 6, DM 450–650) eşleşme toleransında hiç aday vermedi; 5'inde aday var ama
  FETCH olasılığı düşük (0.000–0.25).
- F4a'nın kaçırdığı 7 darbede FETCH olasılığı ≤ 0.02 (aynı aday, motorun ağı ≥ eşik).
- Ön ölçüm grubu (8 darbe; motor 7): F4a 6, F4b 6; ikisinde de yalnız motor 1, yalnız standart 0.
- Heimdall eşik dünyalarında saatte ≈ 5 100 aday üretti (maskesiz).

## Yorum sınırları

- FETCH ve Heimdall Lovell'e uyarlanmadı; motorun donmuş ağı da Arecibo'da eğitildi, ama Lovell'e geçiş kuralları (40. dal)
  ön kayıtlıydı. Karşılaştırma "kutudan çıktığı gibi standart hat" ile yapılmıştır.
- Sınama dosyaları motor için daha önce birçok kez analiz edildi (makale Methods); motorun 24/24'ü bu nedenle iyimser olabilir.
  Standart hatlar bu dosyaları ilk kez gördü.
- 24 darbe küçük bir örnek; McNemar P'leri betimleyicidir, kapı yalnız b − c ≥ 0 idi.

## Sonradan (hakem raporu 3, 27 Kasım 2026): kapı tasarım hatası ve eşit yanlış alarm denetimi

**Kapı tasarım hatası.** S1 ve S2 (b − c ≥ 0) motorun 24/24 sonucu bilinerek ve "değişmeden" alınacağı yazılarak kuruldu.
Motor hiçbir darbeyi kaçırmadığı için c = 0 zorunluydu; iki kapı tutmamazlık edemezdi. Kayıt değiştirilmez ("tuttu" kalır),
ama bu iki kapı bilgi taşımaz; makalede ve kapı tablolarında böyle yazılır. 43/43b P6 gibi bir kapı tasarımı hatasıdır.

**Denetim dünyalarında hızlar aynı değil.** Eşikler d9–d16'da (3.97 sa) saatte 1 ile kondu; d21–d24'te (1.99 sa) yanlış
alarm: ağ 8, S/N kuralı (8.58) 1, FETCH 0, Heimdall + FETCH 1.

**Eşit ölçülen yanlış alarm sayısında** (`py -I -X utf8 araclar/lovell_esit_yanlis_alarm.py data/f4`; betik hakem raporu 3'ün
ekidir; sonradan, betimleyici, ön kayıtsız). Bulunan / 24:

| Eşiğin konduğu yer | Ağ | S/N kuralı | FETCH | Heimdall + FETCH |
|---|---|---|---|---|
| d9–d16, en çok 3 (yayımlanan kural) | 24 | 21 | 17 | 13 |
| d21–d24, 0 yanlış alarm | 18 | 18 | 17 | 13 |
| d21–d24, en çok 1 | 18 | 21 | 17 | 13 |
| d21–d24, en çok 3 | 19 | 22 | 17 | 13 |
| 12 dünyanın tümü, en çok 5 | 19 | 21 | 17 | 13 |

Ağ − FETCH farkı 7'den 1–2 darbeye iner (iki yönlü P 0.5–1); ağ S/N kuralını geçmez (0–3 darbe geride, P 0.25–1);
Heimdall + FETCH'e karşı 5–6 darbe kalır (P 0.03–0.06). Sonuç: ağın standart araçlara ve S/N kuralına üstünlüğü
gösterilmiş değildir. "S/N kuralı daha iyi" sonucu da çıkmaz (denetim 1.99 sa, dosyalar tekrar kullanılmış).

**Eşik hangi dosyalardan.** Eşik dünyaları 31 dosyanın hepsinde; 173 eşik dünyası adayının 125'i sınama dosyalarından;
ağın 0.712 eşiğini belirleyen en yüksek dört puanın üçü sınama dosyalarından. Sınama dosyalarının liste darbeleri ve ileri
verisi eşikte kullanılmadı, sıfır dünyaları kullanıldı.

**Açıklık sözü.** Ön kayıt "sonuçtan önce açık depoya konacak; konamadıysa yükleme tarihi sonuçla birlikte yazılır" diyor.
Depo sonuçtan önce yüklenmedi (27 Kasım 2026 itibarıyla GitHub'a yüklenmedi). Ön kayıt yalnız yazarın sürüm geçmişinde
(8ff3694, 26 Kasım) sonuçtan önce. Depo 28 Kasım 2026'da herkese açık yüklendi (https://github.com/mertbaran0/nadir; tek commit, özel geçmiş yok), yani sonuçtan sonra.

**Sürümler.** Colab betiği psrdada, dedisp ve Heimdall'ı commit sabitlemeden klonladı, FETCH'i git'ten kurdu; kullanılan
commit'ler kaydedilmedi. Yeniden üretimde sürümler farklı olabilir.

---

# 72. dal — Standart araçlar eşit yanlış alarmda, taze sıfır dünyalarda: sonuç

Ön kayıt: `docs/superpowers/specs/2026-11-28-standart-araclar-2-onkayit.md` (e8bac6e; GitHub'a sonuçtan önce yüklendi,
28 Kasım 2026, depo commit 7d02173). Koşu: `colab/standart_72.py` S72-2, Colab T4 GPU, 28 Kasım 2026 (≈ 4 sa).
Değerlendirme: `py -I -X utf8 gercek/standart_72.py degerlendir` → `data/standart72/sonuc.json`.

## Girdi bütünlüğü

- F: 321 motor adayının (ileri satırlar dahil) 321'i puanlandı; idx kümesi `adaylar.csv` ile birebir.
- H: 31 dosya × 13 dünya (ileri, d33–d44); 361 parçada aday var (geri kalanında Heimdall aday vermedi), 1 202 aday.
- Eşdeğerlik denetimi (GPU görüntü adımları ile `your` CPU yolu, temiz dosyada): en büyük göreli fark 0 — geçti.
- **Ön kayıttan sapmalar:** (1) FETCH modelleri g, h, i, j Colab'da yüklenemedi; F ve H için a–f ve k puanlandı. Kapılar
  yalnız model a'ya bağlı; b–k betimleyiciydi. (2) FETCH ağırlıklarının SHA-256 kaydı boş çıktı (ağırlıklar paket
  klasörü dışında tutuluyor); sürümler commit düzeyinde kayıtlı (`surumler.json`: fetch 5b85488, heimdall 69a33da,
  dedisp 0f763a3, psrdada 151198e, tensorflow 2.21.0).

## Kapılar (sınama grubu, 24 darbe; eşik d33–d40'ta saatte 1 yanlış alarm, 3.97 maskeli saat; denetim d41–d44, 1.99 sa)

| Yöntem | Eşik | Bulunan | T / C üstü | Kalibrasyon P | Kapı |
|---|---|---|---|---|---|
| N — donmuş ağ | 0.982 | 19/24 | 3 / 1 | 1.00 | **K1 TUTTU** |
| S — S/N kuralı | 7.69 | 22/24 | 3 / 3 | 0.41 | **K2 TUTTU** |
| F — FETCH a, motorun adayları | 0.044 | 16/24 | 3 / 0 | 0.56 | **K3 TUTTU** |
| H — motorun temizliği + Heimdall + FETCH a | 0.078 | 23/24 | 3 / 3 | 0.41 | **K4 TUTTU** |

| Kapı | Karşılaştırma | Yalnız N | Yalnız öteki | McNemar P (tek / çift) | Karar |
|---|---|---|---|---|---|
| G1 | N > S | 0 | 3 | 1.00 / 0.25 | **TUTMADI** |
| G2 | N > F | 3 | 0 | 0.125 / 0.25 | **TUTMADI** |
| G3 | N > H | 0 | 4 | 1.00 / 0.125 | **TUTMADI** |

MATLAB çapraz denetimi (`matlab/standart72_capraz.m`, girdi `py -I -X utf8 gercek/standart_72.py matlab`; kullanıcı,
28 Kasım): dört yöntemde eşik, bulunan, T/C üstü, kalibrasyon P ve G1–G3 McNemar sayımları birebir (en büyük fark
1.7e-16); **GEÇTİ**.

## Betimleyici

- FETCH modelleri (bulunan / 24): F: b 11, c 16, d 16, e 18, f 16, k 15. H: b 22, c 22, d 23, e 23, f 23, k 23.
  Bütün yöntemlerin kalibrasyon P'si ≥ 0.18.
- Ön ölçüm grubu (8 darbe): N 6, S 7, F 6, H 7.
- N'nin kaçırdığı 5 darbenin 2'sini S de kaçırdı; H bu 5'in 4'ünü buldu ve yalnız 1 darbe kaçırdı (N'nin de kaçırdığı).
- Eşik T ∪ C'de (12 dünya, 5.96 sa) konunca: N 19, S 21, F 16, H 23 (H model k 24); sıralama değişmez.
- Fiziksel boş (yan bant 450–540 ve 600–650, ileri veri 0.50 sa): eşik üstü, maske ve liste dışı ileri aday N 0, S 0, F 0,
  H 1 (beklenen 0.25–0.38); hepsi Garwood aralığında.
- **Ağın eşiği dünya kümesine duyarlı:** 40. dalda d9–d16'da 0.712 (24/24), burada d33–d40'ta 0.982 (19/24). Ağın sıfır
  dünya kuyruğu 1'e yakın birkaç adaydan oluşuyor; saatte 1 eşiği bu birkaç adaya bağlı. 40. daldaki 24/24 bu nedenle
  eşik dünyalarının şansına bağlıydı. S/N kuralının eşiği iki kümede yakın (8.58 ve 7.69).

## Yorum

Eşit yanlış alarm hızında ve hiçbir yöntemin görmediği dünyalarda kurulan eşikle donmuş ağ, S/N kuralından, FETCH'ten ve
motorun temizliği sonrası Heimdall + FETCH'ten iyi değildir (G1–G3 tutmadı). En çok darbeyi bulan hat, motorun ön ucu
(normalleştirme, Gram-SVD temizliği) üzerine kurulan standart araçlardır (23/24). Motorun Lovell'deki katkısı ağda değil,
temizlik adımındadır; bu, F4'te temizlenmemiş veride Heimdall + FETCH'in 13/24'ünden 23/24'e çıkışla görülür
(farklı dünyalar ve eşikler; betimleyici). 27 Kasım'daki sonradan eşit yanlış alarm tablosu (yukarıda) yerini bu ön
kayıtlı karşılaştırmaya bırakır; o tablo "sonradan" etiketiyle kalır.

## Sınırlar

- İleri veri skorları biliniyordu; sınama, taze dünyalarda kurulan eşiklerindir.
- Tek kaynak, tek teleskop, 24 darbe; C 1.99 sa. Kalibrasyon testlerinin gücü düşük.
- H'nin F4b'ye göre üstünlüğü kısmen `-boxcar_max 128` sınırından da gelebilir; ayrıştırılmadı.
