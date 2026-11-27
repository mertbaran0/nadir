# 34. Dal — Ayna arama kontrolü: SONUÇ

Tarih: 18 Kasım 2026 · Ön kayıt: `docs/superpowers/specs/2026-11-18-ayna-arama-design.md` (bb16254). Kod: `gercek/ayna_kontrol.py`,
`gercek/pencere_lovell.py` (`_bayrak`, `odak(ayna=True)`); test `testler/test_pencere_lovell.py::test_ayna_arama_*`.
Ham çıktı `data/lovell/pencere/ayna.json`.

**Yeniden üretim:** 80 eklemenin 80'inde 33. daldaki klasik arama bayrağı birebir yeniden üretildi (eklemeler aynı).

| Ters süpürme, S/N 60 | dedektör | klasik arama | ayna arama | ayna, eklemesiz kesitte yanlış bayrak |
|---|---|---|---|---|
| Ön ölçüm (8 dosya) | 40/40 | 0/40 | 40/40 | 1/40 |
| **Sınama (23 dosya)** | **40/40** | 1/40 | **40/40** | 0/40 |

**A1 (≥ 36/40): TUTTU.** Ön kayıttaki cümle yazılır: **N3c büyük ölçüde temsilin yönden bağımsızlığıyla açıklanır.** Zamanda
ters çevrilmiş veride çalışan donmuş klasik arama, dedektörün yakaladığı her ters süpürmeyi yakaladı; dedektörün yalnız kendisinin
bulduğu ters süpürme yok (McNemar p = 1.0).

## Yorum (beyin fırtınası "kör doğrulama", docs/beyin-firtinalari.md)

- **Pozitif kontrol olarak:** dedektör negatif DM kavramını hiç bilmeden, yalnız normal veriyi öğrenerek, fizikçinin elle
  yazacağı özel aramayla aynı sonucu aldı (80/80'e karşı 80/80). Kör değil.
- **Üstünlük iddiası olarak:** yok. Ters süpürme için "dedektör aramanın göremediğini görür" denemez; doğru cümle "bilinen bir
  kör noktayı, o kör nokta için yazılmış özel aramayla aynı başarıda, ayrı kod yazılmadan kapatır".
- Asıl üstünlük sorusu (şablonu olmayan türler, çoklu özel aramanın deneme çarpanı) ayrı ve ön kayıtlı bir deney ister; şu an
  kanıtsızdır (dizi türünde dedektör zayıf).
