# 47c. Dal — Işık eğrisinde çok dönemli değişim: KIC 8462852 (bilim döngüsü, alt proje 7; ön kayıt)

Tarih: 24 Kasım 2026. **Hiçbir 47c özelliği hesaplanmadan yazıldı.** Veriden yalnız FITS başlıkları okundu (A0): 18 çeyrek
(Q0–Q17), uzun kadans, DATA_REL 25, çeyrek başına 476–4780 satır. **A0 bulgusu:** yıldız çeyrekten çeyreğe 4 CCD modülü
arasında döner (24, 10, 2, 16; Q0–Q1 ikisi de 24). Bu yüzden çeyrekler arası mutlak parlaklık (seviye) aleti de taşır. İndirme
planı: `2026-11-24-47bc-indirme-plani.md`. Çekirdek değişmez: `cekirdek/zaman_degisim.py` (47a).

## Soru

Motor, alanından bağımsız 47a çekirdeğiyle yeni bir veri türünde (ışık eğrisi) cevabı bilinen bir "vardı / yok" değişimini
buluyor mu? Bilinen cevap (literatür, Boyajian ve ark. 2016): derin sönümler Q8'de (≈ gün 792) ve Q16–Q17'de (≈ gün
1519–1568). Diğer çeyreklerde daha küçük sönümler bildirilmiştir. Bu bir **beklentidir, kanıt değil**; kapılar bu beklentiyi
sınar.

## Modül (`moduller/isik/donem.py`)

- Girdi: PDCSAP_FLUX, yalnız SAP_QUALITY = 0 ve sonlu değerler. Özgün dosya salt okunur açılır (astropy, memmap).
- Dönem = çeyrek (E = 18). Çeyrek kendi medyanına bölünür: f = F / medyan − 1.
- **Sönüm doluluğu:** çeyreğin kendi medyan/MAD'ine göre z = (f − medyan(f)) / (1.4826 · MAD). Doluluk, z < −5 olan
  kadansların oranıdır (yalnız aşağı yön). Çeyrek zaman sırasıyla 16 parçaya bölünür; dönem değeri parça oranlarının
  ortalaması, se = parça std / √16. Ölçü çeyreğin kendi gürültüsüne göre ölçeklendiği için modül değişimine duyarsızdır.
- **Merkez doluluğu (kontrol):** aynı tanım MOM_CENTR1 ve MOM_CENTR2 için iki yönlü |z| > 5 ile hesaplanır; iki eksenin
  oranlarının ortalaması alınır. Sönüm yıldızdansa ışık merkezi kaymaz.
- **Seviye (betimleyici):** log₁₀(çeyrek medyanı SAP_FLUX) − tüm çeyreklerin medyanı. Modülle karışık olduğu bilindiği için
  sınanmaz, yalnız tablo halinde verilir.
- **Korunum:** f = 0 + f (çeyrek medyanı + kalıntı) her çeyrekte; biçim uydurmasında y = uydurma + kalıntı.

## Sınama

- 47a çekirdeği aynen kullanılır: DL τ², S = max_c z_c² (iki yanda ≥ 3 dönem), 999 dönem permütasyonu. Tohumlar: sönüm
  doluluğu 55000, merkez doluluğu 55001. Tek yıldız, iki ölçü; çoklu sınama yok, her biri α = 0.05'te.
- Biçim yarışı (`bicim`, doluluk = True) yalnız reddedilen seride yapılır.

## Kapılar

- **C1 (bilinen cevabın yeri):** sönüm doluluğu en yüksek iki çeyrek {Q8, Q16, Q17} içinde.
- **C2 (değişim saptama):** sönüm doluluğu serisinde permütasyon p ≤ 0.05.
- **C3 (yıldızdan mı):** merkez doluluğu serisinde p > 0.05 **ve** merkez doluluğu en yüksek çeyrek, sönüm doluluğu en
  yüksek çeyrekle aynı değil.
- **C4 (korunum):** ≤ 1e-9.
- **Betimleyici:** çeyrek başına sönüm doluluğu, merkez doluluğu ve seviye (modül sütunuyla). Biçim sınıfı ve değişim dönemi
  raporlanır, kapı değildir. Neden: 47a'nın biçim dağarcığında tek dönemlik olay yoktur. Tümsek en az 2 dönem ister ve son
  dönemi içeremez; bu yüzden Q8'deki tek çeyreklik olay ve serinin sonundaki Q16–Q17 sınıflandırma dışında kalabilir. Bu
  önceden bilinen bir sınırdır.

## Çapraz doğrulama

Sönüm doluluğu MATLAB'da bağımsız yazılır (`matlab/isik_capraz.m`). Python'un yazdığı aynı ara girdi (çeyrek başına
normalize akı, CSV) kullanılır; 18 değer ve se farkı ≤ 1e-12 olmalıdır.

## Sınırlar

Tek yıldız ve tek bilinen cevap: bu bir genelleme değil, alan değişiminde çekirdeğin "çalışıyor mu" denetimidir. Çeyrek eşit
uzun değildir (Q0, Q17 kısa) ve kısa çeyrekte se büyür. Merkez testi yalnız bir göstergedir; sönümün nedenini söylemez.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.
