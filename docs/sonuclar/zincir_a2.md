# 78 — Zincir adım 3: A2 yönetici (triyaj) motor yolunda

Tarih: 11 Aralık 2026 (gece). Ön kayıt (sonuçtan önce, commit 2a2c3b9): `docs/superpowers/specs/2026-12-11-zincir-a2-onkayit.md`.
Kod: `gercek/zincir_a2.py`, `cekirdek/yonetici.py` (56. daldan, değiştirilmedi). Testler: `testler/test_zincir_a2.py` (4/4).
Koşu: `py -I -X utf8 gercek/zincir_a2.py degerlendir` → `data/zincir78/sonuc.json`.

## Kapılar

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| Y1 kalibrasyon | iki kolda C'de P ≥ 0.01 | Y_E: T 3 / C 2, P = 1.0; Y_S: T 3 / C 3, P = 0.41 | TUTTU |
| Y2 zarar | küreselin bulup yöneticinin kaçırdığı ≤ 1 | Y_E 0, Y_S 0 | TUTTU |
| Y3 kazanç (Y_S, ayrı tutulan eklemeler) | tek yönlü McNemar P < 0.05 | yalnız yönetici 63, yalnız küresel 1; P = 3.5e-18 | TUTTU |

## Kollar

| Kol | Kullan | Sınıf eşikleri (yeşil / sarı / kırmızı) | Küresel eşik | Bulunan (yönetici / küresel) | Ayrı eklemeler (yönetici / küresel, 705'ten) |
|---|---|---|---|---|---|
| Y_E (A8 penceresi, H1) | yönetici | 6.18 / 7.28 / 6.03 | 6.417 | 24 / 24 | 104 / 103 (P = 0.5) |
| **Y_S (kör, tanısız)** | yönetici | 6.84 / 6.88 / 8.69 | 7.688 | **24 / 22** | **658 / 596** |

- **Bloklar:** 248 blok (8 s). Yeşil 198, sarı 37, kırmızı 13.
- **İzin:** toplam 3 (T saati 3.97). Y_S'de pay yeşil 2, sarı 1, kırmızı 0.
- **Kör modda kurtarılanlar:** 14 ve 15 numaralı darbeler (S/N 7.51 ve 7.48). İkisi de yeşil (sakin) bloklarda. Bu iki
  darbe 75b'de tanısız S/N kuralının (S_k) kaçırdıklarıydı.
- **Sızıntı denetimi:** sınıflar yalnız d25–d32 dünyalarındaki aday sayısından geliyor. Darbe ve liste bilgisi sınıflamaya
  girmiyor. Sınama darbelerinin bloklarındaki risk çoğunlukla 0. Yalnız 7, 11 ve 22 numaralı darbelerin bloklarında risk
  var (5, 1 ve 3).

## Yorum

- Kör aramada yönetici, aynı yanlış alarm bütçesiyle küresel eşiğin kaçırdığı iki darbeyi buldu ve 24/24'e ulaştı. Ayrı
  tutulan eklemelerde kazanç çok net: 63'e karşı 1.
- Bunun anlamı: motor kaynağın DM'ini bilmeden de bütün darbeleri bulabildi. Bilgi, 75b'de zarar veren tanıdan değil,
  sakin dakikalarda daha duyarlı olmaktan geldi. 56. daldaki Arecibo sonucunun (+5) Lovell'de tekrarı.
- Bilinen kaynak modunda (Y_E) tavan zaten 24/24. Yönetici zarar vermedi.

## Sınırlar

- **Bütçe çok küçük:** izin 3, toplam maskeli süre yaklaşık 0.5 saat. Eşikler az sayıda dünya adayına dayanıyor; yeşil
  sınıfta Y_S için 57 aday. C kalibrasyonunun gücü düşük (3'e 3).
- **Darbe sayısı:** 24 darbe ile kazanç 2 darbe. Darbe düzeyinde tek başına anlamlılık iddia edilmez. Kapı Y3, ayrı tutulan
  705 eklemede sınandı.
- **Ekleme yöntemi:** eklemeler 2 ms'lik geniş bantlı yapay darbeler (75b). Gerçek darbelerin biçim çeşitliliğini
  taşımazlar.

## MATLAB

`py -I -X utf8 gercek/zincir_a2.py matlab` → `matlab/zincir78_capraz.m`. Bütçe dağıtımının en iyi değeri kaba kuvvetle
doğrulanır. Sonuç (11 Aralık): **GEÇTİ** — kaba kuvvet en iyi değeri Python ile aynı (Y_E 117, Y_S 654); en büyük fark 2.2e-16.
