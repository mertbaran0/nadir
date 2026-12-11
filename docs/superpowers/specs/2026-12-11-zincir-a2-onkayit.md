# Ön kayıt — Zincir adım 3: A2 yönetici (triyaj) motor yolunda (78. dal)

Tarih: 11 Aralık 2026 (gece). Sonuçlardan önce yazıldı ve commit edildi; sonradan değiştirilmez (yalnız tarihli düzeltme).

## Amaç

56. dalda yönetici (`cekirdek/yonetici.py`), Arecibo'da tek eşik yerine risk sınıfına göre eşik kullanarak aynı yanlış alarm
oranında +5 katalog darbesi kazandırmıştı. Bu dal, yöneticiyi **değiştirmeden** Lovell zincirine bağlar. Zincirin buraya
kadarki halkaları A0 + A1 (76), A8 (77), A3 + A4 + A6 (75a çekirdek ve tanı).

## Yöntem (56. dalın tarifi, Lovell'e taşınmış)

**Risk.** Her dosyanın 8 s'lik blokları için, d25–d32 dünyalarındaki temiz (parlak maske dışı) motor adaylarının sayısı.
Bu dünyalar 75b'nin eğitim dünyalarıdır; sınama darbeleri girmez. Sınıflar `risk_siniflari` ile kurulur: en riskli %5
kırmızı, sonraki %15 sarı, kalanı yeşil. Sınıflama bütün dosyaların blokları birlikte havuzlanarak yapılır.

**Bütçe.** Eşik dünyaları T = d33–d40, maske dışı. Toplam izin `floor(1 × T saati)`, yani 72. dal kuralı. Hedef, d25–d28
dünyalarına motor yolundan eklenmiş darbelerdir (75b eklemeleri). Bir eklemenin kola uygun olması için motorun onu bulmuş
olması ve kolun süzgecinden geçmesi gerekir; hedefin puanı bulunan S/N'dir. Dağıtım `butce_dagit` ile yapılır. Kazanç yoksa
küresel eşik kullanılır.

**Kollar.**

- **Y_E:** zincirin bilinen kaynak modu. Tanı, A8'in otomatik penceresiyle (550.1–582.1) H1; puan S/N. Küresel karşılığı
  77'deki E_oto (24/24).
- **Y_S:** kör mod. Tanısız, bütün adaylar; puan S/N. Küresel karşılığı 75b'deki S_k (22/24).

**Değerlendirme.**

- Denetim dünyaları C = d41–d44: sınıf başına eşikle aşım sayısı. T'ye karşı iki yönlü iki terimli sınama yapılır; kural
  `standart_72` ile aynıdır.
- 24 sınama darbesi ±0.05 s eşleşmeyle aranır.
- Ayrı tutulan eklemeler: d29–d32 dünyalarına eklenmiş darbeler. Bunlar bütçe dağıtımında kullanılmaz. Her birinin
  yakalanıp yakalanmadığı, yönetici eşiğiyle ve küresel eşikle ayrı ayrı belirlenir.

## Kapılar

| Kapı | Ölçüt |
|---|---|
| Y1 kalibrasyon | Y_E ve Y_S'nin ikisinde de yönetici eşikleriyle C'de P ≥ 0.01 |
| Y2 zarar | Her kolda küresel eşiğin bulup yöneticinin kaçırdığı sınama darbesi ≤ 1 |
| Y3 kazanç | Y_S'de ayrı tutulan eklemelerde yönetici, küreselden çok yakalar: tek yönlü kesin McNemar P < 0.05 |

Betimleyici olarak raporlanır:

- her kolda yöneticinin ve küreselin bulduğu darbe sayısı;
- sınıf başına blok sayısı ve izin;
- `kullan` kararı ("yonetici" ya da "kuresel");
- Y_E'nin ayrı tutulan eklemelerdeki McNemar sonucu.

## Önceden yazılmış beklenti (kanıt değil)

- Y_E zaten 24/24 bulduğu için orada kazanç olamaz. Soru yalnız zarar ve kalibrasyondur.
- Y_S'de 56. daldaki kazanç (Arecibo, +5/119) Lovell'e taşınmayabilir. Lovell'in yanlış alarmları zamanda yığılmıyorsa
  yönetici küresele döner ve Y3 tutmaz. Bu durumda "yönetici gerektiğinde devreye girer, burada girmedi" diye raporlanır.

## Çapraz doğrulama

MATLAB, Python'un verdiği sınıf etiketleri ve puanlar üzerinde şunları bağımsız olarak yeniden hesaplar:

- sınıf eşikleri (izin paylarından);
- C kalibrasyonu;
- bulunan darbeler;
- ayrı tutulan eklemelerde McNemar.

Bütçe dağıtımının dinamik programlaması MATLAB'da kaba kuvvetle doğrulanır. Üç sınıfa bütün izin bölüşümleri denenir;
en çok hedef yakalayan bölüşümün değeri Python'unkine eşit olmalıdır.
