# Ön kayıt — H10: bilinmeyen gecikme biçimlerinin serbest yol aramasıyla işaretlenmesi

Tarih: 29 Aralık 2026. Kod: `gercek/yol_onay.py`. Tohum 3110. Bu, bilinmeyen sinyal konusundaki ÜÇÜNCÜ sınamadır. İlk ikisi (P4 ve H5) olumsuzdu;
sonuçları geçerliliğini korur ve H10 ne çıkarsa çıksın üçü birlikte raporlanır. H1-H4 ailesinin ve Holm düzeltmesinin dışındadır.

## Soru ve iddianın sınırı
Serbest yol araması, dağılım yasasına (f^-2, DM 0-700) uymayan, geniş bantlı ve sürekli bir süpürmeyi "bilinmiyor" diye işaretler mi, bunu yaparken bilinen
sinyallere "bilinmiyor" demekten kaçınır mı? İddia yalnız ±0,25 s içindeki tek parça gecikme eğrileri ve S/N 20 içindir. Kayan dar ton, darbe dizisi, kısa bant
ve kopuk izler kapsam dışıdır. Sinyaller yapaydır; yeni bir fiziksel sinyal iddiası kurulmaz.

## Ne görüldü, ne görülmedi
- Arama, H5'in beş ailesinde ve üç geliştirme kümesinde kuruldu: Lovell ve GREENBURST (H5'in pencereleri), Parkes'in 13 geliştirme kaydı.
- Yeni beş aile (`gercek/onay_aileleri.py`) hiçbir aramadan geçirilmedi. Yalnız enerji, genişlik ve en büyük eğim hesaplandı. İki aile rastgele eğridir
  (Gauss süreci, ilinti boyu 0,7 ve 0,35); üçü basamak, testere ve kancadır. Aileleri yöntemi yazan taraf seçti; bu bir sınırlılıktır.
- Parkes'in 57 test kaydı H6'da darbe araması ve alarm sayımı için kullanıldı. Serbest yol araması bu kayıtlara uygulanmadı.
- GREENBURST'ün gökyüzü görülmüştür; yeni olan sinyaller ve tohumdur. Süre provasında bir boş pencere ile bir bilinen darbe (S/N 40) işlendi; ikisi listede de vardır.

## Yöntem (donmuş)
8 s'lik pencere, low-rank temizleme, olayın ±1,5 s'i. `moduller/rf/serbest_yol.py`: bant 16 parçaya bölünür, her parçada ±0,16 s'ye kadar eğim denenir,
parçalar dinamik programlamayla sürekli bir ize bağlanır; eğim değişimi örnek başına 0,1 gürültü birimi ceza öder. Uyarı: yol puanı boş dünyaların (C16)
%98'liğini geçer. Uyarı veren pencerede puan = (yol - bilinen) / sqrt(1 + (0,05 yol)^2); bilinen, DM 0-700 eğrilerinin en iyi S/N'sidir. Puan, uyarı veren
bilinen sinyallerin (S/N >= 12) %95'liğini geçerse etiket "bilinmiyor", geçmezse "bilinen" olur. Yeni aileler hiçbir eşiğe girmez.

## İki kol
| | A: Parkes PMPS (57 test kaydı) | B: GREENBURST |
|---|---|---|
| Bant | 1234,5-1516,5 MHz, 48 kanal | 960-1920 MHz'den kesilen 1332,5-1732 MHz |
| Pencere | 2544 | 809 |
| Yeni aile başına S/N 20 (12 ve 40) | 40 (16'şar) | 24 (8'er) |
| Bilinen sinyal (S/N 12, 20, 40) | 384 | 192 |
| Boş bölge | 600 (her birinde 1 ileri, 2 dünya) | 139 (aynı) |
| Eşikler | öteki dört kattan; aynı anda alınan hüzmeler aynı katta | öteki iki dosyadan |

Her olay kendi 3 s'lik, örtüşmeyen gökyüzü bölgesindedir.

## Ölçütler (H5'tekilerle aynı, gevşetilmedi)
Her kolda dördü birden, yuvarlanmamış değerlerle:
- **K1:** S/N 20'de beş ailenin en az dördünde uyarı >= %80.
- **K2:** S/N 20'de "bilinmiyor" payı en az dört ailede >= %50 ve beş aile birlikte Wilson %95 alt sınırı > %50.
- **K3:** boş ileri veride uyarı oranının Wilson alt sınırı <= %5.
- **K4:** uyarı veren bilinen sinyallerde (S/N >= 12) yanlış "bilinmiyor" oranının Wilson üst sınırı <= %15.

**H10 desteklendi:** iki kolda dört ölçütün hepsi geçer. Biri kalırsa H10 desteklenmedi; hangi ölçütün hangi kolda kaldığı yazılır.

## İkincil, betimleyici
S/N 12 ve 40 satırları; aile ve tür dökümü; boş gökyüzünde "bilinmiyor" payı.

## Geliştirme sonucu (ön kayıttan önce, iyimser)
Yöntemin son hâli, H5'in beş ailesi, S/N 20; eşikler sınanan dosyaların dışından:

| | Parkes geliştirme | Lovell | GREENBURST |
|---|---|---|---|
| Uyarı (120 sinyal) | 120 | 118 | 114 |
| "Bilinmiyor" (120 sinyal) | 118 | 116 | 114 |
| K3: boş ileri veride uyarı | 22/661 | 0/100 | 1/139 |
| K4: yanlış "bilinmiyor" (Wilson üst sınırı) | 6/121 (%10,4) | 3/54 (**%15,1, kaldı**) | 8/118 (%12,8) |

- Lovell'de K4 geliştirme verisinde kaldı: oran %5,6, örnek 54. Ayar bunun için değiştirilmedi; Lovell onay kolu değildir.
- GREENBURST'te dalgalı aile K1'in %80'inin altındadır (18/24); ölçüt beş aileden dördünü ister.
- Geliştirmede üç şey değişti. Parçalar arası dönüş sınırı kaldırıldı. Ceza gürültü birimine çevrildi. Uyarı eşiği %95'ten %98'e çekildi, çünkü %95 ile
  Parkes geliştirme verisinde K3 kalıyordu (46/661). Aynı gözlemle Parkes kolundaki bilinen sinyal sayısı 192'den 384'e çıkarıldı. K1-K4 sınırları değişmedi.
- S/N 12'de "bilinmiyor" payı düşüktür (Parkes geliştirmede 27/40); iddia bu yüzden S/N 20 ile sınırlıdır.

## Koşu kuralı
MATLAB çapraz kontrolü (`matlab/serbest_yol_capraz.m`) geçtikten sonra kod dondurulur (SHA-256, `h10_donmus.json`), bu belge yüklenir, sonra iki kol birer kez koşar.
İki kol da bitmeden özet alınmaz. Hata veren pencere sessizce atılmaz: koşu durur, nedeni eke yazılır. Olumsuz çıkarsa bu veride dördüncü deneme yapılmaz.
