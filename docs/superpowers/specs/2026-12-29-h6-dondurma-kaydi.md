# Dondurma kaydı — H6 ayna deneyi

29 Aralık 2026. Ön kayıt: 2026-12-29-h6-ayna-onkayit.md (SHA-256 176fa2d8669454b4d06ec0aeb8b6e6579cdcd48e491e29025cb9c50254fd80f2).
MATLAB çapraz kontrolü koşudan önce geçti (ölçekleme, temizleme, eşik ve sayım; bir geliştirme parçası ve prova olayları; yazar çalıştırdı). Test, bu
kayıt yüklenmeden koşulmaz.

Ayar: tohum 3012, parça 16 s, DM 20-2000, arama tabanı S/N 5, parlak sınırı S/N 15 (2 s), saatte 60 ve 10, en az 50 olay.

Test: 57 kayıt, 7467 parça. Ada göre sıralı dosya listesinin SHA-256'sı (satır sonu LF, sonda boş satır yok): ece67f2a2216830c8b18575e9ae7b31f542903b0eb9305e2fa49643a13c44927.
Kullanılmayan (geliştirmeyle aynı anda alınmış): PM0002_003D1_10_2.fil, PM0015_00521_10_2.fil, PM0019_032A1_10_2.fil.
Geliştirme: PM0001_00131_10_2.fil, PM0002_003A1_10_2.fil, PM0008_02751_10_2.fil, PM0008_02841_10_2.fil, PM0009_02141_10_2.fil, PM0010_019C1_10_2.fil, PM0015_005B1_10_2.fil, PM0016_01931_10_2.fil, PM0019_03241_10_2.fil, PM0019_054D1_10_2.fil.

SHA-256 (satır sonları LF yapılarak):

| Dosya | Özet |
|---|---|
| gercek/pmps_ayna.py | 8316b2bf032ef6fa2741b7bc35f1a2bfd405a58750dc2813e8a78badbeb1867e |
| gercek/hizli_ara.py | e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7 |
| gercek/null_aileleri.py | 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc |
| gercek/guc_far.py | 1b92813653b9ad974eabf75598720afa02fe9cc558c9111f02bd3218c2e6c622 |
| moduller/rf/okuyucu.py | f47c20b2dc14e96272db24c802a1d0b0012784bfc008093b678071948a4cfb13 |
| sentetik/fizik.py | b7535227d68ffe4fcfa751eed0ea6597d979138024bea68b6855032b2cfcf323 |
