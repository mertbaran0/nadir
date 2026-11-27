# İmza tarayıcı (yol haritası 6a) — sonuçlar

Sentetik, `kucuk` ölçek (256 kanal, 1.024 ms), 8 s örnekler. Kod: `yapay_zeka/`, `cekirdek/ogrenme.py`, `moduller/rf/ozellikler.py`. Model: `moduller/rf/model/imza_tarayici_v2.json`. Puanlayıcı provenance'a bakmaz.

Seçilen model: **mlp** (doğrulama makro-F1: lojistik 0.994, mlp 0.996); eğitim 1440, doğrulama 480, sınav 480 örnek.

## 1. Dağılım içi (sınav kümesi, hiç görülmedi)

| Ölçüt | Değer | Önceden yazılı ölçüt |
|---|---|---|
| Doğruluk | 0.998 | |
| Makro-F1 | **0.998** | ≥ 0.90 |
| ECE (sıcaklık öncesi) | 0.011 | |
| ECE (sıcaklık sonrası, T = 0.65) | **0.003** | ≤ 0.05 |
| Açık küme payıyla son karar doğruluğu | 0.998 | |
| Dağılım içinde yanlışlıkla BİLİNMİYOR | 0.000 | |

Karışıklık matrisi (satır = gerçek, sütun = tahmin):

| | arka_plan | rfi_dar | rfi_genis | rfi_periyodik | frb_tek_darbe | pulsar |
|---|---|---|---|---|---|---|
| arka_plan | 80 | 0 | 0 | 0 | 0 | 0 |
| rfi_dar | 0 | 80 | 0 | 0 | 0 | 0 |
| rfi_genis | 0 | 0 | 80 | 0 | 0 | 0 |
| rfi_periyodik | 0 | 0 | 0 | 80 | 0 | 0 |
| frb_tek_darbe | 0 | 0 | 0 | 0 | 80 | 0 |
| pulsar | 0 | 0 | 0 | 1 | 0 | 79 |

## 2. Açık küme (eğitimde hiç görülmeyen K2 türleri)

AUROC (dağılım içi sınav vs K2): Mahalanobis **0.976** (ölçüt ≥ 0.85); kıyas: 1 − en büyük olasılık 0.844.

| Tür | n | AUROC Mahalanobis | AUROC MSP | BİLİNMİYOR denen | En çok atanan |
|---|---|---|---|---|---|
| k2_radar | 200 | 0.962 | 0.778 | 0.49 | rfi_genis (50%) |
| k2_sebeke | 200 | 0.972 | 0.962 | 0.36 | rfi_dar (44%) |
| k2_uydu | 200 | 0.994 | 0.793 | 0.33 | rfi_dar (66%) |

## 3. Bakış açısı ablation'ı (sınav makro-F1)

Tüm özelliklerle: 0.998. "Hariç": o bakış açısı çıkarılınca; "yalnız": sadece o bakış açısıyla.

| Bakış açısı | Hariç | Kayıp | Yalnız |
|---|---|---|---|
| dispersiyon | 0.985 | +0.013 | 0.492 |
| suruklenme | 0.990 | +0.008 | 0.485 |
| frekans | 0.996 | +0.002 | 0.552 |
| genlik | 0.996 | +0.002 | 0.711 |
| periyodiklik | 0.996 | +0.002 | 0.691 |
| zaman | 0.996 | +0.002 | 0.911 |

## 4. Boru hattında kural tabanlı puanlayıcıyla kıyas — sınav kümesi (yeni tohumlar, tasarımda hiç görülmedi)

Gürültülü tek türlü vektörlerde RF ayrıştırıcılarının gerçekten çıkardığı, gerçek katkıyla en ilişkili bileşen. K2 türlerinde doğru cevap BİLİNMİYOR'dur.

| Gerçek tür | Bileşen | Kural tabanlı doğru | Öğrenen doğru | Hiçbir bileşen yakalayamadı |
|---|---|---|---|---|
| arka_plan | 30 | 1.00 | 0.77 | 0 |
| rfi_dar | 30 | 1.00 | 0.97 | 0 |
| rfi_genis | 30 | 1.00 | 0.47 | 0 |
| rfi_periyodik | 30 | 0.00 | 0.93 | 0 |
| frb_tek_darbe | 30 | 1.00 | 0.63 | 0 |
| pulsar | 16 | 0.50 | 0.38 | 14 |
| k2_sebeke | 30 | 0.00 | 0.00 | 0 |
| k2_radar | 25 | 0.00 | 0.64 | 5 |
| k2_uydu | 23 | 0.00 | 0.30 | 7 |

Provenance'ın yanılttığı bileşenler (ayrıştırıcının doğal türü ≠ gerçek tür, K2 dahil): 116; kural tabanlı doğru 0, öğrenen doğru 51.

