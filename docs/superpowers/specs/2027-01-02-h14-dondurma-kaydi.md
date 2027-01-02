# Dondurma kaydı — H14: seyrek alarmda temizleme

2 Ocak 2027. Ön kayıt: 2027-01-02-h14-seyrek-onkayit.md (SHA-256 6cec9e519c3f2fc4b18b4a7ba6b41392e9f2dd822be345473a6c94622a3c0207). Bu kayıt test koşusundan önce yazıldı.

## Test öncesi denetim
- MATLAB çapraz kontrolü (`matlab/h14_capraz.m`) 2 Ocak 2027'de geçti; yazar çalıştırdı. Üç yapay veride en büyük fark 7,6e-07 (sınır 1e-3), silinen kip sayıları 0, 0 ve 1.
- Testte koşacak kod, üç geliştirme parçasında denendi: sekiz kolun adayları geliştirme koşusundakilerle birebir aynı çıktı (24/24).
- Ön kayıttan sonra kod, ayar listesi, ölçüt ya da karar kuralı değişmedi.

## Testte koşan kollar
Temizlenmemiş; Zero-DM; IQRM (ayar 0); IQRM + Zero-DM (ayar 1, karar için; ayar 5, saatte 1 için); düşük rank 1,0 kat; düşük rank alıcı kesmeli; birleşim (Zero-DM, sonra alıcı kesmeli düşük rank).

## Test kümesi
57 kayıt, 7467 parça. Ada göre sıralı dosya listesinin SHA-256'sı H6'dakiyle aynıdır: ece67f2a2216830c8b18575e9ae7b31f542903b0eb9305e2fa49643a13c44927.

## Donmuş kod (SHA-256, satır sonu LF)
Paketler: iqrm 0.2.0, numba 0.68.1, numpy 2.5.4, scipy 1.18.1.
- `docs/revizyon/h14_ayar.json` (seçilen ayarlar): 420fa94c6cf8dac1ede9c247788db13ae1f0899f6baea1b8fa4a79a9e07394c4
- `gercek/h14_seyrek.py`: e9f59d75b580920479ae93c5b1e45f6869a002c1d052cc2aeb0ed7a99ec221ab
- `gercek/pmps_ayna.py`: 8316b2bf032ef6fa2741b7bc35f1a2bfd405a58750dc2813e8a78badbeb1867e
- `moduller/rf/kenar_alici.py`: 4027f15201d85fb08ccdca60d353be75ce40c0f6e2e50d2d0a85a351501ed3a5
- `moduller/rf/kenar.py`: 3c30d286daafbac192371b83a923d9a74cc58419fc2719e6fafea335fc0aa9a5
- `gercek/h7_kiyas.py`: 6c1050dd6fcec80e79e1ca2c03c31e82d6b255ddf46b14bc55822eabba2c5e41
- `gercek/h7_yontem.py`: a7a94ebb722e6fbf15279b73ef99e62228836d468141741338eeaf350daeb76a
- `gercek/h7_veri.py`: 4192151b547c3f34c24f30cf495709f1daef1f60b95e6980095066e13e7aa492
- `gercek/p3_temizleme.py`: b4b9d5c0b9e8f585c70dbaa0a19971b4dbec38d21645b4414b5ccb1ea57b25a2
- `gercek/temizleyiciler.py`: 0931bf46bf7b5d1f5054ba12ade7523ad3c0aefc1682b1bcb3647da413ffa4b1
- `gercek/hizli_ara.py`: e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7
- `gercek/greenburst_far.py`: 705fcbe7b6e2720b0401ad3e424d03fefe6928e58ec01292464a5efcb79a60d9
- `gercek/null_aileleri.py`: 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc
- `gercek/teori_sizinti.py`: 9696887deb8e32c1ebc9462bd11cce80f299227dd3508a18e51d5af48b2a88a3
- `moduller/rf/okuyucu.py`: f47c20b2dc14e96272db24c802a1d0b0012784bfc008093b678071948a4cfb13
- `sentetik/fizik.py`: b7535227d68ffe4fcfa751eed0ea6597d979138024bea68b6855032b2cfcf323
- `gercek/guc_far.py`: 1b92813653b9ad974eabf75598720afa02fe9cc558c9111f02bd3218c2e6c622
