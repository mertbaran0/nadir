# Kimlik ekseni ve yan bantlar — ileri verinin kendi yanılma hızı (19. dal; KEŞİF)

Yöntem ön kaydı: `docs/superpowers/specs/2026-11-12-kimlik-yan-bant-design.md`. Kaynak: beyin fırtınası 6 (kullanıcının "kimlik" fikri). Kod: `gercek/yan_bant.py`.

**Bu iki günde uygulama keşif niteliğindedir:** yöntem, sorun bu veride görüldükten sonra tasarlandı. Doğrulayıcı kullanımı yeni veride olacak.

**Kapsam.** Sınıflandırıcı 18. dalın CNN'i (iki kanal); eşik B dünyalarında saatte ≤ 1 yanlış alarm.
- Kimlik bölgesi K = DM 540–600.
- Yan bantlar Y = 455–530 ve 610–645.

## Ölçümler

| Ölçü | Değer |
|---|---|
| Taşıma oranı r (aynı eşiği aşan sıfır dünya adaylarında K / Y) | 20 / 25 = 0.80 |
| Katalogla eşleşen gerçek darbelerden Y'de olan (sızıntı) | 1 |
| İleri veride Y'de kabul edilen aday | 9 (%90 aralığı 4.7–15.7) |
| Sıfır dünya hızına göre ileride Y'de beklenen | 1.57 |
| **Karşılaştırma (Poisson)** | 9 ≥ 1.57 olasılığı **4 × 10⁻⁵** |
| İleri verinin yan bantlardan kestirilen yanlış hızı | ~5.1 / saat (sıfır dünyalarda 1.0) |
| K'de beklenen yanlış μ_K | 7.2 (%90: 3.8–12.6) |
| K'deki katalog dışı kabul edilmiş aday | 86 |
| Yan bant q ≤ 0.05 olan katalog dışı aday ("destekli") | 60 |
| Bunlardan Hewitt ve ark.'nın ayrıca bulduğu darbelerle çakışan (±0.5 s) | 16 |

**Karar kuralına göre (keşif).** İleri verinin yan bant hızı, sıfır dünya hızıyla bağdaşmıyor (p = 4 × 10⁻⁵). Bu nedenle bu veride aday anlamlılığı yalnız yan bant q'suyla verilmelidir. 15. ve 18. daldaki sıfır dünya q değerleri bu veride iyimserdir.

Yorum: `yan_bant_yorum.md`.
