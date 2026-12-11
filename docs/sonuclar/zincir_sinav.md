# 81. dal — Bütün zincir sınavı

Ön kayıt: `docs/superpowers/specs/2026-12-11-zincir-sinav-onkayit.md` (commit d3ab4b6, sonuçtan önce).
Kod: `gercek/zincir_sinav.py`. Test: `testler/test_zincir_sinav.py` (4/4). Çıktı: `data/zincir81/sonuc.json`.

Zincir tek komutla, ham dosyadan son rapora kadar çalıştı:

A0 → A1 → çekirdek + tanı → A8 → A2 → kovalar → A7/A10 ve A5

76–80'in parametreleri dondurulmuş olarak kullanıldı. Taze dünyalar d5–d8 ve d17–d20; zincirin hiçbir parametresi bu
dünyalardan türemedi. İş sayısı: 31 ileri tarama, 248 taze tarama, 124 taze ekleme işi (744 yapay darbe). Süre 17:25–19:18.

| Kapı | Sonuç | Karar |
|---|---|---|
| Z1 tekrar üretim | 31 dosyanın 31'inde aday listesi 75b ile aynı; ileri veride Y_E 24/24, Y_S 24/24, K4 = 1 | **TUTTU** |
| Z2 taze kalibrasyon | Y_E: T 3, taze 9, P = 0.146. Y_S: T 3, taze 6, P = 0.508 | **TUTTU** |
| Z3a yönetici kazancı tekrarı | taze eklemelerde yalnız yönetici 62, yalnız küresel 4; McNemar P = 1.0e-14 | **TUTTU** |
| Z3b duyarlılık | taze 649/709 = 0.915; 78'de ayrı tutulan 658/705 = 0.933; Fisher P = 0.12 | **TUTTU** |
| Z4 hesap tutma | 231 adayın her biri tek etiket aldı; korunum 5.7e-14; A0'da 31/31 kabul; SHA-256 31/31 aynı | **TUTTU** |
| Z5a A7/A10 | taze dünyalarda 30 K4 adayı, yeni şablon önerisi 0 | **TUTTU** |
| Z5b A5 | 24 taze K4 bölgesinin 3ünde kabul (T2, T2, T1+; hepsi p = 1/81), Bin(24, 0.05) P = 0.116; korunum 4.4e-16 | **TUTTU** |

Son etiketler:

- **İleri veri:** tespit 34, K3 11, K4 1. Tespitlerin bir kısmı aynı darbenin parçalar arası tekrarıdır; 24 sınama darbesinin
  hepsi tespit edildi.
- **Taze dünyalar:** tespit 11, K3 144, K4 30. Tespitlerin bir kısmı parlak maskenin içindedir; kalibrasyon maske dışında
  sayılır.

Uyarılar:

- **Z2, Y_E kolu:** taze dünyalarda 9 aşım var; T'de 3'tü. Kapı tuttu (P = 0.15), ama oran T'dekinin üç katı. Sayılar küçük
  olduğu için kalibrasyon testinin gücü zayıftır. Y_E'nin yanlış alarm oranı vaat edilenden yüksek olabilir; bu bir
  sınırlama olarak yazılır. Küresel eşikle de 7 aşım var, yani fazlalık yöneticiye özgü değil.
- **Taze dünyaların geçmişi:** d5–d8 ve d17–d20, erken bir aşamada (`dunya_deney`, eski dedektör) kullanıldı. Zincirin
  parametrelerine girmediler, ama "hiç bakılmamış veri" değildirler.
- **Y_E ekleme sayısı:** Y_E kolu taze eklemelerin yalnız 101'ini yakaladı. Bu beklenen bir sonuçtur: eklemelerin DM'i
  455–645, A8 penceresi ise 550–582 aralığında. Pencere dışındaki darbe kimlik testinden geçemez.

## Çapraz doğrulama

`matlab/zincir81_capraz.m`. Sonuç (11 Aralık): **GEÇTİ**. Aşımlar, Z2, Z3a, Z3b ve Z5b P değerleri ve son etiket sayımı (tespit 45, K3 155, K4 31; toplam 231) MATLAB ile bağımsız olarak aynı çıktı.