## 4. Boru hattında kural tabanlı puanlayıcıyla kıyas — geliştirme kümesi (v1 → v2 teşhisinde görüldü)

Gürültülü tek türlü vektörlerde RF ayrıştırıcılarının gerçekten çıkardığı, gerçek katkıyla en ilişkili bileşen. K2 türlerinde doğru cevap BİLİNMİYOR'dur.

| Gerçek tür | Bileşen | Kural tabanlı doğru | Öğrenen doğru | Hiçbir bileşen yakalayamadı |
|---|---|---|---|---|
| arka_plan | 30 | 0.87 | 0.77 | 0 |
| rfi_dar | 30 | 1.00 | 0.97 | 0 |
| rfi_genis | 30 | 1.00 | 0.70 | 0 |
| rfi_periyodik | 30 | 0.00 | 0.63 | 0 |
| frb_tek_darbe | 30 | 1.00 | 0.60 | 0 |
| pulsar | 18 | 0.50 | 0.50 | 12 |
| k2_sebeke | 30 | 0.00 | 0.00 | 0 |
| k2_radar | 22 | 0.00 | 0.86 | 8 |
| k2_uydu | 19 | 0.00 | 0.11 | 11 |

Provenance'ın yanılttığı bileşenler (ayrıştırıcının doğal türü ≠ gerçek tür, K2 dahil): 114; kural tabanlı doğru 0, öğrenen doğru 44.

## 5. Yorum (v2, sınav boru hattı kümesi)

- Saf örneklerde önceden yazılı üç ölçüt de tuttu (makro-F1 0.998 ≥ 0.90; ECE 0.003 ≤ 0.05; açık küme AUROC 0.976 ≥ 0.85).
- Boru hattında (asıl kullanım) öğrenen puanlayıcı tek başına kural tabanlıdan iyi DEĞİL: bilinen türlerde 119/166 (%72) doğru, kural tabanlı 128/166 (%77). Ölçüt "kural tabanlıya yakın ya da daha iyi" kısmen tuttu.
- Ama hataları farklı yerde: provenance'ın yanılttığı 116 bileşende kural tabanlı 0, öğrenen 51 doğru (periyodik parazit 0.00 → 0.93, radar 0.00 → 0.64). Kural tabanlının doğru olduğu yerde (geniş parazit, FRB) öğrenen zayıf (0.47, 0.63): ayrıştırıcı çıktıları saf katmandan farklı (kısmi çıkarım, sızıntı) ve bu fark eğitimde yok. Bu hataların çoğu yanlış etiket değil BİLİNMİYOR (geniş parazit 9/30, FRB 10/30): model emin olmadığında temkinli.
- K2 şebeke paraziti BİLİNMİYOR yerine 30 bileşenin 29'unda rfi_dar dendi: dar bantlı ve sürekli olduğu için özellik uzayında dar parazite gerçekten yakın. Bu, "bilinmeyen"in yalnız uzaklıkla yakalanamayacağı bir örnek.
- Sonuç: iki kaynak birbirini tamamlıyor. Sonraki adım (sınav kümesine bakarak ayar yapmadan): provenance'ı da bir kanıt olarak alan birleşik puanlayıcı ve ayrıştırıcı çıktılarıyla (saf katman değil) eğitim; yeni tohumlu sınavla.

## Sürüm geçmişi

- **v1** (eğitim örneklerinin hepsinde η ∈ [0.05, 0.5] gürültü): saf örneklerde makro-F1 0.998, ECE 0.004, açık küme AUROC 0.986 — ama boru hattında ayrıştırıcı çıktılarının neredeyse hepsine BİLİNMİYOR dedi (doğru: arka plan %17, diğer bilinen türler %0; K2'de %100 "doğru" yalnız her şeye BİLİNMİYOR dediği için). Teşhis: ayrıştırıcı çıktıları çoğunlukla gürültüsüz model/tahmin; 'işaret', 'frekans düzlüğü', 'zaman ACF' eğitimde hiç görülmemiş değerlerdeydi, Mahalanobis uzaklığı eşiğin ~2 katı. Ders: saf örnekte yüksek skor, gerçek kullanımda işe yaradığını göstermez.
- **v2**: örneklerin yarısı gürültüsüz (η = 0). Bu değişiklik geliştirme boru hattı kümesi görülerek yapıldı; bu yüzden son ölçüt yeni tohumlu sınav boru hattı kümesidir.

## Sınırlar

- Yalnız sentetik; gerçek veride dağılım kayması beklenir.
- Açık küme eşikleri (yüzdelik 95 / 99.9) keyfi; tek bir bilinmeyen ailesiyle (K2) sınandı.
- Eğitim örnekleri saf katman + beyaz gürültü; ayrıştırıcı hatalarının (sızıntı, kısmi çıkarım) dağılımı eğitimde yok.
