# 75b — Kör bütün motor ve ağın ince ayarı: sonuçlar

Ön kayıt (sonuçtan önce, commit 560e2ca): `docs/superpowers/specs/2026-12-10-kor-motor-75b-onkayit.md`.
Kod: `gercek/kor_motor_75b.py`, `colab/ince_ayar_75b.py`; testler `testler/test_kor_motor_75b.py` (75a ile birlikte 13/13).
Tarih: 10 Aralık 2026.

## Soru

75a'da bütün motor 24/24 buldu, ama kazancın kaynağı tanının kimlik testiydi (kaynağın bilinen DM'i). 75b şunu sorar:
kaynağın DM'ini **bilmeden** (kör arama) motor aynı düzeyde kalır mı, ve motorun kendi temizlediği resimlerle ince ayar
yapılan ağ bunu düzeltir mi?

## Kapılar (ön kayıtta yazıldığı gibi)

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| Tutarlılık | yeni çalıştırmada kimlikli E = 75a (24/24, eşik 6.911) | 24/24, eşik 6.911 | geçti, devam |
| K | korunum hatası < 1e-9 | 6621 parça, en büyük 5.7e-14 | TUTTU |
| C_Ek | denetim dünyası P ≥ 0.01 | T 3 / C 2, P = 1.0 | TUTTU |
| C_EkN | 〃 | T 3 / C 3, P = 0.41 | TUTTU |
| C_EkN2 | 〃 | T 3 / C 3, P = 0.41 | TUTTU |
| C_Sk | 〃 | T 3 / C 3, P = 0.41 | TUTTU |
| **G1** | E_k ≥ 23/24 | **18/24** | **TUTMADI** |
| **G2** | E_kN2 > E_kN, tek yönlü McNemar P < 0.05 | yalnız E_kN2 0, yalnız E_kN 0, P = 1 | **TUTMADI** |
| **G3** | E_kN2 ≥ 23/24 | **18/24** | **TUTMADI** |
| V (betimleyici) | doğrulama AUC (d31–d32) | 57644: 0.959 → 0.984; 57645: 0.984 → 0.981 | uyarı yok |

## Kollar

| Kol | Uygun aday | Eşik | Bulunan |
|---|---|---|---|
| S_k — tanısız, S/N | 321 | 7.688 | 22/24 |
| E_k — kör tanı (H1), S/N | 75 | 6.530 | 18/24 |
| E_kN — kör tanı, dondurulmuş ağ | 75 | 0.215 | 18/24 |
| E_kN2 — kör tanı, ince ayarlı ağ | 75 | 0.249 | 18/24 |
| E — kimlikli tanı, S/N (75a tekrarı) | 84 | 6.911 | 24/24 |
| E_N2 — kimlikli tanı, ince ayarlı ağ (betimleyici) | 84 | 0.239 | 24/24 |

Kaçırılanlar: üç kör kol da aynı 6 darbeyi kaçırdı (3, 4, 13, 15, 22, 23). S_k 14 ve 15'i kaçırdı. Eşik dışında değil, **tanı
aşamasında** kayboluyorlar: bu darbelerin adayları kör tanıda H1 dışına düşüyor, puanlayıcı onları hiç görmüyor. Bu yüzden
ağın ince ayarı sonucu değiştiremedi: ağ yalnız tanının bıraktığı adayları sıralıyor.

## İnce ayar (betimleyici)

- Eğitim kümesi `data/kor75b/egitim75b.npz` (SHA-256 5b995369…0075): eğitim 1173 resim (1054 ekleme, 119 dünya adayı),
  doğrulama 412 (359 ekleme, 53 aday). Olumsuzların az olması motorun sahte adayların çoğunu zaten elemesinden.
- Tarif ön kayıttaki gibi (Adam 1e-4, sınıf ağırlıklı kayıp, 5 tur sabır, sıcaklık, tohum 75). 57644: 8 tur, T 0.873;
  57645: 7 tur, T 2.091.
- Sapma (yöntem değil, yer): Colab yerine kullanıcının bilgisayarında CPU'da çalıştı (25 saniye). Başlangıç ağırlıkları
  aynı ağın `data/model/agirlik_arecibo_*.npz` kopyasından (SHA-256'ları `agirlik_sha256.txt`'de). Çıktılar
  `agirlik_lovell75_57644.npz` (2d558a04…2c51), `agirlik_lovell75_57645.npz` (8a8f4525…b251), `ince_ayar75b.json`.

## Sonradan bakılan (ön kayıtta yok; kanıt değil, yorum)

Kimlikli ve kör tanı kararlarının çaprazı (değerlendirme dünyaları + ileri, 321 aday):

| | kör H1 | kör H4 |
|---|---|---|
| kimlikli H1 | 33 | 51 |
| kimlikli H4 | 42 | 195 |

Kimlik testi çıkınca kalan testler (dm0, sınır, tek kanal) darbeyi girişimden ayıramıyor: kimlikli H1'lerin çoğu H4'e
kayıyor, H4'lerin bir kısmı H1'e geçiyor. Kimliksiz kalan en sık örüntü "dm0 evet, sınır hayır, tek kanal hayır" (46 aday).
"On" tablosu bu örüntüde H4'ü öne koyuyor. Önceden yazılmış beklentiyle uyumlu: 37. daldaki kör tanı (T2) de tutmamıştı.

## Yorum sınırları

- Bu sonuç **Lovell / FRB 121102'nin 31 dosyası, 24 darbe ve bu tanı tablosu** içindir. Başka teleskopta kör tanının
  davranışı ayrı sınanmalı.
- Ayırıcı tanının bugünkü testleri kör aramada zarar veriyor (22 → 18). Kör aramada motorun doğru kullanımı tanıyı süzgeç
  değil, etiket olarak kullanmak: S_k gibi bütün adayları puanlayıp tanıyı rapora yazmak.
- İnce ayar ağın ayırma gücünü doğrulama dünyalarında biraz artırdı (57644'te), ama darbe bulmada fark yaratamadı;
  çünkü darboğaz ağ değil tanı.

## MATLAB

`py -I -X utf8 gercek/kor_motor_75b.py matlab` → `matlab/kor_motor75b_capraz.m` (Statistics Toolbox gerektirmez). Sonuç (10 Aralık): **GEÇTİ** — beş kol ve G2 Python ile aynı, en büyük fark 2.2e-16.
