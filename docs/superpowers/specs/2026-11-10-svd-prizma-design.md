# 12. Dal — SVD prizma: sabit yanlış alarmda duyarlılık (ön kayıt)

Tarih: 10 Kasım 2026 · Dal: `dal-12-svd-prizma` (dal-11'in üstünde) · Onay: [onay].

Bu belge, ekleme–geri bulma sonuçları görülmeden ÖNCE yazıldı ve commit edildi. Commit zamanı ön kaydın kanıtıdır.

## Neden yeni deney

11. dalda SVD prizma ön kayıtlı ölçütün 1. maddesini büyük farkla geçti, 2. maddesinde kaldı.

- Ters kontroldeki en yüksek S/N 32.1'den 10.8'e indi; katalogdan bulunan 8'den 76/133'e çıktı.
- Düşük DM eklemelerinde S/N medyanı 14.2 (ZDMF 14.4).

2. madde "aynı darbenin S/N'si" ölçüyordu. Bir aramada önemli olan ise "aynı yanlış alarm hızında kaç darbe bulunur" sorusu. Katalog sonucu (76/133) zaten görüldü, o yüzden yeni bir ölçüt olarak kullanılamaz.

Bu dal, aynı soruyu **katalogdan bağımsız ve henüz görülmemiş** bir sınavla soruyor: gerçek veriye bilinen darbeler eklenir, tam arama zinciri çalıştırılır ve sabit yanlış alarm eşiğinde geri bulma oranı ölçülür.

## Yöntemler

| Ad | Ne yapar |
|---|---|
| `zdmf` | Kıyas yöntemi. |
| `svd_prizma` | 11. daldaki yöntem, değiştirilmeden. |
| `svd_zdmf` | Zincir: önce SVD prizma, sonra ZDMF. Yeni; ters ve ileri tarama gerekir. |

Hiçbir yöntemde ayarlanabilir sabit yok. SVD eşiği kuramsaldır (Marchenko–Pastur sınırı).

## Eşikler

Her yöntemin eşiği, kendi ters zaman taramasından seçilir. Seçim kuralı 8. daldakiyle aynı: aday kurallarıyla birlikte saatte ≤ 1 yanlış alarm.

- zdmf: 18.5 (11. dal)
- svd_prizma: 8.2 (11. dal)
- svd_zdmf: yeni ters taramadan

Eşikler ekleme sonuçlarına bakılarak değiştirilmez.

## Ekleme–geri bulma sınavı

**Ekleme listesi**
- S/N ızgarası {6, 7, 8, 9, 10, 12, 15, 20}, her düzeyde 50 ekleme; toplam 400.
- DM U(455, 645): arama aralığının içinde, kural paylarının dışında.
- Genişlik log-U(1, 10) ms. Bant zarfı merkezi U(1150, 1775) MHz, FWHM log-U(80, 1000) MHz.
- Gün rastgele seçilir. Varış zamanı rastgeledir; katalog darbelerine ±2 s'den yakın olamaz, sürenin ilk 2 s'sinde ve son 8 s'sinde olamaz.
- Tohum 2027. Aynı eklemeler üç yönteme aynen uygulanır.

**Arama**
- Bir parça, 8. daldaki `parca_tara` ile aynı uzunlukta okunur: kendi bölgesi 8 s, üstüne örtüşme payı.
- Darbe, parçanın kendi bölgesinde U(0.5, 7.5) s konumuna, normalleştirmeden sonra ve temizlemeden önce eklenir.
- Sonra `aday_ara` çalışır: tam DM listesi (450–650) ve aday kuralları (`gecerli`) uygulanır.

**Bulundu sayılma koşulu**
- Bir aday, eklenen varış zamanına (bandın tepesinde) ±50 ms içinde olmalı. 8. daldaki katalog eşleştirmesiyle aynı tolerans.
- Adayın S/N'si yöntemin eşiğine eşit ya da büyük olmalı.

## Hipotezler ve karar kuralı (önceden yazılı)

**H1 — ana hipotez.** svd_prizma, eklemelerin zdmf'den daha fazlasını bulur.
- Test: eşleştirilmiş McNemar kesin testi, tek yönlü, p < 0.01.
- Ayrıca raporlanır: her S/N düzeyinde bulma oranı ve %50 bulma S/N'si (S/N50, düzeyler arası doğrusal ara değer).

**H2.** svd_zdmf, svd_prizma'dan daha fazla ekleme bulur.
- Test: aynı McNemar testi, p < 0.01.
- H2 reddedilirse daha basit olan svd_prizma tercih edilir.

**Kararlılık (yalnız raporlanır).** svd_prizma eşiği her gün için ayrı ayrı da hesaplanır. Ayrı ayrı hesaplanan iki eşiğin farkı raporlanır.

**Düşük DM bedeli (yalnız raporlanır).** 11. daldaki S/N 15 eklemelerine svd_zdmf eklenir.

**Önemli algoritma koşulu.** Proje kuralı gereği svd_prizma, H1'in sonucu ne olursa olsun MATLAB'da çapraz doğrulanır (`matlab/svd_prizma_dogrulama.m`). Doğrulama geçmeden yöntem "doğru" sayılmaz.

## Bu dalda yapılmayacaklar (sonraki adımlar)

- Sınıflandırıcının svd_prizma adaylarıyla yeniden eğitilmesi.
- 13 katalog dışı svd adayının 9. dal doğrulama zinciriyle sınanması.

## Dosyalar

- `kiyas/yontemler.py`: `svd_zdmf` eklenir.
- `gercek/geri_bulma.py`: ekleme listesi, parça içinde ekleme ve arama, sonuçların kaldığı yerden devam etmesi, McNemar testi, rapor.
- `testler/gercek/test_geri_bulma.py`: önce yazılır.
- `araclar/svd_matlab_icin.py` ve `matlab/svd_prizma_dogrulama.m`.
- Sonuç dosyası: `docs/sonuclar/svd_prizma.md`.
