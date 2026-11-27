# 12. Dal (devam) — SVD prizma + aday sınıflandırıcı (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-12-svd-prizma` · Onay: [onay] (sıradaki adım önerisi: sınıflandırıcıyı yeniden eğit).

Bu belge, svd_prizma ile eğitilen sınıflandırıcının sonuçları görülmeden ÖNCE commit edildi.

## Ne değişiyor

8.–10. dallardaki sınıflandırıcı hattında yalnız temizleme yöntemi değişir: ZDMF yerine SVD prizma.

Değişmeyen her şey:
- 12 özellik ve iki model seçeneği: lojistik ya da MLP, doğrulama NLL'si ile seçilir.
- Sıcaklık ölçekleme.
- Gün gün çapraz sınama.
- Eşik: tutulan günün ters adaylarından, saatte ≤ 1 yanlış alarm.
- Eklenen darbe sayısı ve dağılımı (4000 / gün) ile tohumlar.

Neler değişiyor:
- Adaylar svd_prizma taramasından alınır: `data/gercek/tarama/*_svd_prizma_*.csv`.
- Kesit ve eklenen darbeler de svd_prizma ile temizlenir.
- `gercek/kesit.py::hazirla` bir `yontem` parametresi alır. Varsayılan `zdmf` olarak kalır; böylece eski sonuçlar aynen yeniden üretilebilir.

Bilinen fark: kesit 5 s uzunluğunda, tarama parçası ise ~10 s. SVD'nin Marchenko–Pastur sınırı pencere uzunluğuna bağlıdır, bu yüzden kesitte çıkarılan kip sayısı taramadakinden farklı olabilir. Bu fark iki sınıfa ve ileri adaylara aynı biçimde uygulanır.

## Hipotezler (önceden yazılı)

İki kıyas noktası da daha önce ölçüldü:
- zdmf + sınıflandırıcı: 80/133 (10. dal, v2). Eşleşen kimlikler: `data/gercek/siniflandirici/sonuc.json`.
- svd_prizma, yalnız S/N eşiği ile: 76/133 (11. dal).

- **H3:** svd_prizma + sınıflandırıcı, zdmf + sınıflandırıcıdan daha çok katalog darbesi bulur. Test: 133 darbe üzerinde eşleştirilmiş McNemar, tek yönlü, p < 0.05.
- **H4:** svd_prizma + sınıflandırıcı, svd_prizma'nın yalnız S/N eşiğiyle bulduğundan daha çok katalog darbesi bulur. Aynı test, p < 0.05. H4 reddedilirse sınıflandırıcı svd_prizma üzerinde değer katmıyor demektir.

## Yalnız raporlananlar

- Katalog dışı adaylar ve sayıları.
- 10. dalda "parazit benzeri" diye işaretlenen 9 adaydan kaçının yeniden göründüğü.
- 10 DM penceresi (560–575) kümelenmesi.

Bunlar hipotezdir, bulgu değildir.

## Dosyalar

- `gercek/kesit.py` (`hazirla(..., yontem)`)
- `gercek/egitim_kumesi.py` (yöntem iletilir)
- `gercek/siniflandirici.py` (yöntem ve çıktı yolu parametresi)
- `gercek/svd_siniflandirici.py`: karşılaştırma ve rapor, `docs/sonuclar/svd_siniflandirici.md`
- Testler önce yazılır: `hazirla` yöntem parametresi, varsayılan davranışın değişmediği.
