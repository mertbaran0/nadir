# 33. Dal — Bilinmeyen dedektörü yeni bir alette, S/N 60 (ön kayıt)

Tarih: 13 Kasım 2026 · Önceki: 30. dal Aşama 3 (`docs/sonuclar/bilinmeyen_asama3.md`): S/N 30 ölçütleri tutmadı; S/N 60'ta ters
süpürme iki Arecibo gününde de 40/40 (klasik arama 4/40, 2/40) — **betimleyici**. Bu ön kayıt o gözlemi doğrulayıcı olarak sınar.
**Durum:** bu belge Lovell pencereleri üretilmeden ve hiçbir Lovell bilinmeyen dedektörü sonucu görülmeden yazıldı.

## Veri ve bölme

- Lovell FRB 121102 kesitleri (Rajwade ve ark. 2020; 31 × 60 s; 28. dalla aynı). Uyarlama 28. dal Ek 1 kuralıyla (tam kanal,
  seyreltme 3 → 0.768 ms).
- **Dosya bölmesi 28. dalla aynı:** özgün adlara göre ilk 8 dosya **ön ölçüm grubu**, kalan 23 dosya **sınama grubu**.

## Yöntem (Aşama 3 ile aynı; değişen yalnız alet)

- İki kademe: ham çok ölçekli pencereler (64 satıra ortalanır) + DM −1000…+1000 DM–zaman (tüm kanallarla). 8 s'lik parçalarda
  örtüşmeyen 2 s pencereleri.
- Roller: A (d1–d8) eğitim, B (d9–d20) kalibrasyon, C (d21–d24) denetim — her dosyada, dünya başına rastgele 3 parça (tohum 33).
- Model: **otokodlayıcı** (Aşama 3'te seçilen; mimari, eğitim ve puanlar aynı; Colab), birleşik p = min(1, 2·min(p_X, p_Y)).
  PCA karşılaştırma için.
- N3 eklemeleri: beş tür (trombon, dizi, ters, ton, bilinen), S/N 30 / 60 / 120, C dünyalarında; her grupta tür × S/N başına 40
  (ön ölçüm grubu ve sınama grubu ayrı). Klasik arama bayrağı (tam kanal, DM 450–650, S/N ≥ 6). Zorunlu pencere; saf
  pencerelerin %1 çeyreği.

## Ölçütler (sınama grubu; asıl parlaklık **S/N 60**)

- **N1** kalibrasyon: C'de eşik altı sayı B'yle süre oranına göre binomda uyumlu (p ≥ 0.01).
- **N3a** bilinmeyen dört tür S/N 60'ta: yakalama oranı ≥ Wilson alt (ön ölçüm grubundaki S/N 60 oranı).
- **N3b** klasik aramanın kaçırdığını yakalama, S/N 60: McNemar tek yönlü p < 0.05.
- **N3c (en dar iddia)** ters süpürme S/N 60: dedektör aramadan çok yakalar (McNemar tek yönlü p < 0.05).
- Betimleyici: S/N 30 ve 120, tür başına, PCA, katalog darbeleri.
- Ön ölçüm grubunun sayıları bu belgeye eklenip commit edildikten SONRA sınama grubu analiz edilir. "Bilinmeyeni yakalar"
  iddiası yalnız tutan ölçütler için ve yalnız S/N 60 için yazılır.

## Ek A — Ön ölçüm grubu sayıları ve DONDURULAN eşik (18 Kasım 2026; sınama grubu analiz edilmeden)

Pencereler Colab GPU sürümüyle üretildi (`gercek/hizli_pencere.py`: SVD prizmanın Gram yolu + torch DM–zaman; aynı yöntem,
yalnız hesap düzeni; testler/test_hizli_pencere.py ve Colab'da gerçek parçalarda donmuş işlemci sürümüyle karşılaştırıldı).
Otokodlayıcı puanları `colab/bilinmeyen_lovell_tek_hucre.py`. Ön ölçüm grubu (ilk 8 dosya), birleşik p, p eşiği 0.00179:

| S/N 60 | trombon | dizi | ters | ton | bilinen | dört bilinmeyen tür |
|---|---|---|---|---|---|---|
| AE (asıl) | 40/40 | 26/40 | 40/40 | 40/40 | 40/40 | **146/160** (Wilson %95: 0.858–0.947) |
| PCA | 40/40 | 9/40 | 40/40 | 40/40 | 40/40 | 129/160 |
| klasik arama | 40/40 | 40/40 | 0/40 | 40/40 | 40/40 | 120/160 |

Betimleyici (ön ölçüm): N1 C'de 0 eşik altı (B'de 2; p = 1.0); ters S/N 60 AE 40/40, arama 0/40; ileri veri 868 pencerede 1
eşik altı; katalog darbeleri 1/5.

**Dondurulan:** N3a eşiği = **0.858** (sınama grubunda dört bilinmeyen türde S/N 60 yakalama oranı ≥ 0.858). N1, N3b, N3c
eşikleri belgede yazıldığı gibi (p ≥ 0.01; McNemar tek yönlü p < 0.05). Bundan sonra hiçbir eşik değişmez.
