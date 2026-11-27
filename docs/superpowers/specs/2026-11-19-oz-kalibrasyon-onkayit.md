# 41. Dal — Kendini kalibre eden sıfır dünyalar: ön kayıt

Tarih: 19 Kasım 2026. **Bu belge S1, S2, S3 ve S4'ün hiçbir sonucu görülmeden yazıldı ve commit edildi.**
Tasarım: `docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md` (Bölüm B, B.6). Plan:
`docs/superpowers/plans/2026-11-19-oz-kalibrasyon.md`. Kod: `cekirdek/kalibrasyon_denetci.py`, `moduller/rf/sifir_aileleri.py`,
`gercek/oz_kalibrasyon.py`.

## Sabitler (değişmez)

- Dedektör: ön uç S/N kuralı (puan = S/N), SVD prizma temizleme; S2'de dondurulmuş Arecibo görüntü ağı (pA).
- Eşik: birincil aile C'nin eşik dünyalarında saatte 1 yanlış alarm (`esik_kur`).
- α = 0.01 (b ve c sınamaları). Sızıntı tavanı (a): (4, 80), yani S/N 8 ve 15 düzeylerinde toplam sızıntı oranı ≤ 0.05
  (15. dal S1 tanımı: eklemeli ≥ 6 ve eklemesizden ≥ 0.5 büyük).
- Alet bölgesi (b): DM kimlik penceresi (540–600) ve yan bantlar (455–530, 610–645) dışı, S/N ∈ [6, 7); gerçek veride
  katalog eşleşmeleri ve parlak ileri maskesi (S/N ≥ 15, ±2 s) çıkarılır.
- Aileler: C (kanal blok permütasyonu; Arecibo eşik d9–d20, denetim d21–d24), R (zaman tersi; tek dünya "ters").
- Fiziksel boş P (DM yan bantları) yalnız cetvel: sertifikayı değiştirmez; yan bant sayımı, C eşik dünyalarındaki
  eşik üstü yanlışların yan bant payıyla tüm DM aralığına taşınır.
- Hız aralığı: kalan ailelerin hız minimumu ile Poisson %95 üst sınırlarının (küme bazında da) maksimumu.

## Kapılar

- **S1 (Arecibo, retrospektif):** TUTAR ⇔ sertifika durumu "aralikli" ya da "yok" (sistem sorunu P'siz görür) **ve**
  P cetvelinin hız aralığı sertifikanın [alt, üst] aralığıyla kesişir. Durum "gecerli" ise ya da cetvel aralık dışındaysa
  TUTMADI. Not: Arecibo yan bandı 19. dalda keşif olarak görüldü; S1 doğrulayıcı değil, retrospektif bir sınamadır.
- **S3 (sentetik temiz):** TUTAR ⇔ durum "gecerli", hiçbir aile silinmedi, C ve R'nin hız aralıkları 1/sa'i kapsar
  (parametreler: 40 parça × 8 s, C eşik 8 dünya, denetim 4 dünya, aile başına 40 ekleme, tohum 41).
- **S4 (bozuk aile):** TUTAR ⇔ td ailesi (a) ile silinir ve C ile R silinmez.
- **S2 (Lovell, Colab):** TUTAR ⇔ dondurulmuş ağ (pA) eşiğinde sertifikanın [alt, üst] aralığı, hiç kullanılmamış
  d25–d32 dünyalarında ölçülen eşik üstü hızı kapsar. Aileler: C (eşik d9–d16, denetim d21–d24), R (zaman tersi).

## Ön koşul

R ailesinin sızıntısı (`s1_sizinti_r.csv`) S1 ve S4 koşmadan önce ölçülür; yoksa R için (a) "yok" yazılır ve bu
durum sonuç belgesinde açıkça belirtilir.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır; eşikler ve sabitler sonuç görüldükten sonra değiştirilmez.
