# Eşik kalibrasyonu (6. dal)

Gerçek değeri bilinen sentetik veride (`kucuk`: 256 kanal, 1.024 ms, beyaz gürültü). Kod: `kalibrasyon/`.

## 1. Tek darbe aramasının yanlış alarm eşiği

Saf gürültüde kör aramanın (DM 0–3100, 18 kutu genişliği) dosya başına en yüksek S/N'si; Gumbel uydurması.

| Süre (s) | Vektör | μ | β | Görülen en büyük | S/N ≥ 7 olan dosya | Eşik (%1 yanlış alarm) | Eşik (%0.1) |
|---|---|---|---|---|---|---|---|
| 15 | 60 | 5.64 | 0.23 | 6.64 | 0% | **6.69** | 7.21 |
| 30 | 60 | 5.65 | 0.17 | 6.23 | 0% | **6.44** | 6.83 |
| 60 | 60 | 5.75 | 0.21 | 6.72 | 0% | **6.71** | 7.20 |

## 2. Dispersiyon sınavı (korumalı geniş bant parazit)

Etiketli olaylar: 144 darbe, 10981 parazit (gürültü olayları dışarıda). Izgara: üstünlük × alt bant gecikmesi.

![ROC](kalibrasyon_roc.svg)

| Eşikler (üstünlük, gecikme) | Darbe koruma (TPR) | Yanlış koruma (FPR) |
|---|---|---|
| önceki keyfi (0.1, 2.0) | 0.750 | 0.0006 |
| FPR ≤ 0.1% → (0.15, 1.5) | 0.785 | 0.0008 |
| **FPR ≤ 0.5% → (0.3, 0.75)** | **0.910** | **0.0038** |
| FPR ≤ 1.0% → (0.3, 0.0) | 0.938 | 0.0066 |

Seçim: FPR ≤ 0.5% noktası — darbe korumasını belirgin artırır, ızgara kenarında değildir; FPR ≤ %1 noktası gecikme eşiğini 0'a indirerek kuralı fiilen "gecikme negatif değilse koru" yapar (fazla gevşek).

Seçilen eşiklerde koşul başına darbe koruma oranı:

| Koşul | Olay | Korunan |
|---|---|---|
| dm10.0_w0.008_snr14.1 | 2 | 1.00 |
| dm10.0_w0.008_snr42.4 | 3 | 1.00 |
| dm10.0_w0.04_snr42.4 | 3 | 1.00 |
| dm10.0_w0.08_snr42.4 | 33 | 0.73 |
| dm100.0_w0.04_snr42.4 | 9 | 1.00 |
| dm100.0_w0.08_snr42.4 | 15 | 1.00 |
| dm20.0_w0.008_snr42.4 | 4 | 1.00 |
| dm20.0_w0.04_snr42.4 | 6 | 1.00 |
| dm20.0_w0.08_snr42.4 | 28 | 0.86 |
| dm50.0_w0.008_snr42.4 | 2 | 1.00 |
| dm50.0_w0.04_snr42.4 | 10 | 1.00 |
| dm50.0_w0.08_snr42.4 | 29 | 1.00 |

## 3. Kalibrasyonun kıyasa etkisi (aynı 126 vektör, yalnız `rf_korumali`)

`hombal_kucuk_v1` (keyfi eşikler) ile `hombal_kucuk_v2_kalibre` (kalibre eşikler); aynı tohumlar, eşleştirilmiş.

| W | DM | Fp (keyfi → kalibre) | Doğru | Şişme | Yenme | Kalan parazit (ort.) |
|---|---|---|---|---|---|---|
| 8 | 10 | 1.00 → 1.00 | 0.85 → **0.79** | 0.06 → 0.06 | 0.10 → **0.15** | 133 → **398** |
| 8 | 20 | 1.00 → 1.00 | 0.94 → 0.94 | 0.01 → 0.01 | 0.06 → 0.06 | 173 → **540** |
| 8 | 100 | 1.00 → 1.00 | 0.98 → 0.95 | 0.02 → 0.04 | 0.00 → 0.01 | 159 → **481** |
| 40 | 10 | 0.96 → **0.99** | 0.70 → **0.78** | 0.07 → 0.09 | 0.23 → **0.13** | 174 → **527** |
| 40 | 20 | 0.96 → **0.98** | 0.80 → 0.80 | 0.10 → 0.13 | 0.10 → **0.06** | 195 → **529** |
| 40 | 100 | 1.00 → 1.00 | 0.94 → 0.92 | 0.02 → 0.03 | 0.05 → 0.05 | 158 → **465** |

**Okuma:** Hedef rejimde (W 40 ms, düşük DM) darbe kaybı yarıya indi (yenme 0.23 → 0.13) ve tespit %99'a çıktı.
Bedeli: darbe izleri dışında kalan parazit **~3 katına** çıktı ve W 8 ms / DM 10'da yenme arttı.

