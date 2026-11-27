# 18. Dal — Derin öğrenme: aday resimlerinden öğrenen evrişimli ağ (ön kayıt)

Tarih: 11 Kasım 2026 · Dal: `dal-18-derin-ag` · Kaynak: kullanıcının "derin öğrenme yapay zekâ üretmedik" gözlemi. Ayrıca beyin fırtınası 1'in hiç denenmemiş "röntgen" fikri: DM–zaman görüntüsü.

Bu belge, evrişimli ağ (CNN) hiç eğitilmeden ve tek bir CNN puanı görülmeden ÖNCE commit edildi.

## Neden

15. dalın "yeni" sınıflandırıcısı (MLP, 12 elle tasarlanmış özellik) dünya eşiğinde 133 darbenin 105'ini buldu. Dava dosyasında en güçlü kanıt resim benzerliği çıkmıştı (K4, AUC 0.93). Bu yüzden resimden doğrudan öğrenen bir derin ağın daha iyi eleyebileceği hipotezi sınanıyor.

Karşılaştırma aynı protokolle yapılır; yalnız model değişir.

## Girdi (her aday için 2 × 64 × 64 resim)

1. **Frekans–zaman:** 64 kanal (maskeli kanallar 0), adayın DM'iyle hizalı, 64 zaman kutusu. Kutu genişliği max(w/2, 1) örnek; merkez adayın kutu merkezi.
2. **DM–zaman ("röntgen"):** adayın DM'inin ±50 pc/cm³ çevresinde 64 DM değeri, aynı 64 zaman kutusu.

Ortak ayarlar:
- Temizleme SVD prizma; ham kesit 5 s (`gercek/kesit.py`, `gercek/egitim_kumesi.py` ile aynı).
- Her kanal kendi dışı-darbe ortanca ve MAD değeriyle ölçeklenir.
- Olumlu örneklerin merkezi, olumsuzlarda olduğu gibi ARAMANIN bulduğu konumdur. Gerçek ekleme konumu kullanılmaz; böylece ağ "mükemmel ortalanmış = olumlu" kısayolunu öğrenemez.

## Örnekler (15. dalın kümesi aynen)

- **Olumsuz:** A dünyalarının (d1–d8) adayları.
- **Olumlu:** A dünyalarına eklenen darbelerden aramada aday olanlar.
- **Eşik:** B dünyaları (d9–d20). **Denetim:** C dünyaları (d21–d24).
- **Puanlanan:** ileri veri adayları (12. dalın S/N ≥ 6 kümesi).
- Parlak darbe maskesi ve gün gün çapraz düzen 15. daldaki gibi: bir günün A dünyalarıyla eğitilir, öbür günde sınanır.

## Model (sabit; ayar araması yok)

- **Ağ:** 3 evrişim bloğu (16–32–64 süzgeç, 3×3, BatchNorm, ReLU, 2×2 havuzlama), küresel ortalama havuzlama, 64 nöronlu tam bağlı katman, dropout 0.3, 2 sınıf.
- **Eğitim:** Adam, öğrenme hızı 1e-3, 15 tur, yığın 128. Sınıf ağırlıkları dengeli.
- **Doğrulama:** eğitim gününün A dünyalarından %20 ayrılır; en iyi tur doğrulama kaybıyla seçilir.
- **Kalibrasyon:** sıcaklık ölçekleme, doğrulama kümesinde.
- **Çalışma yeri:** Colab (GPU), PyTorch, tohum 18. Bu bilgisayarda PyTorch engelli; ayara dokunulmaz.

## Hipotez ve kapılar (önceden yazılı)

**S5 — kalibrasyon (kapı).** CNN'in B dünyalarından seçilen eşiğinde, C dünyalarındaki eşik üstü sayı B'dekiyle uyumlu olmalı: koşullu binom, iki gün toplamı, p ≥ 0.01.
- 15. dalın S3'üyle aynı ölçüt; o sınamada MLP'de p = 1.0 çıkmıştı.
- Tutmazsa H12 iddia edilmez.

**H12.** Aynı protokol ve aynı dünya eşiğinde (saatte ≤ 1), CNN, 15. dalın "yeni" MLP'sinden daha çok katalog darbesi bulur. Test: 133 darbe üzerinde eşleştirilmiş McNemar, tek yönlü, p < 0.05.

Yalnız raporlananlar:
- **Röntgen katkısı:** yalnız frekans–zaman kanalıyla eğitilmiş CNN'in bulduğu sayı.
- **Katalog dışı:** CNN'in kabul ettiği katalog dışı adaylar, 15. dalın FAR/q yöntemiyle; Hewitt listesiyle çakışanlar ve q ≤ 0.05 olanlar.
- **Özellik karşılaştırması:** CNN ile MLP'nin yalnız birinin bulduğu darbeler.

## Bilinen sınırlar

- Aynı iki gün dördüncü kez kullanılıyor. H12, MLP ile CNN'in karşılaştırmasıdır; ikisi de aynı veride. Sonucun genelleştiği ancak yeni gözlemde gösterilebilir.
- Katalog yalnız son ölçümde kullanılır; eğitimde ve eşik seçiminde kullanılmaz.

## Dosyalar ve iş bölümü

- `gercek/goruntu.py`: resim üretimi ve dışa aktarma. Testler önce: `testler/gercek/test_goruntu.py`.
- `colab/derin_ag.ipynb`: eğitim ve puanlama. Kullanıcı Colab'da çalıştırır.
- `gercek/derin_ag_analiz.py`: Colab'ın puanlarıyla S5, H12 ve raporlar.
- Sonuç: `docs/sonuclar/derin_ag.md`.
