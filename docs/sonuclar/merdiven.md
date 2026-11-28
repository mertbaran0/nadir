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

## A kısmı — merdiven (Colab, bekliyor)

`colab/merdiven_74.py` (M74-1) → `data/merdiven74/s74_H.csv`, `s74_Ft.csv` → `py -I -X utf8 gercek/merdiven_74.py a`.
