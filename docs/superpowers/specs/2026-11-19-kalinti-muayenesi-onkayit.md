# 42. Dal — Kalıntı muayenesi: ön kayıt

Tarih: 19 Kasım 2026. **M1–M4'ün hiçbir sonucu görülmeden yazıldı ve commit edildi.** Tasarım:
`docs/superpowers/specs/2026-11-19-kalinti-muayenesi-design.md` (5b). Kod: `cekirdek/kalinti_muayene.py`,
`moduller/rf/kalinti_karo.py`, `gercek/kalinti_muayene.py`.

## Sabitler

- Karo: 1 s × 8 alt bant; istatistikler güç fazlası, basıklık, sıfır-DM kutu S/N, ACF tepesi.
- "Hasta mı" haritası: alt bant/istatistik başına 40 C-dünyasının (kimlik 9–48) havuzlanmış deneysel p'si, Fisher.
  Olay haritası: alt bant içi sağlam z → normal p, Fisher. BH q = 0.05. Genel p: en küçük hasta karo p'sinin, her sıfır
  dünyanın diğerlerine göre en küçük p'sinden oluşan dağılıma göre deneysel p'si (40 dünya → en küçük 1/41).
- Parmak izi: R, F, C (Y üzerinde), Z (acf üzerinde); sınıf: sıfır dünya bölgelerindeki (20 bölge, aynı seçim kuralı)
  oranların 5. yüzdeliğinden küçükse "bozuldu", 25. yüzdeliğe eşit ya da büyükse "korundu", arası "belirsiz".
- Kitaplık: H-darbe (bilinen), H-periyodik (dizi), H-dar-bant (dar_ton), H-anlik-genis (anlik_genis), H-civilti (trombon,
  ton), H-gurultu (sıfır dünya bölgeleri), BİLİNMİYOR. Tablolar: tür başına 30 ekleme (S/N log-düzgün 20–80, tohum 4242+i),
  Laplace.
- Sentetik alet: 64 kanal (Arecibo geometrisi), 16 s; kanal başına gürültü düzeyi, 3 dar bant parazit, 4 anlık geniş bant
  sıçrama, yavaş taban, 4 ölü kanal (`sentetik_arka_plan`).
- M2–M4: tür başına 20 ekleme, S/N 30, tohum 777; bölge eşleşmesi: eklemenin zamanı bölge aralığının ±0.5 s içinde.

## Kapılar

- **M1 (kalibrasyon):** 20 tekrar (tohum 1000–1019), bir C-dünyası "veri", 40 dünya sıfır. TUTAR ⇔ genel p'lerin ayrık
  düzgün dağılıma KS p ≥ 0.01 **ve** herhangi bir hasta karo çıkan tekrar sayısı ≤ 3/20.
- **M2 (güç):** gökyüzü benzeri türler (bilinen, dizi, trombon, ton, ters) havuzunda genel p < 0.05 oranı ≥ 0.5.
  Parazit türlerinde (dar_ton, anlik_genis) olay bölgesi bulunma oranı ≥ 0.8 (her biri). İkisi birlikte → TUTAR.
- **M3 (teşhis doğruluğu):** kitaplık türlerinde, bulunan bölgelerde en olası teşhisin doğru hipotez olma oranı (havuz)
  ≥ 0.6.
- **M4 (körleştirilmiş yeniden keşif):** "ters" eklemelerinde, bulunan bölgelerin en olası teşhisinin bir kitaplık hipotezi
  (H-gurultu dahil) olup sonsalının ≥ 0.8 olma oranı ≤ 0.2 **ve** "ters" bölgelerinde ortalama BİLİNMİYOR sonsalı,
  kitaplık türlerindekinden büyük.
- **M5 (gerçek, betimleyici):** Lovell dosyalarında muayene; iddia yok.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır; eşikler ve sabitler sonuç görüldükten sonra değiştirilmez. Klasik arama ile
karşılaştırma betimleyicidir.

## Düzeltme (19 Kasım 2026, sonuç görülmeden)

İlk koşu, sonuç üretmeden çöktü: `gercek.dunya.permutasyon` yalnız 44 dünya tanımlıyor; yukarıdaki "kimlik 9–48" imkânsız.
Düzeltme: 40 C-dünyası kimlik 5–44; M1'de "veri" olarak dünya 4, sıfır olarak 5–44. Başka hiçbir sabit değişmedi; çöken
koşudan hiçbir sayı görülmedi (çıktı dosyası yazılmadı).
