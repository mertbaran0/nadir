# 76 — Zincir adım 1: A0 tanıma + profil + A1 kilit motor yolunun başında

Tarih: 10 Aralık 2026. Ön kayıt (sonuçtan önce, commit bdbcbab): `docs/superpowers/specs/2026-12-10-zincir-a0-onkayit.md`.
Kod `gercek/zincir_bas.py`; testler `testler/test_zincir_bas.py` (8/8). Koşu: `py -I -X utf8 gercek/zincir_bas.py degerlendir`
→ `data/zincir76/sonuc.json`.

## Kapılar

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| Z1 tanıma | 31 dosya `rf` olarak tanınır | 31/31 | TUTTU |
| Z2 profil | çelişkili alan yok; okuyucu geometrisi başlıkla aynı | 31/31 | TUTTU |
| Z3 kilit | orijinalin SHA-256'sı işten önce ve sonra aynı | 31/31 | TUTTU |
| Z4 değişmezlik | ileri işin adayları 75a ile birebir aynı (t_s, dm, snr, karar, kova) | 31/31 dosya, 46 aday; korunum en büyük 3.6e-15 | TUTTU |
| Z5 tuzaklar | 3 tuzağın hiçbiri işlenmez | 3/3 | TUTTU |

Tuzakların ayrıntısı:

- rastgele `.fil` → bilinmiyor (tanıma puanı eşiğin altında);
- JSON → bilinmiyor;
- `nchans` 800 → 801 yapılmış kopya → çelişkili. Gerekçe: "en güçlü katlama periyodu 800 (başlık 801)". Yani denetim
  hatayı yakalamakla kalmadı, doğru değeri de veriden buldu.

## Betimleyici

- 31 dosyanın 5'i 800 kanal, 26'sı 672 kanal. Kanal sayısının katlamayla doğrulanmasında en zayıf oran 96 (ölçüt 10).
- Başlıktaki kaynak adı (`J0532+3305`) profile "belgelenmiş" olarak eklendi. Bu dalda başka hiçbir yerde kullanılmadı;
  A8'in kaynağı kataloğa bağlaması için hazır.

## Yorum ve sınırlar

- Ön kayıtta söylendiği gibi bu halka tespiti değiştirmedi. 75a'nın sonucu (24/24, eşik 6.911) zincirden geçen yolda da
  aynen geçerli.
- Katkısı güvenlik: tanınmayan ya da üst verisi çelişkili dosya motora girmiyor ve orijinale dokunulmadığı her dosyada
  kanıtlanıyor.
- Sınırlar:
  - `tsamp` bağımsız olarak denetlenemiyor; başlıkta değiştirilmiş bir tsamp yakalanmaz.
  - İçi düz gürültü olan geçerli başlıklı bir dosya "denetlenemez" kalır ve işlenir.

## MATLAB

`py -I -X utf8 gercek/zincir_bas.py matlab` → `matlab/zincir76_capraz.m` (toolbox gerektirmez). Sonuç: **GEÇTİ**. 31/31
dosyada kanal sayısı doğrulandı; en büyük bağıl fark 2.3e-11 (sınır 1e-9).
