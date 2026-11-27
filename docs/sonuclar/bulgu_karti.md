# B2 / 6c / bilinmeyen dedektörü — Bulgu kartı: sonuç

Tarih: 25 Kasım 2026. Mühendislik adımı. Daha önce ön kayıtla sınanmış iki yöntem (ayırıcı tanı 21/37, bilinmeyen dedektörü
30/34) canlı motorun bulgu kartında birleştirildi. Yeni bilimsel iddia yok; kalibrasyon aşağıda ayrıca doğrulandı.

Kod:
- `moduller/rf/bilinmeyen_kart.py`,
- `moduller/rf/tani.py` (`dislama_raporu`),
- `moduller/rf/parca_cekirdek.py`,
- `arayuz/canli.py` (`bilinmeyen_alet`).

Testler: `testler/test_bilinmeyen_kart.py` (5).

## Kartta artık ne var (aday başına)

1. **Kova ve dağılım:** çekirdek döngüsü; BİLİNMİYOR yarışır.
2. **Ayırıcı tanı:** H1–H4 ve BİLİNMİYOR sonsalları, yapılan testler, alet başına olabilirlik tablosu (Arecibo ya da
   Lovell).
3. **Dışlama raporu (yeni):** kazanmayan her hipotez için, sonucu o hipotez altında en olası hipoteze göre en az iki kat daha
   az olası kılan testler. Örnek: "H2 parazit değil: dm0 = hayır (olabilirlik 0.20, en yüksek 0.59)". Karar verilmez,
   gerekçe gösterilir ("şunlar dışındakiler hayatta kalamadı").
4. **Bilinmeyen dedektörü (yeni):**
   - Kalibre p ve saatlik yanlış alarm hızı; p < 0.01 ise "olağan dışı" işareti.
   - İki temsil kullanılır: ham çok ölçekli pencere ve DM–zaman. Birleşik p = min(1, 2·min(p_X, p_Y)) (Bonferroni).
   - "Normal" yalnız sıfır dünya A pencereleriyle öğrenilir, B ile kalibre edilir.
   - Aday penceresi eğitimdekiyle aynı zincirle çıkarılır.

## Kalibrasyon doğrulaması (C sıfır dünyaları; eğitimde ve kalibrasyonda kullanılmadı)

| Model | C pencere | p < 0.05 | p < 0.01 | Ortalama p |
|---|---|---|---|---|
| Lovell | 1 488 | 0.040 | 0.007 | 0.65 |
| Arecibo 57644 | 1 440 | 0.028 | 0.006 | 0.64 |
| Arecibo 57645 | 1 440 | 0.035 | 0.007 | 0.62 |

Üçü de kalibre. Bonferroni birleşimi yüzünden beklendiği gibi hafif tutucu.

**Eklenen türlerde p < 0.01 oranı (betimleyici; S/N 15–120 karışık, N3 pencereleri):**

| Model | bilinen | dizi | ters | ton | trombon |
|---|---|---|---|---|---|
| Lovell | 0.68 | 0.37 | 0.85 | 0.87 | 0.72 |
| Arecibo 57644 | 0.46 | 0.40 | 0.50 | 0.61 | 0.48 |
| Arecibo 57645 | 0.50 | 0.51 | 0.51 | 0.75 | 0.51 |

Bunlar 30/34. dalların ön kayıtlı sonuçlarının yerini almaz: o sınamalarda dedektör, hedefli aramadan genel olarak iyi
değildi. Buradaki PCA temel çizgisi, kartta yerel olarak (GPU'suz) çalışan sürümdür.

## Uçtan uca deneme

Lovell dosyası, ilk 8 s'lik parça; 7 s sürdü. En güçlü aday: t = 7.88 s, DM 560, S/N 13.5.
- **Tanı:** H1.
- **Dışlama:** H2 (dm0 = hayır, tek kanal = hayır, kimlik = evet), H3 (sınır = hayır), H4 (dm0 = hayır, kimlik = evet).
- **Dedektör:** p = 0.029 (DM–zaman p = 0.015, ham p = 0.50).

## Sınırlar

- Modeller büyük (her biri ≈ 52 MB) ve git'e girmez. `egit_kaynaktan(alet)` kaydedilmiş sıfır dünya pencerelerinden yaklaşık
  75 s'de yeniden kurar.
- Yalnız eğitildiği alette ve aynı ön işlemeyle geçerlidir. Yeni bir alette önce o aletin sıfır dünya pencereleri çıkarılmalıdır
  ("tanı mantığı evrensel, kalibrasyon yerel").
- Dedektör bir sınıflandırıcı değildir. Düşük p "sıfır dünyalarda bu kadar alışılmadık bir pencere nadirdir" demektir;
  ne olduğunu söylemez.
