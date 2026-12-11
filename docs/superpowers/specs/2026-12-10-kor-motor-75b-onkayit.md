# 75. dal — Kör bütün motor ve ağın ince ayarı (75b): ÖN KAYIT

Tarih: 10 Aralık 2026. Bu belge hiçbir 75b sonucu hesaplanmadan commit edilir; değişiklik yalnız tarihli ek (erratum) olur.

## Neden

75a (docs/sonuclar/tam_motor.md) bütün motorun 24/24 bulduğunu, ama kazancın tamamının tanının kimlik testinden (kaynağın
bilinen DM penceresi 540–600) geldiğini gösterdi (tanı kararı = DM penceresi, 321/321). Yeni kaynak aramasında bu bilgi
yoktur. 75b iki soruyu sorar: (1) kimlik bilgisi olmadan (kör) bütün motorun tanısı S/N kuralına bir şey ekliyor mu?
(2) Ağ, motorun kendi temizlediği Lovell resimleriyle ince ayar görünce kör aramada dondurulmuş ağı geçiyor mu?

## Veri ve dünyalar

- Değerlendirme: 75a ile aynı — Lovell sınama grubu (23 dosya, 24 darbe), eşik dünyaları d33–d40, denetim d41–d44, 72. dalın
  parlak maskesi, ±0.05 s eşleşme, saatte 1 yanlış alarm kuralı (`gercek.standart_72.yontem`).
- Eğitim: yalnız ayrılmış ve hiç kullanılmamış **d25–d32** dünyaları (31 dosya). Olumsuz örnek: bu dünyalardaki motor
  adayları. Olumlu örnek: aynı dünyalara eklenen yapay darbeler (40. dal deseni; dünya başına dosya başına 6 ekleme; S/N
  6–30 log-düzgün; DM 455–645), motorun aynı yolundan (çekirdek döngüsü + temizlik) geçmiş resimler. Gerçek liste
  darbelerinin hiçbiri ve d33–d44 eğitimde kullanılmaz. Doğrulama (erken durma, sıcaklık): d31–d32; eğitim: d25–d30.
- Dünyalar permütasyonla yapılır (kanal blokları); gerçek darbelerin dağılım yapısı bozulur, bu yüzden 31 dosyanın dünyaları
  kullanılabilir (40. dal ve 72. dal ile aynı uygulama).

## Kollar (hepsi bütün motor: çekirdek döngüsü, korunum, BİLİNMİYOR, kova; tanı tablosu yalnız "on" grubundan)

- **E_k (kör motor):** tanı kimlik testi OLMADAN (yalnız sınır, dm0, tek_kanal); tanı H1 diyen adaylar, puan S/N.
- **E_kN (kör motor + dondurulmuş ağ):** aynı uygun küme, puan 72. dalın dondurulmuş ağı (pA).
- **E_kN2 (kör motor + ince ayarlı ağ):** aynı uygun küme, puan ince ayarlı ağ.
- **S_k (taban):** aynı hatta tanısız bütün adaylar, puan S/N (75a'da aynı hat 22/24 verdi; yeniden hesaplanır).
- Betimleyici: N2'nin kimlikli 75a kümesindeki sonucu (E_N2).

Uygulama tutarlılık denetimi (kapı değil ama ilk bakılır): yeni koşuda kimlikli E yeniden hesaplanır ve 75a'nın 24/24,
eşik 6.911 sonucunu birebir vermelidir; vermezse değerlendirme durur ve neden yazılır.

## Ağın ince ayarı (Colab GPU; dondurulmuş Arecibo ağından başlar)

40. dalda Lovell'de sıfırdan eğitim başarısız oldu (8/24, az olumsuz örnek). Bu yüzden baştan eğitim yapılmaz: iki Arecibo gün
modelinin ağırlıklarından başlanır; öğrenme oranı 1e-4, Adam, en çok 30 tur, sınıf ağırlıkları dengeli, d31–d32 doğrulama
kaybında 5 tur sabır ile erken durma; sonra doğrulamada sıcaklık ölçeklemesi. Puan = iki ince ayarlı modelin olasılık
ortalaması (pA ile aynı ön işleme). Tohum 75. Ağırlıklar `data/model/agirlik_lovell75_*.npz` olarak yazılır, SHA-256 kaydedilir;
yerel puanlama `gercek.ag_numpy` ile (torch'suz). Eğitim bir kez yapılır; hiperparametre taraması yoktur.

## Kapılar (önceden; T = tuttu, X = tutmadı)

- **K (korunum):** yeni koşunun her parçasında en büyük hata < 1e-9.
- **C_Ek, C_EkN, C_EkN2, C_Sk (kalibrasyon):** d41–d44 aşım sayısı, d33–d40 ile iki yönlü binom `P ≥ 0.01`.
- **G1 (kör tanı):** E_k ≥ 23/24 (Heimdall + FETCH düzeyi, ikisi de kimlik bilgisi kullanmaz).
- **G2 (ince ayar işe yaradı mı):** E_kN2, E_kN'den çok bulur; tek yönlü kesin McNemar `P < 0.05`.
- **G3 (ince ayarlı ağ kör aramada):** E_kN2 ≥ 23/24.
- **V (eğitim akıl sağlığı, betimleyici):** doğrulama dünyalarında (d31–d32) ekleme ↔ aday AUC; değeri ne olursa olsun
  değerlendirme yapılır, AUC < 0.9 ise yorumda uyarı yazılır.

## Önceden yazılmış beklenti (kanıt değil)

- Kör tanı: 37. dalda tanı Lovell'de T2 testinde başarısızdı (dünya adaylarının çoğunu H1 saydı); kimlik olmadan eleme gücü
  düşük olabilir. E_k'nin S_k (≈22) civarında kalması beklenir; G1'in tutmaması olasıdır.
- İnce ayar: 40. dalın dersi nedeniyle belirsiz. Dondurulmuş ağın kör sonucu (72. dal N, 19/24) bilinir; G2 için ince ayarın
  ağın 72. dalda kaçırdığı darbelerden en az 5'ini, hiçbirini kaybetmeden kazandırması gerekir (24 darbede yüksek çıta).
- Sonuç ne olursa olsun olduğu gibi yazılır; tutmayan kapılar makaleye tutmadı diye girer.

## Güç notu

24 darbe ile McNemar ancak en az 5 tek yönlü uyumsuz çiftle 0.05'in altına iner. G1 ve G3 eşitlik düzeyi denetimidir,
üstünlük iddiası değildir. Kalibrasyon kapıları 72. dalla aynı düşük güçtedir.

## Uygulama sırası

1. Testler önce (`testler/test_kor_motor_75b.py`): kimliksiz tanının kimlik testini kullanmaması; eğitim kümesinin yalnız
   d25–d32 ve d33–d44 / liste darbesi içermemesi; eğitim/doğrulama dünya ayrımı; ekleme resminin motor yolundan gelmesi;
   tutarlılık denetimi işlevi.
2. Kod: `gercek/kor_motor_75b.py` (yerel tarama: değerlendirme dünyaları + ileri tanı testleriyle yeniden, eğitim dünyaları ve
   eklemeler; iş başına diske yazar ve sürer), `colab/ince_ayar_75b.py` (eğitim, kullanıcı çalıştırır).
3. Değerlendirme, `docs/sonuclar/kor_motor.md`.
4. MATLAB çapraz doğrulaması: eşik, binom ve McNemar hesapları kayıtlı girdilerden (`matlab/kor_motor75b_capraz.m`).
