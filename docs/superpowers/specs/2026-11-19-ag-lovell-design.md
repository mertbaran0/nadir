# 40. Dal — Öğrenen görüntü ağının Lovell'e taşınması (ön kayıt)

Tarih: 19 Kasım 2026 · Önceki: 18. dal (Arecibo, 119/133), 28. dal (Lovell ön ucu Ek 1: 19/24, S/N eşiği 8.58). Kullanıcı kararı:
(C) = (A) asıl + (B) ikincil. **Bu belge hiçbir Lovell aday resmi üretilmeden ve hiçbir Lovell ağ puanı görülmeden yazıldı.**

## Ortak

- Tarama: 28. dal Ek 1 kuralı (tam kanal, seyreltme 3, DM 450–650, S/N ≥ 6), 8 s parça + örtüşme; temizleme SVD prizma
  (Gram biçimi; 33./38. dallarda eşdeğerliği gösterildi). Dünyalar `gercek.dunya.permutasyon` (5 blok, aktif kanallar).
- Resim: 18. dal tanımı (2 × 64 × 64: DM'e hizalı frekans–zaman + DM ±50 DM–zaman); kanal sayısı 64'ten farklıysa kanal başına
  hizalanmış ve kutulanmış seriler bitişik 64 gruba (aktif kanalların) ortalanıp satır satır aynı sağlam ölçekle ölçeklenir.
- Dünya rolleri (31 dosyanın hepsinde): eğitim d1–d4 (yalnız B), **eşik d9–d16**, **denetim d21–d24**. Parlak ileri adayların
  (S/N ≥ 15) ±2 s çevresindeki dünya adayları maskelenir (18. dalla aynı).
- Eşik: eşik dünyalarında saatte 1 yanlış alarm (`siniflandirici.puan_esigi`). İleri veri ve katalog yalnız son ölçümde.
- Bölme: 28. dal (ön ölçüm 8 dosya / **sınama 23 dosya, 24 liste darbesi**).

## (A) Dondurulmuş Arecibo ağı — ASIL

Arecibo'da 18. dalın tarifiyle (tohum 18; her gün için ayrı model, A dünyaları + eklemeler; aynı mimari, 15 tur, sıcaklık
ölçekleme) iki model eğitilir, ağırlıklar kaydedilir; Lovell'de iki modelin olasılık ortalaması. Lovell verisiyle hiçbir
ağırlık değişmez.

## (B) Aynı tarifle Lovell'de yeniden eğitim — İKİNCİL

Eğitim: d1–d4 dünya adayları (olumsuz) + d1–d4'e eklenmiş darbeler (olumlu; dosya × dünya başına 6; DM U(455, 645), S/N
log-uniform 6–30, `gercek.bilinmeyen_tur` "bilinen" deseni; aramanın bulduğu konumda resim). Tarif 18. dalla aynı (%20
doğrulama, 15 tur, sıcaklık).

## Ölçütler (sınama grubu)

- **K1 (A):** bulunan liste darbesi (±0.05 s içinde eşik üstü aday) **≥ 19/24** (ön ucun Ek 1 sonucu; koruma ya da geçme).
- **K2 (A):** denetim dünyalarında eşik üstü sayı, eşik dünyalarındaki hıza göre binomda uyumlu (iki yönlü p ≥ 0.01).
- **K3 (B):** K1 ve K2 aynı eşiklerle B için; betimleyici karşılaştırma A – B (McNemar).
- Betimleyici: ön ölçüm grubu; ön ucun S/N ≥ 8.58 kuralıyla McNemar; katalog dışı eşik üstü adaylar (DM bölgesi).
- Eşikler sonuç görüldükten sonra değişmez; tutmayan ölçüt olduğu gibi yazılır.
