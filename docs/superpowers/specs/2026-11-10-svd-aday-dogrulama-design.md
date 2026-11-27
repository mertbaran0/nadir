# 13. Dal — SVD + sınıflandırıcının katalog dışı adaylarının doğrulaması (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-13-aday-dogrulama` · Onay: [onay].

Bu belge doğrulama sonuçları görülmeden ÖNCE commit edildi.

## Ne yapılıyor

9. daldaki doğrulama zincirini (`gercek/dogrulama.py`, `gercek/dogrulama_calistir.py`) 12. dalın sistemine uyguluyoruz. O sistem svd_prizma + sınıflandırıcı: katalog darbelerinden 93/133'ünü buldu, ayrıca katalogda olmayan 29 aday verdi.

Zincirdeki tek değişiklik temizleme yöntemi: ZDMF yerine svd_prizma. Doğrulama kesiti yine ham 81.92 µs veride, seyreltme yapılmadan alınıyor. Bu ayar taramadakinden (655 µs) farklı olduğu için bağımsızlığın bir kısmı korunuyor.

Değişmeyenler:
- "Tutarlı" ölçütü: S/N ≥ 6.5, |ΔDM| ≤ 5 ve en az 1 alt bantta S/N ≥ 5.
- Kontrol grupları:
  - katalog: sınıflandırıcının kabul ettiği ve katalogla eşleşen adaylar.
  - ters: gün başına sınıflandırıcıyı en çok yanıltan 40 aday, artı S/N 6.5–10 arasından rastgele 40 aday (tohum 0).
- Ampirik boş dağılım: tutulan günün en yüksek puanlı %10 ters adayının DM'leri.
- DM penceresi: 560–575.

## Önceden yazılı ana ölçüm

**D1.** Katalog dışı adayların DM penceresindeki kümelenmesi, ampirik boş dağılıma göre ölçülür. Kabul ölçütü P < 1e-3.

Bu ölçüm katalog dışı adayların topluca gerçek darbe nüfusu içerdiğini sınar. Tek tek adayları doğrulamaz.

## Yalnız raporlananlar

- Testlerin gücü (kontrol gruplarında "tutarlı" oranı) ve katalog dışı adayların "tutarlı" oranı.
- 9. dalda olduğu gibi S/N ≤ 10 alt kümesinde karışım tahmini, f = (c−b)/(a−b). Bu tahmin 9. dalda sonuçlardan sonra seçilmişti; burada da keşif niteliğinde kalır.
- Dinamik tayf galerisi. Görsel yorum fiziksel kanıt değildir.

## Dosyalar

- `gercek/dogrulama.py`: `yontem` parametresi eklenir; varsayılan zdmf, eski sonuçlar değişmez.
- `gercek/dogrulama_calistir.py`: sınıflandırıcı klasörü ve yöntem parametreli olur.
- `gercek/inceleme.py`: sınıflandırıcı klasörü ve yöntem parametreli olur.
- Sonuçlar: `docs/sonuclar/svd_dogrulama.md`, `data/gercek/dogrulama_svd_prizma/`, `data/gercek/inceleme_svd_prizma/`.
