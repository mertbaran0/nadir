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
