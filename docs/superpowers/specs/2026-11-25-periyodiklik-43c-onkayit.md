# 43c. Dal — Periyodiklik: genel p'nin simetrik birleştirilmesi (ön kayıt)

Tarih: 25 Kasım 2026. **Hiçbir 43c kapı sonucu görülmeden yazıldı.** Geliştirme tohumları ve sonuçları aşağıdadır:
- sıfır: 91000 + i,
- dizi: 92000 + i,
- tek darbe: 93000 + i.

Kapı tohumları (23000–27049) hiç kullanılmadı.

## Neden

43 ve 43b'de P1 tutmadı: genel p < 0.05 oranı 0.09 ve 0.175 çıktı (sınır 0.08). 43b raporu bunu kırmızı gürültüye bağlamıştı.
Bu bir hipotezdi ve geliştirmede **çürüdü**.

**Tanı** (geliştirme, 60 sıfır seri):
- Z ile yanlış alarm veren 10 serinin 10'unda genel p tam 1/41, yani alabileceği en küçük değer.
- Neden birleştirme adımındaki asimetri:
  - Verinin oktav p'si 40 dünyaya karşı hesaplanıyor; en küçük değeri 1/41.
  - Dünyaların "diğerlerine göre" p'si 39 dünyaya karşı hesaplanıyor; en küçük değeri 1/40.
  - Veri herhangi bir oktavda en yüksekse, eşit derecede uç dünyalardan bile "daha uç" sayılıyor.
- Sıfır altında beklenen oran ≈ 1 − (40/41)⁶ ≈ 0.14. Ölçülen 0.167 (43b: 0.175).
- Patlama sayısı arttıkça yanlış alarm azalıyor (1–2 patlama 0.21–0.25, ≥ 5 patlama 0). Bu da kaynağın patlama değil
  birleştirme olduğunu destekliyor.

**Geliştirmede denenenler** (60 sıfır / 40 dizi / 20 tek darbe):

| Yöntem | Sıfırda p < 0.05 | Dizi gücü | Tek darbede "periyodik" |
|---|---|---|---|
| Z (43b birleştirme) | 0.167 | 0.55 | — |
| IAAFT vekil seri | 0.667 | 0.55 | — |
| AR ön-beyazlatma + Z | 0.233 | 0.50 | 0.15 |
| Simetrik sıra (ayrık p) | 0.000 | 0.00 | 0.00 |
| **Simetrik, Gumbel puanlı** | **0.033** (ort. p 0.497) | **0.50** | **0.10** |

Ayrık simetrik sürümde güç 0 çıktı. Eşitlikler yüzünden genel p hiçbir zaman yaklaşık 6/41'in altına inemiyor.

## Yöntem değişikliği (yalnız birleştirme; Z, FFA ve oktav hazırlığı 43b ile aynı)

1. **Küme.** Veri ve n = 40 Z dünyası, 41 üyelik değiş tokuş edilebilir bir küme oluşturur. S_{i,s}, oktav i'de üye s'nin en
   iyi S/N'sidir.
2. **Oktav puanı.** Her oktavda 41 değerin ortalaması ve standart sapmasından momentlerle bir Gumbel dağılımı uydurulur:
   β = s·√6/π, μ = m − 0.5772·β. Uydurma kümenin simetrik bir fonksiyonudur. Puan: q_{i,s} = log P_Gumbel(S ≥ S_{i,s}).
3. **Üye istatistiği.** T_s = min_i q_{i,s}.
4. **Genel p.** p = #{s : T_s ≤ T_veri}/41. Veri kendisi de sayılır; eşitlikler tutucu yönde sayılır.

Kümenin simetrisi yüzünden genel p, değiş tokuş edilebilirlik altında kesin olarak geçerlidir. Gumbel uydurmasının
doğruluğu yalnız gücü etkiler. Oktav p'leri betimleyici olarak 43b'deki gibi raporlanır.

`muayene(..., birlestirme="simetrik")` olarak eklenir; varsayılan `"43b"` eski davranışı aynen verir.

## Kapılar (43b ile aynı eşikler; yeni tohumlar)

- **P1:** 200 sıfır seri (23000–23199). Genel p < 0.05 oranı ≤ 0.08 **ve** ayrık düzgün dağılıma karşı KS p ≥ 0.01.
- **P2:** 100 dizi (25000–25099). "Periyodik bulundu" oranı ≥ 0.8. Geliştirme 0.50 gösterdiği için büyük olasılıkla
  **tutmayacak**; uzun periyot zayıflığı bu dalın kapsamında değildir.
- **P3:** 50 tek darbe (27000–27049). "Periyodik" ≤ 0.1 **ve** bulunan dizilerde "tek parlak darbe" ≤ 0.1.
- **P4:** korunum ≤ 1e-9.

P5 (Z geçerliliği) yeniden sınanmaz; Z ailesi değişmedi (43b P5b tuttu). P6 (Lovell Crab) kapı dışıdır: 43b'de Crab'ın bu
girdide görünmediği gösterildi.

## Çapraz doğrulama

MATLAB (`matlab/simetrik_capraz.m`) 5 sabit S matrisinde (6 oktav × 41 üye) Gumbel puanlarını ve genel p'yi bağımsız
hesaplar. q farkı ≤ 1e-12 olmalı, genel p birebir aynı çıkmalı.

## Sınırlar

- En küçük ulaşılabilir p 1/41'dir. Genel testin çözünürlüğü dünya sayısıyla sınırlıdır.
- Gumbel momentle uydurulur; kuyruk uymazsa güç düşer, geçerlilik bozulmaz.
- Aynı asimetrik birleştirme kalıntı muayenesinde (42, `haritalar`) de var. Orada karo p'leri büyük bir havuza karşı
  hesaplandığı için etki küçüktür (M1 tuttu). Ayrıca ele alınacaktır.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. 43 ve 43b sonuçları silinmez. P1 tutarsa periyodiklik modülünün `KALIBRASYON`
durumu "sentetik kırmızı gürültüde geçerli" olarak güncellenir. P2 gücü ayrı bir sorun olarak kalır.
