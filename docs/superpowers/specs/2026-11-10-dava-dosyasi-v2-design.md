# 14. Dal (devam) — Dava dosyası v2: ayrılmış sınav kümesinde (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-14-dava-dosyasi` · Onay: [onay].

Bu belge, G′/Y′ kanıtları HESAPLANMADAN önce commit edildi.

## Neden

v1 (H5) LOO'da tutmadı: kesinlik 0.85, ölçüt ≥ 0.95'ti. Teşhis şu: 12 kanıtın naif toplamı aşırı güven üretiyor ve zayıf kanıtlar uç olabilirlik oranları veriyor.

v2'deki düzeltmeler v1'in G/Y sonuçlarına bakılarak seçildi. Bu yüzden v2 G/Y'de değil, **hiç kullanılmamış** bir kümede sınanır.

## Ayrılmış sınav kümesi (dava dosyasında ve 13. dal doğrulamasında hiç kullanılmadı)

- **G′ (33):** svd_prizma ileri adaylarından katalogla eşleşen ama svd + sınıflandırıcının REDDETTİĞİ darbeler. Hepsi tarama S/N ≤ 12.
  - Bunlar gerçek darbeler, ancak sınıflandırıcının zor bulduğu darbeler. Bu yüzden G′'de bulma oranı G'dekinden düşük çıkabilir; bu beklenen bir seçim etkisidir.
- **Y′ (209):** svd_prizma eğitim kümesindeki ters adaylardan 13. dalın Y seçimine girmeyenler. Hepsi S/N ≤ 12.

Kanıtlar (K1–K6, `gercek/kanit.py`, `gercek/dava.py::_is`) aynen hesaplanır. Y′ ters yönde hesaplanır.

## v2 yöntemi (önceden yazılı)

1. **Kalibrasyon.** Yalnız v1'in G/Y kümesiyle yapılır (S/N ≤ 12; n_G = 59, n_Y = 129). G′/Y′ kalibrasyonda kullanılmaz.
2. **Kanıt eleme.** G/Y'de LOO log LR AUC'si < 0.60 olan kanıtlar çıkarılır. Sonra v1'deki grup içi |ρ| > 0.5 kuralı uygulanır.
3. **Lojistik birleştirme.**
   - Seçilen kanıtların LOO log LR'leri girdi olur. Model G/Y'de lojistik regresyonla, yani ağırlık ve sabit öğrenilerek kurulur.
   - L2 cezası λ = 1 (sabit terime uygulanmaz) ve sınıf ağırlıkları dengelidir. Böylece önsel 0.5'e karşılık gelir.
   - Bu, naif toplamın aşırı güvenini veriden ölçeklendirir.
4. **Karar.** Eşikler v1'le aynı: sonsal ≥ 0.95 → gerçek, ≤ 0.05 → yanlış, arası → bilinmiyor.

## Hipotez H6 (önceden yazılı)

G′ ile Y′'nin oranı dengesiz (33 / 209), dolayısıyla ham kesinlik taban orana bağlıdır. Bu yüzden ölçüt **dengeli kesinlik** üzerinden yazılır:

- **Gerçek bulma oranı (TPR):** G′'nin "gerçek" kararı alan oranı.
- **Yanlış alarm oranı (FPR):** Y′'nin "gerçek" kararı alan oranı.
- **Dengeli kesinlik:** TPR / (TPR + FPR). Eşit yaygınlıkta, yani önsel 0.5'teki kesinliktir.

**H6:** v2'nin G′ ∪ Y′'deki dengeli kesinliği ≥ 0.95 VE TPR ≥ 0.30.

Yalnız raporlananlar:
- Ham kesinlik ve FPR'nin tam sayısı.
- v1'in (naif toplam) G′/Y′'deki aynı ölçüleri, kıyas için.
- Karşılaştırma için v1'in G/Y LOO dengeli kesinliği. Bu değer zaten görüldü: TPR 0.78, FPR 8/129, dengeli kesinlik ≈ 0.93.

## Sonra

- H6 tutarsa v2, 29 adaya uygulanır ve aday başına kararlar raporlanır. Kullanıcının kör teşhisi ayrı bir tanık olarak eklenmiş hâliyle de gösterilir.
- H6 tutmazsa kararlar yalnız keşif niteliğinde raporlanır.

## Dosyalar

- `gercek/dava.py`: `KalibrasyonV2`, `ayrilmis_kume`, `degerlendir_v2`.
- `testler/gercek/test_dava.py`: v2 testleri önce yazılır.
- Sonuçlar: `docs/sonuclar/dava_dosyasi_v2.md`.