**Yöntemsel hata (bizim):** ROC olay başına sayıldı. Geniş darbeler (W 80 ms) çok sayıda olay parçası ürettiği için
etiketli kümede baskın (144 darbe olayının ~%60'ı W 80 ms); kalibrasyon onlara göre ayarlandı. Ayrıca amaç işlevi
kalan parazit maliyetini (yalnız yanlış koruma oranını) dikkate aldı; yoğun parazitte %0.4'lük oran bile yüzlerce
korunmuş olay demek. Düzeltme önerisi: darbe başına ağırlıklandırma (her darbe eşit) ve amaç işlevine kalan parazit
sayısının eklenmesi; ardından yeniden kalibrasyon.

## 4. Yeniden kalibrasyon (düzeltilmiş yöntem)

İlk kalibrasyonun iki hatası düzeltildi: (1) **darbe başına** ağırlık; (2) maliyet **mutlak** (dosya başına bırakılan
parazit). Darbe başına ROC, saf darbe kümesinde W 8/40 ms darbelerin eski eşiklerle de %100 korunduğunu gösterdi →
kıyastaki kayıplar **darbe + parazit karışık** olaylardan geliyor; olay tabanlı ROC bunları göremez. Bu yüzden
**uçtan uca kalibrasyon** yapıldı: aday eşiklerle tüm zincir, kıyastan **farklı tohumlu** (7777) 42 vektörde (DM 10/20/100,
W 8/40 ms, parazitsiz + geniş bant ağırlıklı 7 senaryo), doğrudan kıyas ölçütleriyle.

| Aday (üstünlük, gecikme) | Doğru | Yenme | Şişme | Kalan parazit | W 40, DM ≤ 20: doğru / yenme |
|---|---|---|---|---|---|
| (0.10, 2.0) önceki keyfi | 0.893 | 0.024 | 0.083 | 326 | 0.762 / 0.048 |
| (0.10, 1.0) | 0.905 | 0.020 | 0.075 | 450 | 0.810 / 0.012 |
| **(0.15, 1.25) seçilen** | **0.901** | **0.016** | 0.083 | **367** | **0.798 / 0.012** |
| (0.15, 0.25) | 0.905 | 0.024 | 0.071 | 634 | 0.833 / 0.000 |
| (0.20, 1.0) | 0.897 | 0.044 | 0.060 | 378 | 0.810 / 0.060 |
| (0.30, 0.75) ilk (hatalı) kalibrasyon | 0.869 | 0.071 | 0.060 | 464 | 0.774 / 0.071 |

Seçim gerekçesi: en düşük toplam yenme, kalan parazitte keyfiye göre yalnız +%13, hedef rejimde yenme 0.048 → 0.012;
darbe başına ROC'un "dosya başına ≤ 2 korunan parazit" noktasıyla aynı (iki bağımsız yöntem uyuşuyor).
Sınır: farklar küçük; kalibrasyon kümesi sınırlı (hedef rejimde ~84 darbe). İlk kalibrasyonun (0.30, 0.75) bağımsız
veride en kötü aday olduğu ölçüldü.

## 5. Bağımsız doğrulama (test tohumları, 126 vektör × 6 darbe = 756 darbe)

| | v1 keyfi (0.10, 2.0) | v2 ilk kalibrasyon (0.30, 0.75) | v3 yeniden kalibrasyon (0.15, 1.25) |
|---|---|---|---|
| Doğru geri kazanım | 0.868 | 0.864 | 0.868 |
| Yenme (darbe kaybı) | 0.087 | 0.077 | 0.079 |
| Şişme | 0.045 | 0.060 | 0.053 |
| Kalan parazit (ort.) | 166 | 490 | 291 |
| Tespit (Fp) | 0.987 | 0.996 | 0.989 |

**Sonuç (dürüst):**
1. Hiçbir eşik çifti diğerlerine her ölçütte üstün değil; doğru geri kazanım üç sürümde de ~0.87. Yöntem bu iki eşiğe
   karşı **duyarsız** (geniş, düz bir optimum) — makale için bu bir sağlamlık bulgusu: sonuçlar eşik seçimine bağlı değil.
2. v3, darbe kaybını v1'e göre biraz azaltıyor (0.087 → 0.079) ama kalan paraziti artırıyor (166 → 291). Kalibrasyon
   kümesinde öngörülen artış +%13 idi, test verisinde +%75 çıktı: kalibrasyon kümesi 21 parazit senaryosunun yalnız
   7'sini içeriyordu (seçim yanlılığı) — sonraki kalibrasyonlarda tüm senaryolar kullanılmalı.
3. Asıl sınırlayıcı eşikler değil, **örtüşme** (darbe ile parazitin aynı zaman-frekans bölgesinde olması): tek hüzmede
   ilke olarak ayrıştırılamıyor. Bunu çözen 5. dalın çoklu hüzme ayrıştırması (örtüşmede %118 → %95–98).
4. v3 eşikleri kodda kaldı (bağımsız veride seçildi, testte v1 ile denk, yenme biraz daha düşük). İlk kalibrasyonun (v2)
   kalan paraziti 3 katına çıkardığı ve bağımsız veride en kötü aday olduğu kayıtlı.
