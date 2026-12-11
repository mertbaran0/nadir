# 75. dal — Bütün motor sınavı (75a): ÖN KAYIT

Tarih: 9 Aralık 2026. Bu belge, hiçbir 75a sonucu hesaplanmadan commit edilir; değişiklik ancak tarihli ek (erratum) olarak yapılır.

## Neden

Hakem (iç, iki tur) ve agy incelemesi aynı noktayı buldu: makaledeki radyo sonuçları motorun çekirdek döngüsünü atlıyor
(Ek Not 11). Korunum kontrolü, BİLİNMİYOR yarışı, kovalar ve ayırıcı tanı birlikte hiç eşit yanlış alarmda ölçülmedi.
Kullanıcının hedefi: motorun bütünüyle değerlendirilmesi. 75a bunu, yeni eğitim yapmadan, var olan parçalarla ölçer.
Ağın yeniden eğitimi (75b) ayrı bir ön kayıttır ve 75a sonucundan sonra yazılır.

## Veri ve dünyalar (72. dalla aynı, karşılaştırılabilirlik için)

- Lovell sınama grubu: 23 dosya, listedeki 24 eldeki darbe (28. dal bölmesi; `gercek/lovell_tani.py` `grup = "sinama"`).
- Sıfır dünyalar: etkin kanallar, beş bitişik blok, tam kanal çözünürlüğü (72. dal tanımı). Eşik dünyaları `d33–d40`,
  denetim dünyaları `d41–d44`. Parlak ileri maske: ileri S/N ≥ 15 adayların ±2 s'si (72. dal kuralı).
- `d25–d32` dokunulmaz (75b ve sonrası için ayrılmış).

## Kollar

- **E (bütün motor):** Her 8 s parça `moduller/rf/parca_cekirdek.parca_cekirdek` ile çekirdek döngüsünden geçer
  (SVD zemin + aday darbe ayrıştırıcıları, her adımda korunum, BİLİNMİYOR yarışı, kova). Puanlayıcı: Lovell ayırıcı tanısı
  (`TaniPuanlayici`), olabilirlik tablosu **yalnız "on" grubundan** kurulur (sınama grubunun darbeleri tabloya girmez;
  37. dal çapraz doğrulamasıyla aynı bölme). Bir aday ancak tanı kararı H1 (gerçek darbe) ise uygundur. Uygun adayların
  puanı S/N'dir. Eşik: `d33–d40` üzerinde saatte 1 yanlış alarm (72. dal kuralı: maskeli saatle kaçıncı en yüksek puan).
- **E_N (bütün motor + dondurulmuş ağ):** Aynı uygun aday kümesi, 72. dalın dondurulmuş ağıyla (N) puanlanır; eşik aynı kuralla.
- Karşılaştırma kolları 72. daldan **yeniden hesaplanmaz**, kayıtlı sonuçları kullanılır: ağ N 19/24, S/N kuralı S 22/24,
  Heimdall + FETCH (temiz) H 23/24.

Darbe eşleşmesi: 72. dal kuralı (listedeki zamanın penceresinde eşiği aşan uygun aday).

## Kapılar (hepsi önceden; T = tuttu, X = tutmadı)

- **K (korunum):** E'nin işlediği her parçada (ileri ve 12 dünya) `en_buyuk_hata < 1e-9`. Tek bir parça bile geçmezse X.
- **C_E, C_EN (kalibrasyon):** `d41–d44` aşım sayısı, `d33–d40` sayısıyla iki yönlü binom testinde `P ≥ 0.01`.
- **G1 (ana):** E, 24 darbeden **en az 23** bulur (H ile aynı düzey).
- **G2:** E_N, ağ N'ye göre daha çok bulur: tek yönlü kesin McNemar `P < 0.05` (yalnız E_N'nin bulduğu en az 5, yalnız N'nin
  bulduğu 0 olmalı).

Betimleyici (kapı değil): ileri adayların kova dağılımı ve BİLİNMİYOR payı; tanının elediği dünya adayı oranı; E ile S ve
H arasındaki farklı darbeler; eşiğin saatlik oranı ve 32 dünya alt kümesi duyarlılığı yapılmaz (sonraki iş).

## Önceden yazılmış beklenti (kanıt değil)

63. dal tanının Lovell'de basit DM kesimiyle aynı ayrımı yaptığını gösterdi (110/110). Arama zaten DM 450–650'de.
Bu yüzden E'nin S/N kuralından (22) çok farklı olmaması beklenir; G1'in tutmaması olasıdır. G2 için ağın kaçırdığı 5 darbeyi
tanı süzgeci kurtarmalıdır; bu da belirsizdir. Sonuç ne olursa olsun olduğu gibi yazılır.

## Güç notu

24 darbe ile birkaç darbelik farklar kapı geçemez; G1 bir eşitlik düzeyi denetimidir, üstünlük iddiası değildir.
Kalibrasyon kapısı 72. dalla aynı düşük güçtedir (3 kat aşımı ~0.25 olasılıkla yakalar).

## Uygulama sırası

1. Testler önce (`testler/test_tam_motor_75.py`): sentetik parçada korunum, "on" grubu tablosunun sınama darbelerini
   içermemesi, eşik kuralının 72. dal işleviyle aynı sonucu vermesi, eşleşme kuralı.
2. Kod: `gercek/tam_motor_75.py` (iş başına diske yazar, kaldığı yerden sürer).
3. Çalıştırma (yerel), değerlendirme, `docs/sonuclar/tam_motor.md`.
4. MATLAB çapraz doğrulaması: eşik ve binom/McNemar hesapları kayıtlı girdilerden (`matlab/tam_motor75_capraz.m`).
