# 6. Dal — Eşik Kalibrasyonu: Tasarım ve Plan

Tarih: 9 Kasım 2026 · Dal: `dal-6-kalibrasyon` (`main` = 5. dal sonu) · Onay: [onay]; tasarım bu genel onayla uygulanıyor.

## Amaç

Proje kuralı: "eşikler kalibre edilmeden doğru sayılmaz". En çok etki eden iki eşik grubu ölçülerek seçilir:

1. **Tek darbe tespit eşiği** (`TEK_DARBE_SNR = 7`, keyfi): saf gürültüde kör aramanın en yüksek S/N dağılımı ölçülür;
   dosya başına yanlış alarm olasılığı `p_YA` için eşik, veri uzunluğuna bağlı bir formülle verilir.
2. **Dispersiyon sınavı eşikleri** (`DISPERSIYON_USTUNLUK = 0.10`, `ALT_BANT_GECIKME_ORNEK = 2`): etiketli olaylar
   (yalnız darbe / yalnız parazit) üzerinde ROC; çalışma noktası: yanlış koruma (parazit korunması) ≤ %1 iken darbe
   koruma oranı en yüksek.

## Yöntem

### 1. Yanlış alarm
- Ölçek `kucuk` (256 kanal, 1.024 ms), süre T ∈ {15, 30, 60} s, her biri ≥ 60 saf gürültü vektörü (farklı tohum).
- Her vektörde `tek_darbe_ara` → en yüksek S/N. Uç değer kuramı: en büyük değer ≈ Gumbel; `esik(T, p) = μ(T) + β(T)·(−ln(−ln(1−p)))`
  ile μ, β uydurulur ve T'ye bağımlılık `μ(T) = a + b·√(2 ln T)` ile özetlenir.
- Çıktı: `p_YA ∈ {%1, %0.1}` için T = 60 s eşiği; `moduller/rf/ayarlar.py`'de `TEK_DARBE_SNR` güncellenir (kaynak notuyla).

### 2. Dispersiyon sınavı ROC
- Olay özellikleri: `GenisParazitKorumali.olay_ozellikleri(x)` → her olay için (s0, s_dm, en iyi DM, alt bant gecikmesi).
- Etiketli küme (`kucuk`, 30 s): (a) yalnız geniş bant parazit (K1 genis, şiddet {0.5, 1, 2}σ, oran {%5, %10}) → olaylar
  "parazit"; (b) yalnız darbe (DM ∈ {10, 20, 50, 100, 300}, W ∈ {8, 40, 80} ms, S/N ∈ {14.1, 42.4}) → darbe izine düşen
  olaylar "darbe". Karışık olaylar ayrı sayılır (ayrıştırılamaz).
- Izgara: ÜSTÜNLÜK ∈ {0, 0.05, …, 0.4}, GECİKME ∈ {1, 1.5, …, 6} örnek; birleşik kural (mevcut koddaki gibi).
- Çalışma noktası: yanlış koruma ≤ %1 iken darbe koruma en yüksek; eşitlikte daha tutucu (yüksek) eşik.

## Dosyalar

- `kalibrasyon/__init__.py`, `kalibrasyon/yanlis_alarm.py`, `kalibrasyon/dispersiyon_roc.py`, `kalibrasyon/rapor.py`
- `moduller/rf/ayristiricilar/genis_parazit.py`: `olay_ozellikleri` (karar mantığı aynı kalır, özellikleri döndürür)
- Sonuçlar `docs/sonuclar/kalibrasyon_*.md`; eşikler `moduller/rf/ayarlar.py`'de "kalibre: tarih, belge" notuyla.

## Testler

- Gumbel uydurma: bilinen Gumbel örnekleminden μ, β geri bulunur (±%5).
- ROC: elle kurulmuş küçük özellik kümesinde doğru TPR/FPR ve çalışma noktası.
- `olay_ozellikleri` kararı `_incele` ile tutarlı (aynı veride aynı korunan/çıkarılan kümeler).
- Tüm eski testler kalibre eşiklerle yeniden geçer (geçmezse inceleme: eşik mi yanlış, test mi keyfi eşiğe bağlıydı).

## Sınırlar

- Kalibrasyon sentetik beyaz gürültüde; kırmızı gürültü/gerçek veri farklı dağılım verebilir (5. dal gerçek veri).
- Yanlış alarm yalnız tek darbe araması için; pulsar ve periyodik eşikler sonraki tur.
