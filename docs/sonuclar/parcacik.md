# İkinci alan: CMS iki-müon verisinde kuark–karşı-kuark tümsekleri (17. dal)

Ön kayıt (zıt yüklü spektrum görülmeden commit edildi): `docs/superpowers/specs/2026-11-11-parcacik-design.md`. Veri: CERN Açık Veri kaydı 700 (CMS, 2010), `docs/veri/cms-dimuon.md`. Kod: `moduller/parcacik/`, `parcacik/deney.py`. Zıt yüklü olay: 63946.

## Eşik (olay karıştırma dünyalarından, %95 yüzdelik)

| Veri oranı | Olay | Eşik Z* | Sıfır dünyada en büyük z (medyan) |
|---|---|---|---|
| 1 | 63946 | 4.19 | 3.39 |
| 0.3 | 19184 | 4.89 | 3.54 |
| 0.1 | 6395 | 5.04 | 4.11 |
| 0.03 | 1918 | 5.70 | 4.04 |
| 0.01 | 639 | 6.65 | 4.48 |

**K1 — taze karıştırma dünyaları:** 40 dünyanın 5'i eşiği aştı (beklenen ~2); binom p = 0.048 → **TUTTU**.
**K2 — gerçek aynı-yüklü çiftler** (36054 olay): eşiği aşan tümsek 0 (sınır ≤ 1) → **TUTTU**.

## H10 — bilinen cevap (tüm zıt yüklü veri)

| Tümsek kütlesi (GeV) | z | Genişlik σ(ln m) | En yakın PDG | PDG kütlesi | Sapma | Karar |
|---|---|---|---|---|---|---|
| 3.100 | 256.6 | 0.010 | J/psi | 3.0969 | +0.10% | J/psi |
| 3.676 | 12.5 | 0.010 | psi(2S) | 3.6861 | -0.28% | psi(2S) |
| 9.426 | 41.0 | 0.010 | Upsilon(1S) | 9.4603 | -0.36% | Upsilon(1S) |
| 91.162 | 22.3 | 0.020 | Z | 91.1876 | -0.03% | Z |

**H10** (J/ψ, Υ(1S), Z bulunur ve doğru eşleşir): **KABUL**. Bulunan PDG parçacıkları: J/psi, Upsilon(1S), Z, psi(2S). BİLİNMİYOR tümsek: 0 (sahte beklentisi ~0.05).

## H11 — zayıflatma eğrisi (yalnız rapor; her oranda 20 rastgele alt örnek)

| Oran | Olay | Eşik | J/psi | psi(2S) | Upsilon(1S) | Upsilon(2S) | Upsilon(3S) | Z | BİLİNMİYOR (ortalama) |
|---|---|---|---|---|---|---|---|---|---|
| 0.3 | 19184 | 4.89 | 1.00 | 0.95 | 1.00 | 0.00 | 0.00 | 1.00 | 0.25 |
| 0.1 | 6395 | 5.04 | 1.00 | 0.20 | 1.00 | 0.00 | 0.00 | 0.65 | 0.10 |
| 0.03 | 1918 | 5.70 | 1.00 | 0.05 | 0.65 | 0.00 | 0.00 | 0.00 | 0.00 |
| 0.01 | 639 | 6.65 | 1.00 | 0.00 | 0.25 | 0.00 | 0.00 | 0.00 | 0.00 |

## Ç — aynı analiz çekirdek döngüsüyle (çekirdekte hiçbir değişiklik yok)

Bileşen sayısı 8; yeniden birleştirme hatası (en büyük) 2.3e-13 olay. Kovalar:

| Bileşen | Kütle (GeV) | z | En olası imza | Olasılık | BİLİNMİYOR payı | Kova |
|---|---|---|---|---|---|---|
| zemin |  |  | zemin | 1.00 | 0.00 | K3_yorumlandi_sinanmadi |
| tumsek | 3.039 | 32.6 | J/psi | 0.64 | 0.36 | K3_yorumlandi_sinanmadi |
| tumsek | 3.069 | 5.8 | J/psi | 0.67 | 0.33 | K3_yorumlandi_sinanmadi |
| tumsek | 3.100 | 256.6 | J/psi | 1.00 | 0.00 | K3_yorumlandi_sinanmadi |
| tumsek | 3.676 | 12.5 | psi(2S) | 0.99 | 0.01 | K3_yorumlandi_sinanmadi |
| tumsek | 9.426 | 41.0 | Upsilon(1S) | 0.98 | 0.02 | K3_yorumlandi_sinanmadi |
| tumsek | 10.010 | 9.8 | Upsilon(2S) | 0.59 | 0.00 | K3_yorumlandi_sinanmadi |
| tumsek | 91.162 | 22.3 | Z | 1.00 | 0.00 | K3_yorumlandi_sinanmadi |

Sınır: bu, eğitim amaçlı bir veri kümesidir (kaynak: tam fizik analizine uygun değil). Amaç yeni parçacık bulmak değil; aynı çekirdeğin bambaşka bir veri türünde bilinen cevabı bulup yanılma hızını kendisinin ölçtüğünü göstermektir.

Yorum (sonuçlar görüldükten sonra): `docs/sonuclar/parcacik_yorum.md`.
