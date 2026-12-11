# 75a — Bütün motor sınavı (Lovell, eşit yanlış alarm): SONUÇ

Tarih: 10 Aralık 2026. Ön kayıt: `docs/superpowers/specs/2026-12-09-tam-motor-75-onkayit.md` (commit e513f9d, sonuçtan önce).
Kod: `gercek/tam_motor_75.py`; testler: `testler/test_tam_motor_75.py` (7/7); MATLAB: `matlab/tam_motor75_capraz.m`.
Çıktılar: `data/tam_motor75/` (iş başına kayıtlar, `satirlar.npz`, `sonuc.json`, `matlab/`).

## Ne yapıldı

31 Lovell dosyası × (ileri + d33–d44) = 403 iş, 3224 parça. Her 8 s parça çekirdek döngüsünden geçti (SVD zemin, aday
darbeler, her adımda korunum, BİLİNMİYOR yarışı, kova) ve ayırıcı tanı yalnız "on" grubundan kurulan tabloyla her adayı
tarttı. Tanının H1 dediği adaylar 72. dalın kuralıyla yarıştı (d33–d40 saatte 1 yanlış alarm; d41–d44 denetim; 72. dalla
aynı parlak maske; ±0.05 s eşleşme).

## Kapılar (ön kayıtlı)

| Kapı | Ölçüm | Karar |
|---|---|---|
| K korunum | 3224 parça, en büyük hata 2.8×10⁻¹⁴ (< 1e-9) | TUTTU |
| C_E kalibrasyon | eşik 6.91 (S/N); T üstü 3, C üstü 2; P = 1.00 | TUTTU |
| C_EN kalibrasyon | eşik 0.471 (ağ); T üstü 3, C üstü 0; P = 0.56 | TUTTU |
| G1 (ana) | E 24/24 bulur (eşik ≥ 23) | TUTTU |
| G2 | E_N 24/24; yalnız E_N 5, yalnız N 0; tek yönlü McNemar P = 0.031 | TUTTU |

72. dalın kayıtlı karşılaştırma kolları: ağ N 19/24, S/N kuralı S 22/24, Heimdall + FETCH (temiz) H 23/24.
E'nin S'ye göre fazladan bulduğu darbeler: sınama listesinde 13 ve 14 (S/N 7.51 ve 7.48); H'ye göre: 22 (S/N 8.55).

## Betimleyiciler

- İleri adaylar: 46; tanı kararı H1 35, H4 11. Kova: K3 (yorumlandı, sınanmadı) 45, K4 (açıklanamayan) 1. Ortalama
  BİLİNMİYOR payı 0.027.
- Dünya adayları (maske dışı, T + C): 229; tanının elediği pay 0.80 (H4 183, H1 46).
- Tutarlılık: aynı 75a hattında tanısız S/N kuralı 22/24 verir (eşik 7.69), 72. dalın S sonucuyla aynı sayı.

## Kazanç nereden geliyor (sonradan, betimleyici; kapı değil)

Ön kayıttaki beklenti ("tanı Lovell'de DM kesimine eşittir", 63. dal) bu veride **tam** doğrulandı: 321 adayın 321'inde
tanının H1 kararı, adayın DM'inin kaynağın kimlik penceresinde (540–600) olmasıyla aynı. Yalnız DM 540–600 kesimi + S/N
kuralı da 24/24 bulur ve eşiği aynıdır (6.91; T üstü 3, C üstü 2). Yani 22'den 24'e çıkış, motorun kaynağın bilinen DM'ini
kullanmasından gelir: arama aralığı 450–650 iken sıfır dünyalarındaki adayların çoğu pencere dışına düşer, eşik 7.69'dan
6.91'e iner ve S/N'si 7.5 civarındaki iki zayıf darbe eşiği geçer.

## Yorum (sınırlarıyla)

- Bütün motor, korunumu her parçada koruyarak ve kalibrasyonu bozmadan, eşit yanlış alarmda sınama grubunun 24 darbesinin
  hepsini buldu. Bu, motorun parçalarının birlikte çalıştığını ve kaynak bilgisi (DM kimliği) kullanıldığında doğru
  yerden kazanç sağladığını gösterir.
- Bu kazanç **bilinen bir kaynağın** izlenmesine özgüdür. DM'i bilinmeyen yeni kaynak aramasında kimlik testi yoktur ve
  bu sınav o durumda bir üstünlük göstermez. H (Heimdall + FETCH) kaynağın DM'ini kullanmadığı için E ile H karşılaştırması
  eşit bilgiyle yapılmış değildir; makalede böyle yazılmalıdır.
- G2'nin anlamı: dondurulmuş ağın kaçırdığı 5 darbe, adaylar önce tanıdan (yani DM penceresinden) geçince kurtarılıyor.
  Ağın kendisi değişmedi.
- 24 darbe ile güç düşüktür; 22 ile 24 arasındaki fark tek başına istatistiksel bir üstünlük değildir.

## Sıradaki

75b (ağın yeniden eğitimi) ayrı ön kayıtla. Bu sonuçtan çıkan soru: kimlik bilgisi olmadan (kör arama) motorun hangi parçası
S/N kuralına bir şey ekliyor? 75b'nin ön kaydı bunu kör (kimliksiz) kol olarak içermelidir.

MATLAB çapraz doğrulaması (10 Aralık, R2015a, kullanıcı çalıştırdı): GEÇTİ. E ve E_N eşik, bulunan, T/C üstü, kalibrasyon P ve G2 (5, 0, P = 0.03125) aynı; en büyük fark 2.2e-16.
