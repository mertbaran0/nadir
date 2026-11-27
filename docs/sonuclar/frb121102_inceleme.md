# FRB 121102 — katalog dışı adayların incelemesi (v2)

Tarih: 9 Kasım 2026 · Kod: `gercek/inceleme.py`, `gercek/gorsel.py` · Galeri (yerel, git'te değil):
`data/gercek/inceleme/galeri.html` — `python gercek/inceleme.py` ile yeniden üretilir.

**Sürüm:** v2 = 10. daldaki S/N düzeltmesinden sonra (aday_ara σ'yı artık yalnız tüm kanalların katkı verdiği bölgeden
alıyor). v1 tablosu (20 aday) git geçmişinde; v1 → v2: 14 aday ortak, 5 yeni, 6 düştü (eşiğin kıyısındakiler).

Aday sınıflandırıcının (rapor `frb121102.md` §6) saatte ≤ 1 yanlış alarm eşiğinde kabul edip yayımlanmış katalogda
bulunmayan 19 aday. Her biri için:

- **Darbe-komşu oranı (sayısal):** standartlaştırılmış özellik uzayında en yakın 5 komşudan kaçının, aynı günün
  katalogla eşleşen kabul edilmiş darbesi olduğu (öbürleri o günün ters adayları = kesin yanlış). 1 = tümü darbe.
- **Görsel izlenim (NİTEL — Claude'un dinamik tayf panellerine bakışı; fiziksel kanıt DEĞİL, proje kuralı):**
  adayın DM'inde dedisperse edilmiş dinamik tayfta dikey, dar, bant-sınırlı yapı → "darbe benzeri"; yatay bant, yavaş
  geniş dalgalanma ya da kesik dar bant çizgileri → "parazit benzeri"; ikisi de seçilemiyorsa "belirsiz".

| Gün | t (s) | DM | W (ms) | S/N | Puan | Darbe-komşu | Görsel izlenim (kanıt değil) |
|---|---|---|---|---|---|---|---|
| 57644 | 2852.28 | 564.3 | 5.9 | 7.7 | 1.000 | 0.6 | darbe benzeri (yanında ayrı yatay parazit çizgisi) |
| 57644 | 3286.18 | 545.7 | 65.5 | 10.8 | 1.000 | 0.0 | parazit benzeri |
| 57644 | 3286.92 | 536.6 | 65.5 | 14.3 | 1.000 | 0.0 | parazit benzeri |
| 57644 | 3287.40 | 456.1 | 65.5 | 14.0 | 1.000 | 0.0 | parazit benzeri |
| 57644 | 3297.00 | 637.4 | 29.5 | 9.8 | 1.000 | 0.0 | parazit benzeri |
| 57644 | 3298.34 | 586.8 | 44.6 | 11.0 | 1.000 | 0.0 | parazit benzeri |
| 57644 | 3486.33 | 464.2 | 65.5 | 19.8 | 1.000 | 0.0 | parazit benzeri (yatay bantlar, yavaş taban) |
| 57644 | 4527.04 | 566.6 | 3.9 | 6.9 | 1.000 | 0.6 | darbe benzeri |
| 57644 | 5803.40 | 535.6 | 19.7 | 8.4 | 1.000 | 0.2 | parazit benzeri |
| 57644 | 5838.83 | 535.3 | 44.6 | 11.1 | 1.000 | 0.0 | parazit benzeri |
| 57645 | 127.92 | 567.2 | 5.9 | 7.3 | 0.993 | 0.6 | darbe benzeri |
| 57645 | 931.81 | 572.2 | 1.3 | 6.6 | 0.966 | 0.2 | belirsiz (çok ince, zayıf) |
| 57645 | 1373.98 | 564.5 | 2.0 | 7.7 | 0.967 | 0.4 | belirsiz (ince, zayıf dikey çizgi) |
| 57645 | 2226.55 | 565.8 | 3.9 | 7.1 | 0.996 | 0.8 | darbe benzeri |
| 57645 | 3560.62 | 570.5 | 2.0 | 6.9 | 0.958 | 0.2 | belirsiz (çok ince, zayıf) |
| 57645 | 3582.53 | 570.5 | 5.9 | 8.0 | 0.997 | 1.0 | darbe benzeri (belirgin, bant-sınırlı) |
| 57645 | 3657.56 | 565.2 | 9.2 | 9.2 | 0.997 | 0.2 | darbe benzeri (yanında yatay parazit) |
| 57645 | 3990.70 | 599.5 | 3.9 | 15.2 | 0.978 | 0.0 | parazit benzeri (kesik dar bant çizgileri) |
| 57645 | 4511.48 | 568.2 | 2.6 | 6.0 | 0.962 | 0.6 | belirsiz |

## Özet

- **Parazit benzeri 9:** 8'i geniş (≥ 19 ms), DM'leri arama aralığına dağılmış, darbe-komşu oranı ≤ 0.2 — aynı türden
  geniş/yavaş olaylar (57644'te 3286–3298 s kümesi, 3486 s, 5803–5839 s); 9.'su 57645 3990.7 s (dar bant çizgileri).
- **Darbe benzeri 6,** hepsi DM 564–571 (FRB 121102'nin DM'i). **Belirsiz 4,** hepsi DM 564–573, S/N 6.0–7.7.
- Yani DM penceresindeki 10 adayın 10'u da darbe benzeri ya da belirsiz; parazit benzerlerin hiçbiri pencerede değil.

## Bu ne demek (dikkatli okuma)

1. **Hipotez:** yayımlanmış katalogun kaçırdığı ~6–10 zayıf darbe olabilir. Doğrulama raporu
   (`frb121102_dogrulama.md`): ampirik boş dağılımla DM kümelenmesi P ≈ 5e-7; keşifsel karışım tahmini zayıf adayların
   çoğunun gerçek olduğuyla uyumlu. Tek tek doğrulanmadı; makalede "aday" olarak yazılmalı. Doğrulama için bağımsız bir
   araçla (Heimdall/PRESTO) yeniden arama ve mümkünse katalog yazarlarının görüşü gerekir.
2. **Sınır (önemli):** parazit benzeri 9 aday doğruysa, sınıflandırıcının ileri veride gerçek yanlış alarm hızı ≈ 9 / 3.2
   sa ≈ 2.8 / saat — ters kontrolün ölçtüğünün (2 aday, ≤ 1 / saat) yaklaşık 4 katı. Ters zaman kontrolü bu verideki
   **geniş/yavaş parazit olaylarını** ileri ve ters yönde farklı aday ürettiği için temsil etmiyor; sınıflandırıcı da bu
   türü (genişlik ≥ 19 ms) ayıramıyor. Raporlanan geri kazanım (%60) bu düzeltmeyle birlikte verilmeli.
3. Bu inceleme sınıflandırıcıyı ya da eşiği **değiştirmek için kullanılmadı**. Geniş/yavaş parazit için önlem bir sonraki
   adımın (beyin fırtınası) konusu; yeni bir kör sınavla denenmeli.
