# 17. Dal — İkinci alan: CMS iki-müon verisinde kuark–karşı-kuark tümsekleri (ön kayıt)

Tarih: 11 Kasım 2026 · Dal: `dal-17-ikinci-alan` · Kaynak: beyin fırtınası 5 (kullanıcı: "quark parçacıklarla ilgili bir şey yapabiliriz"); veri notu `docs/veri/cms-dimuon.md`.

Bu belge, ZIT YÜKLÜ kütle spektrumuna hiç bakılmadan commit edildi. Önceden yalnız şunlara bakıldı:
- Olay sayıları.
- Sıfır dünyaların (olay karıştırma, aynı yük) tümsek istatistikleri. Ön ölçüm aşağıda; 15.–16. dallardaki dersin gereği, sayısal kapılar bu ön ölçüme dayanır.

## Amaç

Sistemin çekirdeğinin, radyo verisinden bambaşka bir veri türünde, hiç değiştirilmeden şunları yapabildiğini göstermek:
1. Bilinen kuark–karşı-kuark parçacıklarını (ve Z'yi) bulmak.
2. Yanılma hızını kendi sıfır dünyalarıyla ölçmek.
3. Tablo dışı bir şey görürse onu BİLİNMİYOR diye işaretlemek.

Yeni parçacık keşfi beklenmez ve iddia edilmez.

## Yöntem (sabit)

- **Veri:** `MuRun2010B.csv`; zıt yüklü çiftler (Q1·Q2 < 0), CSV'deki M sütunu (63 946 olay).
- **Histogram:** ln m ızgarası, 2–110 GeV, 800 kutu (her kutu ~%0.5).
- **Zemin:** 61 kutuluk kayan medyan + 11 kutuluk hareketli ortalama.
- **Tarama:** Gauss çekirdekleri σ(ln m) ∈ {0.005, 0.01, 0.02, 0.04}. z = Σk·(n − b) / √(Σk²·max(b, 1)). Aralık kenarlarındaki kutular dışarıda.
- **Tümsek:** eşiği aşan yerel tepe. 2σ'dan yakın tepeler birleştirilir.
- **Eşleştirme:** PDG kütleleri (J/ψ 3.0969, ψ(2S) 3.6861, Υ(1S) 9.4603, Υ(2S) 10.0233, Υ(3S) 10.3552, Z 91.1876 GeV). |Δln m| ≤ 2σ ise eşleşmiş sayılır; değilse BİLİNMİYOR.
- **Kod:** `moduller/parcacik/tumsek.py`. Çekirdeğe bağlantı: `moduller/parcacik/modul.py`.

**Sıfır dünyalar:**
- **Olay karıştırma:** i'nin 1. müonu ile j'nin 2. müonu, zıt yük şartıyla; kütle 4-vektörlerden. Zıt yüklü olay sayısı kadar çift.
- **Aynı yüklü gerçek çiftler:** doğal sıfır dünya; yük korunumu gereği bir parçacığın bozunmasından gelemezler.

## Ön ölçüm (bu belgeden önce yapıldı; zıt yüklü spektruma bakılmadı)

40 karıştırma dünyasında taramanın en büyük z'si:

| Veri oranı | Medyan | %95 | En büyük |
|---|---|---|---|
| 1.00 | 3.59 | 4.68 | 5.74 |
| 0.10 | 3.97 | 5.23 | 6.35 |
| 0.01 | 4.33 | 6.03 | 6.97 |

Gerçek aynı-yük verisinin en büyük z'si: 3.27 (14.6 GeV, en dar çekirdek).

**Ek not.** CSV'deki M ile 4-vektörlerden hesaplanan kütle, olayların %0.04'ünde %1'den fazla ayrışıyor (CSV'deki yuvarlama; çok enerjik müonlarda). Karıştırma dünyalarında 4-vektör kütlesi kullanılır; etkisi ihmal edilir.

## Eşik (önceden yazılı kural)

Z*(f) = karıştırma dünyalarının en büyük z'sinin %95 yüzdeliği. Kalibrasyon tohumları 101–140 (40 dünya), veri oranı f'ye göre ayrı ayrı. Yani tüm spektrumda en az bir sahte tümsek olasılığı ~%5 (küresel; "başka yere bakma" etkisi dahil).

## Sınamalar ve hipotezler

**K1 — kalibrasyon (taze dünyalar).** Tohum 201–240 (40 dünya, f = 1). Z*(1)'i aşan dünya sayısı, p = 0.05 ile çift yönlü binom testinde p ≥ 0.01 olmalı.

**K2 — doğal sıfır dünya.** Gerçek aynı-yük verisinde Z*(1)'i aşan tümsek sayısı ≤ 1.
- Gerekçe: %5 hızla Poisson(0.05) için P(≥ 2) ≈ 0.001.
- K1 ya da K2 tutmazsa H10 ve H11 doğrulayıcı sayılmaz.

**H10 — bilinen cevap.** Tüm zıt yüklü veride J/ψ, Υ(1S) ve Z, Z*(1) eşiğinde bulunur ve doğru PDG kütlesiyle eşleşir.
- Yalnız raporlananlar: ψ(2S), Υ(2S), Υ(3S) bulundu mu; ölçülen kütle sapmaları; BİLİNMİYOR tümsekler (beklenen sahte sayı ~0.05).
- BİLİNMİYOR bir tümsek çıkarsa önce dedektör/seçim etkisi aranır, keşif iddiası yapılmaz.

**H11 — zayıflatma eğrisi (yalnız raporlanır).**
- f ∈ {0.3, 0.1, 0.03, 0.01}; her f için 20 rastgele alt örnek (tohum 301–320). Eşik Z*(f), aynı oranda karıştırma dünyalarıyla (tohum 101–140) kalibre edilir.
- Raporlanan: her parçacık için bulunma oranı ve her f'de BİLİNMİYOR tümsek sayısının ortalaması (sahte oranın kalibre kaldığının denetimi).

**Ç — çekirdekle çalışma.** Aynı analiz `cekirdek.dongu.run` ile, toplanabilir (additive) bir modül olarak da yapılır:
- Bileşenler: zemin + her tümsek için bir Gauss bileşeni.
- İmzalar: PDG parçacıkları.
- Puanlayıcı: kural tabanlı; BİLİNMİYOR her zaman yarışır.
- Korunum her adımda denetlenir (çekirdek zorunlu kılar).
- Raporlanan: doğrudan taramayla aynı tümsekler bulundu mu; kovalar.

## Dosyalar

- `moduller/parcacik/tumsek.py`, `moduller/parcacik/modul.py`, `parcacik/deney.py`
- Testler önce: `testler/parcacik/test_tumsek.py`, `test_modul.py`
- Sonuç: `docs/sonuclar/parcacik.md`
