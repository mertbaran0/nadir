# 79 — Zincir adım 4: A7 örüntü + A10 terfi, açıklanamayanlar (K4) motor yolunda

Tarih: 11 Aralık 2026 (gece). Ön kayıt (sonuçtan önce, commit 63c7993): `docs/superpowers/specs/2026-12-11-zincir-a7a10-onkayit.md`.
Kod: `gercek/zincir_a7a10.py`, `cekirdek/terfi.py` (46b'den, değiştirilmedi). Testler: `testler/test_zincir_a7a10.py` (3/3).
Koşu: `py -I -X utf8 gercek/zincir_a7a10.py degerlendir` → `data/zincir79/sonuc.json`.

## Kapılar

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| A1 sıfır kampanyaları | T + C havuzunda, boyu 10 olan 200 kampanyada öneri oranı ≤ 0.10 | 0.00 | TUTTU |
| A2 havuzun tamamı | T + C (48 üye) havuzunda öneri sayısı 0 | 0 | TUTTU |
| A3 ileri veri | ileri K4 fazlası yok (Poisson P ≥ 0.01) | 1 üye; beklenen 3.5; P = 0.97 | TUTTU |

## Betimleyici

- **K4 üyeleri:** kalibrasyon (d25–d32) 34, T + C havuzu 48, ileri veri 1. T + C üyelerinin S/N'si 6.0–8.1, ortanca 6.2. Yani
  açıklanamayanların hepsi eşiğe yakın, zayıf adaylar.
- **İleri verideki tek K4:** `57758_12646_J0532+3305_000023.fil`, t = 52.81 s, S/N 6.13, DM 516. Sınama listesinde değil.
  Terfi için en az 5 bağımsız gözlem gerektiğinden öneri yok. Bu aday bir bulgu değildir. İleri veri, sıfır dünyalardan
  (dünya başına 3.5) daha az açıklanamayan içeriyor.
- **Kalibrasyon:** s0 = 365 (iz puanının 95. yüzdeliği). d0 = 3.0 kutu, yani ızgaranın üst ucu. Izgaranın hiçbir değerinde
  sıfır kampanyaları öneri üretmedi.

## Yorum ve sınırlar

- **Bağlantı çalışıyor:** zincirin K4 çıktısı terfi kuralına giriyor ve sıfır veride yanlış öneri üretmiyor.
- **Ancak bu sınama zayıf:**
  - s0 = P95 kuralı (46b'nin kendi kuralı) yalnız en güçlü %5'lik üyelerin kümelenmesine izin veriyor.
  - d0'ın ızgara tavanında kalması, ızgaranın kalibrasyonu sınırlamadığını gösteriyor (46b'deki ders).
  - Sıfır öneri bu yüzden kolay elde edildi.
- **Pozitif denetim yok:** 46b'nin pozitif denetimi (gülümseme, 26/26) sentetik veride yapılmıştı. Lovell'de yeni bir türün
  terfi edilebildiği gösterilmedi. Makalede A7/A10 "zincire bağlı, Lovell'de sıfır yanlış öneri; yakalama gücü yalnız
  sentetikte gösterildi" diye yazılmalı.
- **Tanımlayıcı farkı:** tanımlayıcı 46b'den farklı. Ham parça yerine adayın frekans–zaman resminde iz; birim resim kutusu.

## MATLAB

`py -I -X utf8 gercek/zincir_a7a10.py matlab` → `matlab/zincir79_capraz.m`. Sonuç (11 Aralık): **GEÇTİ** — s0, öneri sayısı (0) ve A3 P aynı.
