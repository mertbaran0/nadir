# Triyaj yöneticisi — tavan ölçümü (beyin fırtınası 4)

Ön kayıt (dünyaların analiz sonuçlarından önce commit edildi): `docs/superpowers/specs/2026-11-10-triyaj-tavan-design.md`. Kod: `gercek/triyaj_tavan.py`. Soru: yanlış alarm bütçesini 8 saniyelik parçaların riskine göre (yeşil %80 / sarı %15 / kırmızı %5) dağıtan bir kâhin, tek küresel eşiğe göre en fazla kaç katalog darbesi daha bulur? Risk ve eşikler bilerek fazla iyimser seçildi (üst sınır).

| Gün | Parça (yeşil / sarı / kırmızı) | Küresel eşikte yanlış alarm payı (yeşil / sarı / kırmızı) | Taban | Kâhin | Kazanç |
|---|---|---|---|---|---|
| 57644 | 596 / 112 / 38 | 4% / 4% / 92% | 42 | 46 | +4 |
| 57645 | 555 / 104 / 35 | 62% / 33% / 4% | 64 | 65 | +1 |

**Toplam:** taban 106, kâhin 111, kazanç **+5** darbe (sınır ≥ 5) → **DENEY TASARLA**.

Kazanç bir üst sınırdır: gerçek bir yönetici riski aynı dünyalardan göremez ve eşiklerini katalogla seçemez.
