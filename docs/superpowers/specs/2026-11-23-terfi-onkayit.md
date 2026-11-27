# 46b. Dal — Bilinmeyenden imzaya terfi kuralı ve kendini geliştirme (bilim döngüsü, alt proje 6, ikinci parça; ön kayıt)

Tarih: 23 Kasım 2026. **Hiçbir 46b sonucu görülmeden yazıldı.** Öneri kaynağı: ajan B, aday 2
(`docs/literatur/2026-11-19-ajan-B-hipotez.md`); kümelerin sıfır dünyada kalibrasyonu ajan A, B4.

## Soru

Kitaplığın açıklayamadığı (K4) bileşenler bağımsız gözlemlerde tekrarlıyorsa sistem bunu fark edip yeni bir imza önerebilir
mi; önerilen imza, öneriyi üreten verinin dışında, yeni türü açıklayıp boş veride ve bilinen türlerde yanlış kabul üretmeden
çalışır mı?

## Yöntem

- **Yeni tür (deney için):** `gulumseme` — tek darbe, varış gecikmesi frekansta parabolik: gecikme = 0.5 s · ((ν − ν_orta) /
  (bant/2))². T1, T2, T3 tekdüze olduğu için onu açıklayamaz. S/N 30, 2 ms (`gercek/bilinmeyen_tur.py`).
- **Gözlem:** 16 s sentetik alet (tohum = bağımsız gözlem). Bölge seçimi ve dört şablonlu kapı 44c'deki gibi (80 C dünyası,
  α/4). Hiçbir şablon kabul edilmezse bölge **K4**.
- **Serbest iz** (`moduller/rf/iz.py`): kanal başına varış zamanı, komşu kanallar arası kayma ≤ 64 örnek olan en güçlü yol
  (Viterbi; kanal serisi 4 örnekle düzleştirilir). İz puanı = yol toplamı / √(aktif kanal). Tanımlayıcı = izin 8 bant
  medyanı (s), ortalaması çıkarılmış.
- **Terfi önerisi:** K4 üyelerinden iz puanı ≥ s0 ve iz açıklığı (en büyük − en küçük bant) ≥ 0.02 s olanlar (dağılmamış
  izler bilinen "anlık" sınıfıdır, yeni tür sayılmaz). Tanımlayıcıları arasındaki RMS uzaklık ≤ d0 olan üyeler bağlanır;
  bağlı bileşen ≥ 5 farklı gözlemden oluşuyorsa **terfi önerisi**. Önerilen biçim = üyelerin tanımlayıcı ortalaması.
- **Kalibrasyon (öneri verisinden ayrı):** 80 sıfır gözlem (tohum 49600–49679), kapısız (hepsi K4 sayılır: muhafazakâr).
  s0 = iz puanlarının 95. yüzdeliği. d0 = 0.005–0.100 s ızgarasında (0.005 adım), 30 gözlemlik 200 önyükleme kampanyasında
  (rng 49800 + b) öneri olasılığını ≤ 0.05 tutan en büyük değer.
- **İnsan onayı:** gerçek kullanımda terfi bir insan onayı ister. Bu deneyde onay, ölçülen şeyin önerinin kendisi olması için
  otomatik verilir ve öyle yazılır.
- **T5 (terfi edilen şablon):** önerilen biçim, kanallara doğrusal ara değerlemeyle yayılır; ölçek çarpanı 0.7–1.4 (8 değer)
  ve zaman serbest. Yok edici aile C. Kazanç ve bileşen T2 ile aynı yolla.

## Veri (tohumlar)

- **A (öneri):** 30 gülümseme (49000–49029) + 30 sıfır (49100–49129).
- **P1 sıfır kümesi:** 40 sıfır (49700–49739), dört şablonlu kapı + iz.
- **B (onay, A'dan ayrı):** 20 gülümseme (49200–49219), 20 sıfır (49300–49319), 20 bilinen (49400–49419), 20 ters
  (49500–49519). T5 kapısı (80 C dünyası, tek sınama, α = 0.05) ve T1 (iki işaret) kazancı.

## Kapılar

- **P1 (öneri yanlış alarmı):** P1 sıfır kümesinden 30 gözlemlik 200 önyükleme kampanyasında (rng 49900 + b) herhangi bir
  terfi önerisi çıkma oranı ≤ 0.10.
- **P2 (öneri gücü):** A kampanyasında, üyelerinin ≥ 0.8'i gülümseme olan ve K4'e düşen gülümsemelerin ≥ 0.5'ini içeren bir
  öneri var.
- **P3 (kendini geliştirme):** B gülümsemelerinde T5 kabulü ≥ 0.8; B sıfırlarında T5 kabulü ≤ 0.10.
- **P4 (eski kararlar korunur):** B bilinen ve ters bölgelerinde T5 kazancı, en iyi T1 kazancından küçük (karar T1'de kalır)
  oranı ≥ 0.9.
- **P5 (korunum):** tüm uydurmalarda ≤ 1e-9.
- Betimleyici: A'daki gülümsemelerin K4'e düşme oranı; önerilen biçim; B'de T5 eklenince değişen karar sayısı.

## Tasarım aşaması gözlemi (kapı değil)

Aralık dışı rastgele tohumlarla (4 gülümseme, 4 sıfır, 2 bilinen) izin biçimi görüldü: gülümsemede U biçimi (kenarlar ≈ +0.23
s, orta ≈ −0.16 s), sıfırda düz iz, bilinende tekdüze süpürme. Bu, yöntemin uygulanabilirliğini göstermek için yapıldı.

## Sınırlar

Yeni tür sentetiktir ve deney için tanımlanmıştır; gerçek veride terfi ayrı bir ön kayıt ister. Sıfır kümeleri önyükleme
kampanyalarında yeniden kullanılır (bağımsız değil).

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.

## Uygulama notu (23 Kasım 2026, hiçbir 46b sonucu görülmeden)

Önerilen biçim, tanımlayıcıların (8 bant medyanı) değil, üyelerin **tam çözünürlüklü izlerinin** (aktif bant boyunca 64
noktaya doğrusal ara değerleme, ortalaması çıkarılmış; `moduller.rf.iz.bicim_tam`) ortalamasıdır. Neden: birim testinde 8 bant
medyanı U'nun kenarlarını düzleştirdi ve 2 ms'lik darbede T5 kazancı T1'in altında kaldı (tek bölgelik test, aralık dışı
tohum). Kümeleme (bağlama) 8 bantlık tanımlayıcıyla yapılır; kapılar değişmez.
