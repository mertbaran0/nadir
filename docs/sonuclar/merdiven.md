# 74. dal — İşlem merdiveni ve fiziksel boş: sonuç

Ön kayıt: `docs/superpowers/specs/2026-11-28-merdiven-74-onkayit.md` (c701e4d; GitHub'a sonuçtan önce yüklendi, depo commit
32981c4, 28 Kasım 2026 23:06).

## B kısmı — negatif DM fiziksel boş (yerel; `py -I -X utf8 gercek/merdiven_74.py b` → `data/merdiven74/b_sonuc.json`)

Negatif DM araması = zaman tersi ileri veri (kanal permütasyonu yok; 41. dalın R ailesi; 31 dosya, maskeli 0.50 sa).
72. dal eşiklerinde, maske dışı:

| Kapı | Yöntem (eşik) | Negatif DM üstü / saat | Eşik dünyaları (d33–d40) üstü / saat | Aralıklar (/sa) | Karar |
|---|---|---|---|---|---|
| P1 | S/N kuralı (7.69) | 0 / 0.50 | 3 / 3.97 | 0–7.4 vs 0.16–2.2 | **TUTTU** |
| P2 | Ağ (0.982) | 1 / 0.50 | 3 / 3.97 | 0.05–11.2 vs 0.16–2.2 | **TUTTU** |

**Yorum sınırı:** 0.50 saatlik ileri veriyle yalnız büyük bir fazlalık görülebilir (ön kayıtta yazılı); tutması sıfır
dünyaların fiziksel boşla "tutarlı" olduğunu söyler, "aynı" olduğunu değil.

## A kısmı — merdiven (Colab M74-1, T4, ≈ 13 sa, bir kopmadan sonra kaldığı yerden; `py -I -X utf8 gercek/merdiven_74.py a`
→ `data/merdiven74/a_sonuc.json`)

31 dosya × 13 dünya (403 iş) tamam. Colab eşdeğerlik denetimi 0.0. Heimdall aday sayısı (tüm dünyalar): L0 29 857, L1 29 867,
L2 28 859, L3 1 202. Sınama: 24 darbe, eşik dünyaları d33–d40 (3.97 sa maskeli), denetim d41–d44 (1.99 sa).

| Yöntem | Eşik (FETCH a) | Bulunan / 24 | T üstü | C üstü | Kalibrasyon P |
|---|---|---|---|---|---|
| L0 ham | 0.513 | 13 | 3 | 1 | 1.00 |
| L1 kanal maskesi | 0.480 | 14 | 3 | 2 | 1.00 |
| L2 normallestirme | 0.281 | 11 | 3 | 0 | 0.56 |
| L3 norm + Gram-SVD | 0.0773 | 23 | 3 | 3 | 0.41 |
| Ft (motor adayları, L3 görüntüsü) | 0.0418 | 18 | 3 | 3 | 0.41 |
| F (72. dal, temizlenmemiş görüntü) | 0.0437 | 16 | 3 | 0 | 0.56 |
| H72 (72. dal Heimdall + FETCH a) | 0.0776 | 23 | 3 | 3 | 0.41 |

Bütün yöntemler kalibre (P ≥ 0.01); hiçbir karşılaştırma kalibrasyonsuz işaretlenmedi.

| Kapı | Karşılaştırma | Yalnız yeni | Yalnız eski | Tek yönlü McNemar P | Karar |
|---|---|---|---|---|---|
| R0 | L3 = H72 (aynı küme) | — | — | 23 ve 23, aynı darbeler | **TUTTU** |
| M1 | L1 > L0 | 1 | 0 | 0.50 | **TUTMADI** |
| M2 | L2 > L1 | 0 | 3 | 1.00 | **TUTMADI** |
| M3 | L3 > L2 | 12 | 0 | 2.4 × 10⁻⁴ | **TUTTU** |
| M4 | Ft > F | 3 | 1 | 0.31 | **TUTMADI** |

**Okuma:** standart araçların 72. daldaki kazancı (13 → 23) neredeyse tamamen düşük ranklı temizlikten (L2 → L3: +12, hepsi
tek yönde) geliyor. Kanal maskesi (+1) ve normalleştirme (−3) gösterilmedi; ön kayıtta yazdığı gibi 24 darbeyle beşten az
darbelik etki kapıyı geçemez, "gösterilmedi" "etkisiz" demek değildir. L0 (13) 70. daldaki temizlenmemiş Heimdall + FETCH
sonucuyla (13) aynı sayı. FETCH'e temiz görüntü vermek (Ft 18) temizlenmemiş görüntüye (F 16) göre gösterilmedi.
Eşiklerin basamaklar arasında çok farklı olması (0.51 → 0.08) FETCH puan dağılımının temizlikle değiştiğini gösterir;
karşılaştırmalar her basamağın kendi eşit yanlış alarm eşiğinde yapıldı.

MATLAB: `matlab/merdiven74_capraz.m` (girdi `py -I -X utf8 gercek/merdiven_74.py matlab`).

**MATLAB çapraz doğrulaması (30 Kasım 2026, R2015a):** yedi yöntemin eşik, bulunan, T/C üstü ve kalibrasyon P'si ile R0 ve
M1–M4 bağımsız yeniden hesaplandı; en büyük fark 2.2e-16 → **GEÇTİ**.
