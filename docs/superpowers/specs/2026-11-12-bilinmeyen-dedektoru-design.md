# Bilinmeyen dedektörü ("doğal katil hücre") — tasarım (30. dal; yol haritası 6a/6b genişlemesi)

Tarih: 12 Kasım 2026 · Kaynak: beyin fırtınası 10 (kullanıcının bağışıklık benzetmesi; Claude'un eklemeleri) ·
Durum: **tasarım; kod yazılmadı, sınama yapılmadı.** Ön kayıt, her aşamanın ön ölçümünden sonra ayrı belgede dondurulur.

## Amaç

Bilinen türleri tanıyan sınıflandırıcının ("antikor") yanına, **ne olduğunu bilmeden "bu normal değil" diyen** bir katman
("doğal katil hücre") eklemek; yanlış alarm hızını her veri setinde sıfır dünyalarla kalibre ederek. Hedef: büyük, bakılmamış
arşivlerde insanın ve klasik aramanın kaçıracağı yeni tür sinyalleri, nadirlik derecesi ve gerekçesiyle öne çıkarmak.

## Kavram ve çekirdekle bağ

- Çekirdek zaten "özgün = bileşenler + kalıntı" diye çalışır. Bilinen ayrıştırıcılardan sonra kalan kalıntı, "ben" etiketi
  taşımayan kısımdır.
- **Normal model** (yeni, alana bağımsız): `uydur(normal örnekler)`, `yeniden_insa(x) → x̂`, `gizil(x) → h`.
  - *Yeniden inşa hatası:* e = ‖x − x̂‖² (ve harita |x − x̂|).
  - *Olasılık çölü:* gizil uzayda yoğunluk/uzaklık (Mahalanobis ya da akış modeli log-olasılığı).
  - Yenilik puanı s = birleşik (ön kayıtta sabitlenecek; temel: iki puanın sıfır dünyalardaki yüzdelik sıralarının en büyüğü).
- Korunum: x = x̂ + (x − x̂) tam; harita ve rapor bu ayrıştırmadan üretilir.

## Eğitim verisi — bulaşmayı önlemek

- Normal model **yalnız sıfır dünyalarla** eğitilir (alet, gürültü ve parazit var; dağılan gök sinyali yok). Gerçek veri yalnız
  puanlanır; içindeki gerçek anomaliler "normal" diye öğrenilmez.
- Rol ayrımı (15. dalla aynı): A dünyaları eğitim, B dünyaları eşik/kalibrasyon, C dünyaları denetim.

## Karar tablosu (antikor + NK + sıfır dünya testi)

| Yenilik (NK) | Bilinen sınıflandırıcı (CNN) | Sıfır dünya dönüşümünde | Kova |
|---|---|---|---|
| düşük | — | — | normal |
| yüksek | bilinen gök sinyali (ör. FRB) | yok olur | **bilinen** (katalogla karşılaştırılır) |
| yüksek | bilinen değil | **yok olur** | **yeni tür gök adayı** (anomali) |
| yüksek | bilinen değil | kalır | **alet / parazit yeniliği** (ayrı raporlanır) |

## Gösterim (kullanıcının üç kanıtı → stüdyo)

1. **Kalibre nadirlik:** puanın B dünyalarındaki kuyruktan FAR ve p; büyük arşivde toplam süreyle düzeltilmiş beklenen yanlış sayısı / q.
2. **Kalıntı ısı haritası:** özgün, x̂ ve |x − x̂| üst üste; en büyük katkı veren zaman–frekans bölgesi işaretli.
3. **Dışlama raporu:** 21. dalın ayırıcı tanı motoru (parazit / alet / kalıntı / gürültü / BİLİNMİYOR) + sıfır dünya testi + CNN kararı.

## Temsil (modül sağlar)

- RF: 18. daldaki 2 × 64 × 64 görüntüler (frekans–zaman, DM–zaman). **Aşama 2'de** aday aramasına bağlı kalmamak için kayan
  pencereler (tüm veri), çünkü yeni tür bir sinyal tek darbe aramasının adayı bile olmayabilir.
- Parçacık: ln m spektrumunun yerel pencereleri (zemin çıkarılmış).

## Aşamalar

1. **Temel çizgi (bu bilgisayar, numpy):** PCA / doğrusal otokodlayıcı + gizil Mahalanobis; mevcut `resimler.npz` üzerinde.
   Hızlı, şeffaf, MATLAB'da çapraz doğrulanabilir.
2. **Derin model (Colab):** evrişimli otokodlayıcı ve/veya akış modeli; aynı ölçütlerle temel çizgiyle karşılaştırılır.
3. **Kayan pencere taraması** (tüm veri) ve büyük arşiv akışı (Colab; dosya başına sonuç kaydı, kaldığı yerden devam).

## Sınamalar (her aşama için ön kayıt; sayısal eşikler ön ölçümden)

- **N1 kalibrasyon:** C dünyalarında FAR, B'deki eşikle uyumlu (binom).
- **N2 bilinen geri bulma (akıl sağlığı):** katalog darbeleri sıfır dünya normaline göre "yeni" görünmeli; saatte ≤ 1 FAR'da oran.
- **N3 bilinmeyen tür (asıl iddia):** eğitimde hiç olmayan biçimler eklenir — aşağı kayan alt darbeler, periyodik dizi, ters
  süpürme, kayan dar ton (biçim ve parametre aralıkları ön kayıtta). Kalibre FAR'da yakalama oranı; eski sınıflandırıcıyla McNemar.
  Tutmazsa "bilinmeyeni yakalar" iddiası yazılmaz.
- **N4 bulaşma dayanıklılığı:** eğitim kümesine az sayıda gerçek darbe sızdırılınca N2/N3'ün ne kadar düştüğü (betimleyici).
- **MATLAB:** temel çizginin yeniden inşa ve puanı bağımsız hesaplanır.

## Riskler

- Otokodlayıcılar bazen "kolay" ama yeni örnekleri de iyi yeniden çizer (genelleme fazla) → gizil yoğunluk puanı ve N3 bunu yakalar.
- Bilinmeyen tür eklemeleri bizim hayal gücümüzle sınırlı; gerçek yenilik başka biçimde olabilir. Bu sınır makalede yazılır.
- Büyük arşivde deneme sayısı çok büyük; nadirlik iddiası yalnız arşiv ölçeğinde düzeltilmiş olarak verilir.
