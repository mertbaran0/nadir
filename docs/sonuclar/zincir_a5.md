# 80. dal — Zincir adım 5: A5 fikir motoru, açıklanamayan bölgelerde

Ön kayıt: `docs/superpowers/specs/2026-12-11-zincir-a5-onkayit.md` (commit 9913d5d, sonuçtan önce).
Kod: `gercek/zincir_a5.py`. Test: `testler/test_zincir_a5.py` (4/4). Çıktı: `data/zincir80/sonuc.json`.

## Ana analiz (64 kanal grubu; 11 Aralık, 09:30–15:01)

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| F1 sıfırda yanlış kabul | Bin(48, 0.05) fazlalık P ≥ 0.01 | 1/48 bölge (T2), P = 0.91 | **TUTTU** |
| F2 pozitif denetim | doğru karar şablonu ≥ 0.8 | 17/20 = 0.85 (ters 8/10, dizi 9/10) | **TUTTU** |
| F3 korunum | < 1e-9 | 2.2e-16 | **TUTTU** |
| F4 sağlamlık (tam çözünürlük) | 16 kararın ≥ 15'i aynı | 16/16 | **TUTTU** |

Yanlışlar:

- **Sıfır bölgede tek kabul:** dosya 57625_19751…000026, dünya 43, t = 28.85 s. Kabul edilen şablon T2 (ton), p = 1/81.
  Bu, 81'lik p tabanının kendisidir.
- **Bulunamayan iki ters:**
  - 57636_41276…000017 (d29): T1+ p = 0.025, T1− p = 0.16. Hiçbir şablon kabul edilmedi.
  - 57758_12646…000023 (d30): T3 p = 0.025. Hiçbir şablon kabul edilmedi.
  - Bu iki bölgede karar "açıklanamadı" oldu. Yanlış bir şablon seçilmedi.
- **Yanlış şablon seçilen tek dizi:** 57781_65987…000010 (d31). T3 de kabul edildi (p = 1/81), ama karar kazancı daha büyük
  olan T1− oldu (680'e karşı 472). Kazançla seçim kuralı 44c'den değiştirilmeden kullanıldı.

**İleri bölge** (57758_12646…000023, t = 52.81 s; betimleyici): hiçbir şablon kabul edilmedi. p değerleri: T1+ 0.54,
T1− 0.22, T2 0.99, T3 0.037. Aday "açıklanamadı" olarak kalır; bu bir bulgu değildir.

Uyarılar:

- 80 sıfır dünyada p'nin tabanı 1/81 ≈ 0.0123, kabul sınırı ise 0.0125. Bu yüzden kabul, ancak bölgenin kazancı 80 sıfır
  dünyanın hepsini geçtiğinde olur. Bu, sert ama kaba bir kapıdır. 44c'de de aynıydı.
- Pozitif denetimde eklemelerin S/N değeri 30'dur, yani güçlüdür. Zayıf eklemelerde motorun duyarlılığı ölçülmedi.
- Bölgenin süresi, merkezi adayda tutmak için dosya kenarında kısalabilir (ör. t = 0.35 s'deki aday: 3383 örnek).

## Sağlamlık denetimi (tam çözünürlük; 11 Aralık, 16:58–17:18)

Dört bölge (ileri + T havuzundan ilk 3 K4) kanal indirmesiz, dört şablonla çalıştı. 16 kararın 16'sı seyreltilmişle aynı;
hiçbirinde kabul yok. Korunum ≤ 4.4e-16.

| Bölge | p (64 grup): T1+ T1− T2 T3 | p (tam): T1+ T1− T2 T3 |
|---|---|---|
| ileri 57758_12646…000023, t = 52.81 | 0.54 0.22 0.99 0.037 | 0.15 0.16 0.80 0.11 |
| sıfır 57611_38898…000003, d35 | 0.10 0.27 0.88 0.25 | 0.42 0.83 0.78 0.91 |
| sıfır 57636_41276…000017, d34 | 0.58 0.44 0.27 0.19 | 0.63 0.91 0.48 0.60 |
| sıfır 57636_41276…000017, d36 (dosya başı) | 0.30 0.36 0.086 0.41 | 0.59 0.42 0.98 0.94 |

Uyarı: F4 zayıf bir kapıdır. Dört bölgenin hepsi açıklanamayan ya da sıfır bölgedir, ve iki çözünürlükte de kabul yoktur.
"Kabul yok"ta uyuşmak kolaydır. Tek tek p değerleri çözünürlükle belirgin biçimde değişir; uyuşan yalnız kabul kararıdır.
Tam çözünürlükte pozitif denetim yapılmadı. Bu yüzden seyreltmenin duyarlılığı düşürüp düşürmediği sınanmadı.

Hızlandırma (commit 31c7e0b; ön kayıttan sonra, sonuçtan önce): `_hizala_topla` bloklu toplama ve bölge başına tek süreç.
Ana analizin bir bölgesi yeniden hesaplandı; kazanç, 80 sıfır kazancı, p ve parametreler bit bit aynı çıktı. Bu yalnız bir
uygulama değişikliğidir; analiz değişmedi. Tam çözünürlükte bölge başına süre 7.9 saat/şablondan yaklaşık 20 dakikaya (dört
şablon birlikte) indi.

## Çapraz doğrulama

`matlab/zincir80_capraz.m`. Sonuç (11 Aralık): **GEÇTİ** — p, kabul, karar şablonu, F1 (1/48, P 0.914742), F2 (17/20) ve F4 (16/16) MATLAB ile bağımsız olarak aynı.
