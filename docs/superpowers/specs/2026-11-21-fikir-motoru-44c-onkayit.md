# 44c. Dal — Fikir motoru: bütçesiz tam sınama (ön kayıt)

Tarih: 21 Kasım 2026. **44'ün sonuçları görüldükten sonra, 44c'nin hiçbir sonucu görülmeden yazıldı.** 44'te betimleyici
olarak görülen yaklaşım ("dört sınanabilir şablonun hepsi sınanır, kabul edilenlerden en büyük kazançlı seçilir") burada
doğru çoklu karşılaştırma eşiğiyle, **yeni tohumlarla** kapı olarak sınanır. Önceki: `2026-11-20-fikir-motoru-onkayit.md`,
`docs/sonuclar/fikir_motoru.md`.

## Değişiklikler (yalnız bunlar)

1. Her bölgede dört sınanabilir şablon (T1 a > 0, T1 a < 0, T2, T3) sınanır; kural motoru kullanılmaz.
2. Sıfır dünyalar: C ailesinin 80 dünyası, d5–d44 (blok içi ters) ve n5–n44 (blok içi ters değil; `gercek.dunya`).
   Deneysel p'nin en küçük değeri 1/81 = 0.0123.
3. Kabul: p ≤ α/4 = 0.0125 (Bonferroni, dört şablon). Karar şablonu: kabul edilenler arasında en büyük kazançlı olan; kabul
   yoksa "açıklanamadı" (BİLİNMİYOR).

Şablonlar, bölge seçimi (4.5 s blok), sentetik alet, S/N 30 ve doğru şablon eşlemesi 44'teki gibi.

## Kapılar

- Tohumlar: sıfır 46000–46049; eklemeler 46100 + 100·tür_sırası + i (i = 0…19); tür sırası 44'teki gibi (bilinen, ters, ton,
  trombon, dizi, anlik_genis, dar_ton).
- **G1 (yanlış keşif):** 50 sıfır bölgede herhangi bir şablonun kabul edilme oranı ≤ 0.10.
- **G2 (körleştirilmiş yeniden keşif):** ters, ton, trombon, dizi (20'şer) bölgelerinde karar şablonunun doğru olma oranı
  (havuz) ≥ 0.8.
- **G3 (parazit):** anlik_genis ve dar_ton (20'şer) bölgelerinde herhangi bir şablonun kabul edilme oranı ≤ 0.10.
- **G4 (korunum):** tüm uydurmalarda ≤ 1e-9.
- Betimleyici: bilinen (kontrol); tür başına doğruluk; bulunan parametreler.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır; 44'ün satırları silinmez.
