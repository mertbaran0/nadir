# 33. Dal — Bilinmeyen dedektörü yeni bir alette (Lovell), S/N 60: SONUÇ

Tarih: 18 Kasım 2026 · Ön kayıt: `docs/superpowers/specs/2026-11-13-bilinmeyen-lovell-design.md` (commit 086965e; Ek A eşiği
90e7a7e, sınama grubu açılmadan). Kod: `gercek/pencere_lovell.py`, `gercek/hizli_pencere.py` (GPU; eşdeğer),
`colab/bilinmeyen_lovell_tek_hucre.py` (otokodlayıcı), `gercek/bilinmeyen_lovell_analiz.py`. Ham çıktı
`data/lovell/pencere/analiz_{on,sinama}.json`.

## Karar (sınama grubu: 23 dosya; asıl model otokodlayıcı; S/N 60)

| Ölçüt | Eşik | Sonuç | |
|---|---|---|---|
| N1 kalibrasyon | p ≥ 0.01 | C'de 0 eşik altı (B'de 2; p = 1.0) | **TUTTU** |
| N3a dört bilinmeyen tür | oran ≥ 0.858 | 121/160 = 0.756 (Wilson 0.684–0.816) | **TUTMADI** |
| N3b aramanın kaçırdığı | McNemar p < 0.05 | yalnız dedektör 39, yalnız arama 39; p = 0.55 | **TUTMADI** |
| N3c ters süpürme (en dar) | McNemar p < 0.05 | dedektör 40/40, arama 1/40; p = 1.8e-12 | **TUTTU** |

Tür başına (S/N 60, dedektör / arama): trombon 40/40, dizi **1/40** / 40, ters 40/40 / 1, ton 40/40 / 40, bilinen 40/40 / 40.
PCA aynı tabloyu verir (120/160; ters 40/40).

## Ne söylenebilir, ne söylenemez

- **Söylenebilir:** Arecibo'da betimleyici olarak görülen "ters süpürme S/N 60'ta yakalanır, klasik arama kaçırır" gözlemi,
  önceden yazılmış ölçütle, hiç ayar yapılmadan başka bir teleskobun verisinde doğrulandı (N3c). Kalibrasyon yeni alette de
  tuttu (N1).
- **Söylenemez:** "Dedektör genel olarak bilinmeyeni yakalar" (N3a, N3b tutmadı). Periyodik dizi S/N 60'ta neredeyse hiç
  yakalanmıyor (sınama 1/40; ön ölçüm 26/40 — gruplar arası büyük fark da kayda değer: eşik yakınında, kararsız).
- **Önemli sınır (hakem sorar):** ters süpürme negatif DM'li bir darbedir. DM–zaman kademesi −1000…+1000 DM'yi kapsadığı için
  onu görür; klasik arama yalnız pozitif DM'de (450–650) arar. Yani N3c "öğrenilmiş bir yabancılık" değil, büyük ölçüde
  **temsilin yönden bağımsız olmasının** sonucudur: negatif DM'leri de tarayan bir klasik arama da büyük olasılıkla bulurdu.
  Bu ölçülmedi; iddia "standart pozitif-DM hattının kör noktasını, türden bağımsız bir dedektör ayar yapmadan kapatır"
  biçiminde ve bu sınırla yazılmalıdır.

## Betimleyici

- S/N 30: yalnız ton (40/40) güvenle; diğer türler 0–2/40. S/N 120: hepsi (dizi 40/40).
- İleri veri: 868 pencerede 1 eşik altı (beklenen ~1.6). Katalog darbeleri: 3/20 (PCA 4/20) — dedektör bilinen FRB'ler için
  tasarlanmadı; arama onları zaten bulur.
- Hesap: pencere dışa aktarımı Colab G4 GPU'da 23 dk (işlemcide ~5–6 saat tahmini).

## Ek — 34. dal ayna arama kontrolü (18 Kasım 2026)

Yukarıdaki "ölçülmedi" sınırı ölçüldü (`docs/sonuclar/ayna_arama.md`): zamanda ters çevrilmiş veride donmuş klasik arama ters
süpürmelerin sınamada 40/40'ını buldu (dedektör 40/40). N3c büyük ölçüde temsilin yönden bağımsızlığıyla açıklanır.
