# 63. Dal (F6) — Ayırıcı tanıya karşı "yalnız DM" taban çizgisi (ön kayıt)

Tarih: 26 Kasım 2026. **Lovell'de aday bazında eşleştirilmiş karşılaştırma hesaplanmadan yazıldı.**

## Neden

Hakem raporu (C5, F6): Lovell'de kimlik testi (DM kaynağın bilinen aralığında mı) gerçek darbelerde 1.00, sıfır dünya
adaylarında 0.16 "evet" veriyor; birleşik tanının sıfır dünya H1 oranı 14/85 = 0.165. Tanının yalnız bir DM kesmesine ne
eklediği gösterilmedi.

## Önceden görülenler (dürüstlük notu)

- Lovell (37. dal): toplu oranlar görüldü. Kimlik "evet": G 25/25, S 14/85; tanı H1: G 25/25, S 14/85. **Aday bazında
  eşleştirme** (hangi adaylar ikisinde farklı) hesaplanmadı.
- Arecibo (21. dal, `hipotez.json`): bu ön kaydı hazırlarken aday bazında sayıldı. G (119): kimlik "evet" 118, tanı H1
  111; S (54): kimlik "evet" 20, tanı H1 16; tanı H1 olup kimlik "hayır" olan aday yok. Arecibo bu yüzden yalnız
  **betimleyicidir**.

## Yöntem (`gercek/yalniz_dm.py`)

- **Taban çizgisi:** aday "gerçek" sayılır ⇔ kimlik testi "evet" (Lovell'de 37. daldaki pencere, Arecibo'da 21. daldaki).
- **Tanı:** Lovell'de 37. dalın dosya grubu çapraz doğrulaması (`gercek.lovell_tani.degerlendir` ile aynı tablo ve
  `tani()`); Arecibo'da `hipotez.json` kararları.
- **Eşleştirme:** her aday için (tanı H1, taban "evet"). G ve S ayrı. Uyumsuz çiftler b = (taban evet, tanı değil),
  c = (tanı H1, taban hayır). Kesin iki yönlü McNemar (b, c).

## Kapı (Lovell)

- **L1:** tanı, sıfır dünya adaylarında taban çizgisinden anlamlı biçimde az "gerçek" der (S'de McNemar iki yönlü
  P < 0.05, b > c) **ve** gerçek darbelerde tabandan en çok 1 fazla kayıp verir (G'de b − c ≤ 1).
- Öngörü: **TUTMAZ** (toplu oranlar eşit).

## Makaleye yazma kuralı

- **L1 tutmazsa:** Results'ta "On Lovell the diagnosis separated real bursts from null-world candidates no better than the DM
  identity cut alone"; Discussion'da tanının bu veride ayırt edicilik değil, dışlama raporu (hangi açıklamanın neden elendiği)
  sağladığı yazılır. Arecibo betimleyicisi yanına eklenir.
- **L1 tutarsa:** tanının DM kesmesine eklediği (S'de b − c aday) yazılır.

## Çapraz doğrulama

Eşleştirme tablosu ve McNemar P değeri `matlab/yalniz_dm_capraz.m` ile yeniden hesaplanır (girdi: aday bazında 0/1 CSV).

## Sınırlar

- Örneklem küçük (G 25, S 85); güç düşük.
- Tanı tablosu kimlik testini de içerir; taban çizgisi tanının bir alt parçasıdır. Soru, öteki testlerin (sınır, zero-DM,
  tek kanal) ek ayrım sağlayıp sağlamadığıdır.
