# 48c. Dal — Biçim yarışında kalıntı öz-ilişki sınaması: rastgele yürüyüş "bilinmiyor"a (ön kayıt)

Tarih: 25 Kasım 2026. **Hiçbir 48c kapı sonucu görülmeden yazıldı.** Geliştirme tohumları ve sonuçları aşağıda açıkça
yazılıdır:
- seriler: 98000 + 1000·tür + i,
- sınama: 99000 + i,
- Monte Carlo: 99500 + i.

Kapı tohumları (88000–89999) hiç kullanılmadı.

## Neden

48'de (τ²_iç) sözlükte olmayan bir tür olan rastgele yürüyüş en sık "seviye" sanıldı:
- p ≤ 0.01 olan 121 yürüyüşten 60'ı "seviye", 27'si "bilinmiyor" çıktı.
- DL ile bu sayılar 16 ve 67 idi.

Bir yürüyüş örneği basamak ya da sürüklenmeye benzeyebilir. Ancak seçilen modelden sonra kalan kalıntılar ardışık olarak
ilişkilidir; gerçek bir biçim ve bağımsız gürültüde ilişkili değildir. Motorun ilkesi gereği, sözlüğün açıklamadığı yapı
"bilinmiyor"a gitmelidir.

## Yöntem

Seçilen model (sabit, sürüklenme, basamak c ya da tümsek [a, b)) sabit tutulur ve şu adımlar uygulanır:
1. **Ağırlıklı kalıntı.** z = M·(y·√w). Burada w = 1/(se² + τ²) ve M = I − X_w X_w⁺.
2. **Sınama istatistiği.** Gecikme-1 öz-ilişkisi r₁(z) = Σ z_t z_{t−1} / Σ z_t² (ortalaması çıkarılmış).
3. **Monte Carlo sıfırı.** 999 seri z* = M·ε, ε ~ N(0, I). p_oz = (1 + #{r₁* ≥ r₁})/1000. Tek yönlü: yalnız pozitif
   öz-ilişki.
4. **Karar.** p_oz < α = 0.05 ise sınıf "bilinmiyor" olur. Model ve uydurma kaydedilir; aday silinmez.

Model seçimi sabit tasarımla yok sayılır (en iyi c seçildiği için kalıntılar olduğundan az ilişkili görünür). Bu yüzden
sınama tutucudur. `bicim(..., oz_rng, oz_alfa=0.05)`; `oz_rng=None` 47a ve 48 davranışını aynen verir.

**Geliştirme sonuçları** (150 seri/tür, p ≤ 0.01 olanlar; "bilinmiyor" ya da doğru sınıf oranı, önce → sonra):

| α | Yürüyüş → bilinmiyor | Seviye | Sürüklenme | Kaybolan | Beliren |
|---|---|---|---|---|---|
| 0.01 | 0.24 → 0.37 | 0.82 → 0.82 | 0.95 → 0.94 | 0.66 → 0.64 | 0.64 → 0.63 |
| **0.05** | **0.24 → 0.46** | 0.82 → 0.79 | 0.95 → 0.91 | 0.66 → 0.62 | 0.64 → 0.61 |
| 0.10 | 0.24 → 0.56 | 0.82 → 0.74 | 0.95 → 0.86 | 0.66 → 0.60 | 0.64 → 0.58 |

α = 0.05 seçildi. Gerekçe: bu alışılmış sınama düzeyidir ve gerçek biçimlerdeki kayıp beklendiği gibi yaklaşık α'dır. Bu
bir ayar değil, sınamanın geçerliliğinin sonucudur.

## Sentetik üreteç

47a/48 ile aynıdır (`gercek/zaman_degisim.py nesne`, E = 20, NDOSYA deseni, τ_iç). Türler:
- yürüyüş (Δ/2 adımlı kümülatif toplam),
- seviye, sürüklenme, kaybolan, beliren (doluluk: kaybolan ve beliren).

Geçici tür az saptandığı için (geliştirmede 14/150) kapı dışında tutulur ve betimleyici olarak raporlanır.

## Kapılar (tür başına 300 seri; seri 88000 + 1000·tür + i, sınama 89000 + i, Monte Carlo 89500 + i; p ≤ 0.01 olanlar)

- **Y1 (kazanç):** Yürüyüşlerde "bilinmiyor" oranı aynı serilerde sınamasız orana göre en az **0.15** artmalı.
- **Y2 (bedel):** Dört gerçek biçimin birleşik doğru sınıf oranındaki düşüş ≤ **0.06** olmalı (α + pay).
- **Y3 (geçerlilik):** Gerçek biçimlerde, sınamasız sınıfı doğru olan seriler arasında öz-ilişki sınamasının p_oz < 0.05
  oranı ≤ **0.07** olmalı. Bu, doğru modelde sınamanın düzeyini tuttuğunu gösterir.
- **Y4 (korunum):** ≤ 1e-9.

## Çapraz doğrulama

MATLAB (`matlab/oz_capraz.m`) 5 sabit seride, verilen model tasarımıyla bağımsız olarak şunları hesaplar:
- ağırlıklı kalıntı z,
- r₁,
- aktarılan 999 ε örneğiyle p_oz.

Fark ≤ 1e-12, p_oz birebir aynı olmalı.

## Sınırlar

- 20 dönemde gecikme-1 sınamasının gücü sınırlıdır. Yürüyüşlerin yaklaşık yarısı hâlâ bir biçime atanabilir; tek bir
  örneğin gerçekten basamak olmadığını kanıtlamak mümkün değildir.
- Sınama, kalıntıların bağımsız ve normal olduğu varsayımıyla kalibre edilir. Gerçek verideki ilişkili alet gürültüsü
  "bilinmiyor" oranını artırır. Bu tutucu yöndedir ve raporlanır.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. 48 sonuçları silinmez.
