# Ön kayıt — Bütün zincir sınavı (81. dal)

Tarih: 11 Aralık 2026. Sonuçlardan önce yazıldı ve commit edildi; sonradan değiştirilmez (yalnız tarihli düzeltme).

## Amaç

76–80. dallarda zincirin katmanları birer birer bağlandı. Her katman kendi verisiyle sınandı. Bu sınavda bütün zincir tek
komutla, ham dosyadan son rapora kadar çalışır:

A0 tanıma → A1 kilit → çekirdek + tanı → A8 kaynak ve DM penceresi → A2 yönetici eşikleri → kovalar → K4 için A7/A10 ve A5

İki soru sorulur:

1. Zincir, hiçbir parametresinin görmediği verilerde de vaat ettiği yanlış alarm oranını tutuyor mu?
2. Yöneticinin kazancı (78'de Y3) bu verilerde tekrarlanıyor mu?

## Donmuş parametreler (hiçbiri yeniden kalibre edilmez)

| Parametre | Kaynak |
|---|---|
| Tanı olabilirlik tablosu L | 75a `data/tam_motor75/on_tablo.json` (d1–d4) |
| Parlak maske | 72/f4 (ileri verideki parlak adaylar) |
| DM penceresi [550.15, 582.09] | 77 `data/zincir77/sonuc.json` |
| Blok sınıfları; Y_E ve Y_S için yönetici ve küresel eşikleri | 78 `data/zincir78/sonuc.json` (risk d25–d32, bütçe T = d33–d40) |
| s0 = 365.13, d0 = 3.0 | 79 `data/zincir79/sonuc.json` (d25–d32) |
| A5 kapısı | 44c / 80 (64 grup, 80 sıfır dünya, α/4) |

## Taze dünyalar

Sistemde 44 dünya tanımlı. Zincirin parametreleri şu dünyalardan çıktı: d1–d4 (L), d25–d32 (risk, ağ, A7 kalibrasyonu),
d33–d44 (T/C).

**Taze küme d5–d8 ve d17–d20'dir (8 dünya).** Bu dünyalar yalnız erken bir aşamada (`gercek/dunya_deney.py`, eski
dedektörün A/B dünyaları) kullanıldı; zincirin hiçbir parametresi bunlardan türemedi. Bu sınırlama makaleye yazılır.

İşler `gercek/kor_motor_75b._is` ile, değiştirilmeden çalışır:

- **Tarama:** 31 dosya × 8 taze dünya (248 iş).
- **Ekleme:** 31 dosya × d5–d8 (124 iş). Her işe 6 yapay darbe eklenir; tohum kuralı 75b ile aynıdır, dünya numarası tohuma
  girer.
- **İleri:** 31 dosyanın ileri taraması yeniden çalışır (31 iş). Sonuçlar 75b kayıtlarıyla karşılaştırılır.

## Son etiket

Her aday tek bir son etiket alır:

- **tespit:** Y_E kolu, yani A8 penceresiyle H1 ve puan, adayın blok sınıfının eşiğinden büyük ya da eşit.
- Tespit değilse adayın kovası: K1, K2, K3 ("açıklandı") ya da K4 ("açıklanamadı").

## Kapılar

| Kapı | Ölçüt |
|---|---|
| Z1 tekrar üretim | (a) İleri tarama 75b kayıtlarıyla aynı aday listesini verir. (b) İleri veride son rapor: Y_E 24/24 ve Y_S 24/24 sınama darbesi (78 ile aynı); K4 = 1. |
| Z2 taze kalibrasyon | Donmuş yönetici eşikleriyle maske dışı aşım sayısı karşılaştırılır: T'deki n_T ile 8 taze dünyadaki n_F. Ölçüt: iki yönlü iki terimli test, beklenen pay sF / (sT + sF) = 0.5; Y_E ve Y_S için ayrı ayrı P ≥ 0.01. |
| Z3a yönetici kazancı tekrarı | Taze eklemelerde, Y_S kolunda yalnız yöneticinin yakaladığı ile yalnız küresel eşiğin yakaladığı karşılaştırılır. Ölçüt: tek yönlü McNemar P < 0.05. |
| Z3b duyarlılık korunur | Taze eklemelerde Y_S yönetici yakalama oranı, ayrı tutulan d29–d32'deki orandan (658/705) anlamlı olarak düşük değildir. Ölçüt: tek yönlü Fisher P ≥ 0.01. |
| Z4 hesap tutma | (a) Her aday tam bir son etiket alır; etiket sayılarının toplamı aday sayısına eşittir. (b) En büyük korunum hatası < 1e-9. (c) 31 dosyanın hepsi A0'da kabul edilir; SHA-256 işten önce ve sonra aynıdır. |
| Z5a A7/A10 | Taze dünyaların K4 adaylarında donmuş s0/d0 ile yeni şablon önerisi 0. |
| Z5b A5 | Taze K4 bölgelerinde (en çok 24, sabit sırayla) en az bir şablonun kabul edildiği bölge sayısı; Bin(n, 0.05) fazlalık P ≥ 0.01. |

## Önceden yazılmış beklenti (kanıt değil)

- Z1 ve Z4 bütünleşme denetimidir; tutmaları beklenir.
- Asıl sınav Z2 ve Z3'tür. 78'de izin 3'tü, bu yüzden taze dünyalarda da yaklaşık 3 aşım beklenir. Sayılar küçük olduğu için
  Z2'nin gücü zayıftır.
- Z3a, 78'deki kazancın (63'e 1) tesadüf olmadığını sınar. Yöneticinin blok sınıfları d25–d32'den çıktı; taze dünyalarda
  kazanç küçülebilir.

## Çapraz doğrulama

MATLAB aşım sayılarını, son etiket sayımını, Z2 iki terimli P'yi, Z3a McNemar P'yi, Z3b Fisher P'yi ve Z5b P'yi, Python'un
satır düzeyi girdilerinden bağımsız olarak yeniden hesaplar.
