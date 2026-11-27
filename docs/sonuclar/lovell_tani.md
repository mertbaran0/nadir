# 37. Dal — Ayırıcı tanının Lovell kalibrasyonu: SONUÇ

Tarih: 18–19 Kasım 2026 · Ön kayıt: `docs/superpowers/specs/2026-11-18-lovell-tani-design.md` (b5b6dc9). Kod: `gercek/lovell_tani.py`;
tablo `moduller/rf/tani_olabilirlik_lovell.json`; ham çıktı `data/lovell/tani/sonuc.json`. Karar (beyin fırtınası, kullanıcı):
**tanı mantığı evrensel, arka plan kalibrasyonu yerel** — testler ve tanımlar 36. dalla aynı, yalnız olabilirlik tablosu Lovell'in
kendi G (liste darbeleri) ve S (d1–d4 sıfır dünya adayları) kümelerinden.

| Ölçüt (dosya grubu çapraz doğrulaması) | Eşik | Sonuç | |
|---|---|---|---|
| T1 gerçek darbeler H1 | ≥ 0.80 | **25/25 = 1.00** | TUTTU |
| T2 sıfır dünya adayları H1 | ≤ 0.20 | **14/85 = 0.165** | TUTTU |
| Emniyet supabı (dm0 ayırt edici mi) | fark ≥ 0.10 | dm0 "evet": G 0.40, S 0.91 → fark 0.51 | **(a) kalır** |

Test başına "evet" payları (G / S): kimlik 1.00 / 0.16 · sınır 0.00 / 0.06 · dm0 0.40 / 0.91 · tek kanal 0.00 / 0.00.

## Yorum

- Arecibo tablosuyla Lovell'deki gerçek darbe (lovell_000, S/N 16) "parazit" teşhisi alıyordu; Lovell tablosuyla **H1, 0.64**.
  Aynı dosyadaki katalog dışı S/N 6 adayı **H4 (gürültü), 0.71**.
- dm0 Lovell'de kör değil, ama Arecibo'dakinden farklı çalışıyor: gerçek darbelerin %40'ında da "evet" (ham ortak zemin).
  Yerel tablo bunu öğreniyor; tanımı değiştirmeye (b) gerek kalmadı.
- **Sınırlar:** G küçük (25; ön ölçüm grubunda yalnız 5). Ayrımın büyük kısmını "kimlik" testi (kaynağın bilinen DM aralığı)
  taşıyor; kaynağı bilinmeyen bir taramada bu test yoktur ve ayrım zayıflar. T2'nin tuttuğu Arecibo'da tutmamıştı (0.30);
  aletler arası fark betimleyicidir. NADİR'de Lovell dosyalarında tablo kendi kalibrasyon verisinde kullanılıyor (örneklem içi).

---

# 63. dal (F6) — Tanıya karşı yalnız-DM taban çizgisi (sonuç, 26 Kasım 2026)

Ön kayıt: `docs/superpowers/specs/2026-11-26-yalniz-dm-f6-onkayit.md` (154b3bb; Lovell eşleştirmesi hesaplanmadan). Kod:
`gercek/yalniz_dm.py`, test `testler/test_yalniz_dm.py` (4). Çıktı: `data/tani_dm/F6.json`.

| | n | ikisi "gerçek" | b (taban evet, tanı değil) | c (tanı H1, taban hayır) | McNemar P (iki yönlü) |
|---|---|---|---|---|---|
| Lovell G (gerçek) | 25 | 25 | 0 | 0 | 1.0 |
| Lovell S (sıfır dünya) | 85 | 14 | 0 | 0 | 1.0 |
| Arecibo G (betimleyici) | 119 | 111 | 7 | 0 | 0.016 |
| Arecibo S (betimleyici) | 54 | 16 | 4 | 0 | 0.125 |

**L1** (S'de P < 0.05 ve b > c; G'de b − c ≤ 1): **TUTMADI** (öngörüldüğü gibi).

## Yorum

- Lovell'de tanı, 110 adayın **her birinde** kimlik (DM) testiyle aynı kararı verdi: öteki testler (sınır, zero-DM, tek
  kanal) bu veride hiçbir kararı değiştirmedi. Ayrımın tamamı DM kesmesinden geliyor.
- Arecibo'da tanı DM kesmesinden 4 sıfır dünya adayını daha eledi (anlamlı değil) ama 7 gerçek darbeyi kaybetti (P = 0.016):
  bu veride DM kesmesinden kötü bir takas.
- Sonuç: tanının bu verilerdeki katkısı ayırt edicilik değil; hangi açıklamanın hangi testle elendiğini yazan dışlama raporu.
  Bilinen DM'i olmayan yeni kaynaklarda kimlik testi yoktur; orada öteki testlerin ne yaptığı ölçülmedi.
- MATLAB: `matlab/yalniz_dm_capraz.m` (girdi `data/tani_dm/`; 26 Kasım, kullanıcı): **GEÇTİ** — dört tabloda sayımlar aynı,
  McNemar P en büyük fark 3.5e-18, L1 = 0.
