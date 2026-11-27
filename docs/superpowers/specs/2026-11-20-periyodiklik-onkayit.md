# 43. Dal — Periyodiklik (FFA + Z ailesi): ön kayıt

Tarih: 20 Kasım 2026. **P1–P6'nın hiçbir sonucu görülmeden yazıldı ve commit edildi.** Tasarım:
`docs/superpowers/specs/2026-11-20-periyodiklik-design.md`. Kod: `moduller/rf/periyodiklik.py`,
`moduller/rf/sifir_aileleri.py` (`zaman_blok`), `gercek/periyodiklik.py`.

## Sabitler

- Seri 64 s, tsamp 2 ms; periyotlar 0.2–12.8 s (6 oktav, b = 64); kutu genişlikleri profil bininin 1, 2, 4, 8, 16'sı.
- Z: oktav başına 40 dünya, blok boyu düzgün [0.5·P_oktav, P_oktav]; dünya tohumları seri tohumundan türetilir.
- Genel p: 42. daldaki kuruluş (en küçük oktav p'si, Z dünyalarının birini-dışarıda-bırak en küçük p'lerine karşı; en küçük
  değer 1/41). "Periyodik bulundu": genel p < 0.05, en iyi periyot gerçek P'nin ya da harmoniklerinden birinin
  (×2, ×1/2, ×3, ×1/3) %1 yakınında, ve bir-darbe-çıkar oranı ≥ 0.5.
- Tohumlar: P1 3000–3199; P2 5000–5099; P3 7000–7049.

## Kapılar

- **P1 (yanlış alarm kalibrasyonu):** 200 sıfır seride (kırmızı gürültü + patlamalar, periyodik sinyal yok) genel p < 0.05
  oranı ≤ 0.08 **ve** genel p'lerin ayrık düzgün dağılıma KS p ≥ 0.01. Betimleyici: beyaz gürültü analitik eşiğinin
  (6 oktav × deneme sayısı Bonferroni) aynı serilerdeki yanlış alarm oranı.
- **P2 (güç):** 100 eklemede (P log-düzgün 0.25–10 s, görev oranı 1–5 %, ideal katlanmış S/N = 12) "periyodik bulundu"
  oranı ≥ 0.8. Betimleyici: FFT harmonik toplamının aynı eklemelerde periyodu %1 içinde bulma oranı.
- **P3 (tek parlak darbe):** periyodik olmayan, tek parlak darbe (kutu S/N 30, genişlik 20 ms) içeren 50 seride "periyodik"
  kararı verilme oranı ≤ 0.1, **ve** P2'de periyodik bulunan eklemelerde "tek parlak darbe" denme oranı ≤ 0.1.
- **P4 (korunum):** tüm P1–P3 koşularında |x − (taban + periyodik + kalan)| en büyüğü ≤ 1e-9.
- **P5 (Z ailesinin geçerliliği):** (a) sızıntı: P2 eklemelerinde, Z dünyalarının gerçek periyottaki katlanmış S/N'sinin
  medyanının verininkine oranı ≤ 0.5 olan ekleme oranı ≥ 0.9. (b) alet korunumu: P1 serilerinde tek darbe en büyük kutu
  S/N'sinin veri ile Z dünyalarındaki dağılımları için KS p ≥ 0.01 (havuz).
- **P6 (gerçek, Lovell Crab):** 4 dosyada en iyi aday periyodu 33.74 ms'nin ya da harmoniklerinin %0.5 yakınında **ve**
  genel p < 0.05 olan dosya sayısı ≥ 3. (Crab periyodu Ocak 2017 için ν ≈ 29.64 Hz alındı; bu değer bellekten yazıldı ve
  doğrulanmadı. %0.5 tolerans bu belirsizliği kapsamak için seçildi.)

## Raporlama

Tutmayan kapılar olduğu gibi yazılır; eşikler ve sabitler sonuç görüldükten sonra değiştirilmez. Riptide karşılaştırması
yapılmadı (indirme gerektirir).

## Uygulama notu (20 Kasım 2026, hiçbir kapı sonucu görülmeden)

Birim testleri sırasında (tek sentetik seri, kapı tohumları kullanılmadı) kırmızı gürültünün uzun periyot oktavlarını
boğduğu görüldü. Bu yüzden her oktavda seyreltmeden sonra P_oktav_asgari/2 pencereli kayan medyan çıkarılıp seri yeniden
normalleniyor. Aynı işlem Z dünyalarına da uygulanıyor. P6 ayrıntıları: Z permütasyonu, dedispers edilmiş 21 serinin
(DM 0–100, adım 5; adım içi en büyük kayma 2.4 örnek) hepsine aynı uygulanır; S/N DM'ler üzerinden en büyüğüdür; periyot
aralığı 20 ms – 2.56 s (7 oktav); dosya başına 40 Z dünyası. Kapılar, eşikler ve tohumlar değişmedi.

## Düzeltme 2 (20 Kasım 2026, P6'nın hiçbir sonucu görülmeden)

İlk P6 koşusu, hiçbir çıktı üretmeden durduruldu: 21 DM × 7 oktav × 41 dünya dizüstünde günler sürüyordu. P6 için DM adımı
10'a (11 DM; adım içi en büyük kayma 4.8 örnek = 3.7 ms) ve dosya başına Z dünyası 20'ye (en küçük genel p 1/21 < 0.05)
indirildi. P1–P3 sabitleri (40 Z dünyası) değişmedi. Koşular Colab'da çok çekirdekle de yapılabilir; kod aynı paketten
gelir (`araclar/colab_p43_hazirla.py`, `colab/periyodiklik_tek_hucre.py`) ve sonuçlar tohumla belirlenir. FFA'nın iç
indekslemesi hız için değiştirildi; kaba kuvvet testi ve MATLAB doğrulaması sonuçların aynı olduğunu gösteriyor.
