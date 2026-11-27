# 46a. Dal — Kovalarda FDR denetimi: havuzlanmış konformal p (bilim döngüsü, alt proje 6, birinci parça; ön kayıt)

Tarih: 23 Kasım 2026. **Hiçbir 46a sonucu ve hiçbir 44b sonucu görülmeden yazıldı** (44b koşusu sürüyor). Öneri kaynağı:
ajan A, B3 (`docs/literatur/2026-11-19-ajan-A-kalinti.md`). Veri: 44b'nin bölge çıktıları (`data/fikir/p44b/`; tohumlar
48000–48719), ek hesap yok.

## Ölçülmüş sorun (tasarım girdisi)

1. Çekirdek döngü hiçbir adayın sınama durumunu atamıyor; bütün adaylar "sınanmadı" (K3/K4) kalıyor. K1/K2'ye yol yok.
2. Bölge başına sıfır dünya p'si FDR için yetersiz: C ailesinde en çok 88 dünya var; 80 dünyayla en küçük p 1/81, dört
   şablon için Bonferroni sonrası 0.049. 40 bölgelik bir koşuda Benjamini–Hochberg'in (BH, q = 0.10) en küçük eşiği
   0.0025'tir: bölge p'leriyle hiçbir bölge K1/K2'ye çıkamaz.

## Yöntem

- **Havuzlanmış konformal p:** bir koşudaki her bölgenin her şablonu için sıfır dünya kazançları o bölgenin kendi sıfır
  dağılımının medyan ve MAD'ıyla normallenir: z = (g − medyan) / MAD. Aynı şablonun koşudaki bütün bölgelerinin sıfır
  z'leri havuzlanır (40 bölge × 80 = 3200). Verinin z'si için p = (1 + #{havuz ≥ z}) / (havuz boyu + 1).
- Bölge p'si = 4 · en küçük şablon p'si (Bonferroni, 1'de kırpılır). Karar şablonu = en küçük p'li şablon (eşitlikte en
  büyük kazanç).
- **BH, q = 0.10**, koşudaki bölge p'leri üzerinde. Reddedilen bölge: karar şablonu kitaplık imzası (T1, a > 0) ise **K1**,
  diğer şablonlarda **K2**. Reddedilmeyen bölgede, 44b'nin bölge başına kararı (80 dünya, α/4) bir şablon kabul ettiyse
  **K3** (yorumlandı, koşu düzeyinde kanıt yetersiz), yoksa **K4**.
- Kalibrasyon durumu "yok" ise K1/K2'ye terfi yapılmaz (tasarım B.6.2); bu kural birim testiyle sınanır.

## Senaryolar (tohumlar sabit)

- **Global sıfır:** 200 koşu; her biri 50 sıfır bölgeden yerine koymadan 40 (rng 46000 + b).
- **Karışık:** 200 koşu; her biri 36 sıfır bölge + 4 gökyüzü bölgesi (ters, ton, trombon, dizi'nin 80 bölgesinden yerine
  koymadan; rng 46500 + b).

## Kapılar

- **Q1 (global sıfırda hata):** en az bir K1/K2 çıkan koşuların oranı ≤ 0.10.
- **Q2 (FDR):** karışık koşularda ortalama yanlış keşif payı (K1∪K2'deki sıfır bölge / max(1, K1∪K2)) ≤ 0.10.
- **Q3 (güç):** karışık koşularda gökyüzü bölgelerinin K1∪K2'ye çıkma oranı ≥ 0.80.
- **Q4 (doğru kova türü):** K1∪K2'ye çıkan gökyüzü bölgelerinde karar şablonunun doğru olma oranı (44'teki eşleme) ≥ 0.80.
- Betimleyici: aynı koşularda bölge başına 80-dünya p'siyle BH (beklenen güç ≈ 0); 50 sıfır bölgenin şablon p'lerinin
  dağılımı (KS, tekdüzeye karşı); bilinen türün K1 oranı (kontrol, ayrı 200 koşu: 36 sıfır + 4 bilinen; rng 47000 + b).

## Sınırlar

50 sıfır bölge koşular arasında yeniden kullanılır: koşular bağımsız değildir; Q1–Q2 tahminleri bu yüzden belirsizdir ve
sonuç belgesinde bölge düzeyinde sayılarla birlikte verilir. Havuzlama, bölgelerin normallenmiş sıfır dağılımlarının
kuyruklarının benzer olduğunu varsayar; Q1–Q2 bu varsayımın sınamasıdır.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.
