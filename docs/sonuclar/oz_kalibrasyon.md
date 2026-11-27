# 41. dal — Kendini kalibre eden sıfır dünyalar (sonuç)

Ön kayıt: `docs/superpowers/specs/2026-11-19-oz-kalibrasyon-onkayit.md` (sonuç görülmeden commit edildi). Tasarım:
`docs/superpowers/specs/2026-11-19-bilim-dongusu-design.md` (Bölüm B). Kod: `cekirdek/kalibrasyon_denetci.py`,
`moduller/rf/sifir_aileleri.py`, `gercek/oz_kalibrasyon.py`. Çıktılar: `data/gercek/oz_kalibrasyon/S{1,2,3,4}.json`.

## Ne yapıyor

Her koşuda sıfır dünya ailelerini (C: kanal blok permütasyonu, R: zaman tersi) üç sınamadan geçirir: (a) sinyal sızdırıyor
mu, (b) aletin parazit tarafındaki davranışını koruyor mu, (c) kendi içinde tutarlı mı. (a) ya da (b)'den kalan aile silinir
(kayıtta kalır); (c)'den kalan aile ya da aileler arası uyuşmazlık durumu "aralikli" yapar ve hız tek sayı yerine aralık
olarak bildirilir; hiç aile kalmazsa "yok" ve kova terfisi kapanır. Fiziksel boş (DM yan bantları) yalnız cetveldir.

## Ön koşul: R ailesinin sızıntısı

`s1_sizinti_r.csv` (200 ekleme): S/N 8'de 2/40, 15'te 1/40 → toplam 3/80 ≤ tavan 4/80 → R (a) geçti. Daha parlak darbelerde
sızıntı artıyor (S/N 30: 11/40, 60: 25/40, 120: 37/40); parlak ileri adayların ±2 s maskesi bunun için.

## Kapılar

| Sınama | Sonuç | Karar |
|---|---|---|
| **S1** Arecibo (S/N kuralı; retrospektif) | sertifika **gecerli**; eşik S/N 8.52; hız 0.96/sa, aralık 0.63–2.27/sa; C: a/b/c geçti (c p = 0.74); R: a/b geçti, c yetersiz (tek dünya). Cetvel (yan bant): 1 aday, 0.63/sa, aralık 0.016–3.5/sa → **uyumlu** | **TUTMADI** |
| **S2** Lovell (dondurulmuş Arecibo ağı) | sertifika **aralikli**; eşik 0.712; C: c **kaldı** (p = 0.0088), silinmedi; R: 0 aday / 0.50 sa (ters zaman, düzeltilmiş maske); hız 1.85/sa, aralık 0–7.93/sa. d25–d32 (hiç kullanılmamış): 8 aday / 3.97 sa = **2.01/sa** → aralığın içinde | **TUTTU** |
| **S3** sentetik temiz | sertifika **gecerli**, silme yok; C: 0 aday / 1.07 sa (aralık 0–3.5/sa), R: 1 / 0.089 sa (0.28–62.7/sa) → ikisi de 1/sa'i kapsar. **Gücü düşük:** dünya başına 5.3 dk veri; eşik tabanında (C eşik kümesinde 0.71 sa) | **TUTTU** |
| **S4** bozuk aile (td) | td (a) ile **silindi** (15. dal sızıntısı); C ve R kaldı | **TUTTU** |

MATLAB çapraz doğrulaması (S1 verisi, `matlab/oz_kalibrasyon_dogrulama.m`): **GEÇTİ** — eşik birebir; aile sayılarında en
büyük fark 2.5e-14; hız aralığı ve durum aynı.

## Yorum

1. **S2 asıl sonuçtur.** 40. dalda insanın sonradan bulduğu sorunu (dondurulmuş ağın yanlış alarm hızı dünyadan dünyaya
   taşınmıyor) sistem bu kez **kendisi** yakaladı: sertifika "aralikli". Tek sayıyla kalibre edilseydi "saatte 1" denirdi;
   yeni dünyalarda ölçülen hız 2.01/sa. Bildirilen aralık bunu kapsadı. Aralık geniş (0–7.93): kapının gücü düşük, neredeyse her makul hızda tutar;
   dürüst ama bilgi değeri sınırlı, dar bir aralık için daha çok dünya gerekir. C ve R için (a) ölçülmedi (uyarı).
2. **S1 tutmadı, ama nedeni ön kayıt tasarımı.** "Arecibo'da gerçek yanlış alarm sıfır dünyanın ~5 katı" bulgusu 19. dalda
   **CNN sınıflandırıcısıyla** ölçülmüştü. S1 ise S/N kuralıyla koştu; bu dedektörde yan bant cetveli sıfır dünya
   tahminiyle uyumlu (0.63/sa) — yakalanacak bir sorun yoktu. Ön kayıttaki "bilinen cevap" dedektöre özgüydü. Kapı
   değiştirilmedi; S1 TUTMADI olarak yazılır. CNN ile aynı sınama ayrı bir ön kayıtla yapılabilir.
3. **Sınırda değer:** R ailesinin (b) dağılım p'si 0.029 (α = 0.01, geçti). R tek dünyalı olduğu için (c) yapılamıyor;
   R'nin bağımsız ikinci bir gerçekleşmesi (ör. frekans çevirme) ileride eklenebilir (ikisi birlikte değil, ayrı dünya).
4. **Lovell'de (a) "yok":** Lovell için sızıntı ölçülmedi; C ve R (a) sınaması olmadan kullanıldı. Sertifika artık bunu
   uyarı olarak yazıyor ("(a) sızıntı ölçülmedi"); S2 sonucu değişmedi.

## Bu dalda bulunan ve düzeltilen hatalar

- **Bağımsız denetim (Görev 1–2):** (c)'den kalan ailede aralık küme hızlarını kapsamıyordu (Lovell'de 1.85–3.30 yerine
  0.76–4 kapsanmalıydı); Poisson aralığı k ≥ 130'da, binom büyük n'de taşıyordu; süresiz aile ve birincil seçimi; cetvelde
  süre 0. Hepsi testle yakalandı ve düzeltildi.
- **float32 eşik hatası (S2'de bulundu):** NumPy 2'de float32 puan dizisi float64 eşikle float32 hassasiyetinde
  karşılaştırılıyor; eşiği belirleyen aday "eşik üstü" sayılıyordu (S2'nin ilk koşusunda c p = 0.0265 → "gecerli"). Hata,
  40. daldaki değerle (p = 0.009) tutarsızlıktan fark edildi; puanlar float64'e çevrilerek düzeltildi ve testle bağlandı.
  S1/S4 (S/N, float64) etkilenmedi.

## Dal sonu genel denetimi (bağımsız ajan)

- **Lovell R ailesinin zaman koordinatı (düzeltildi):** `_is`, R adaylarının zamanını ters çevrilmiş parçanın içinden yazıyordu;
  parlak ileri maskesi ise ileri zamanda uygulanıyordu (Arecibo'da `L − merkez` dönüşümü vardı, Lovell'de yoktu). Analizde
  `gercek.lovell_ag.R_zamani_ileriye` ile ileri zamana çevrildi (testli; ağ puanları ve satır sırası değişmedi, Colab gerekmedi).
  Sonuç: R'deki tek eşik üstü aday parlak bir gerçek darbenin ±2 s'sine düşüyormuş → R sayımı 1 → 0; aralık 0.76–11.2 →
  0–7.93; S2 kararı değişmedi.
- **Ön kayıttan küçük sapma (S3):** S3'te sızıntı, ön kayıttaki S/N 8 ve 15 düzeyleri ve "eklemesizden büyük" ölçütü yerine
  yalnız S/N 15'te ve eklemesiz karşılaştırma olmadan ölçüldü. S3 yine de "gecerli" çıktı; sapma burada açıkça yazılır.
- **S3'te C sayımı 0:** eşik kuralı (izin = ⌊0.71 sa⌋ = 0) gereği eşik, eşik kümesinin en büyük puanının hemen üstünde; C
  aralığı (0–3.46/sa) 1/sa'i yalnız bu yüzden kapsıyor. Kapı düşük güçlü.
- MATLAB doğrulaması (a) sınamasını kapsamıyor (girdi yalnız S1'in b, c, hız ve kararı).
- Denetlenip sorun bulunmayanlar: `sizinti_olc` d/td/tn davranışı (gerileme yok), dünya kümeleri ve saatler, katalog dışlama,
  alet bölgesi, cetvel payı, Colab yalnız-puan kipi (doğru ağırlıklar, dal-40 dosyası ezilmiyor), S4 gerekçesi.

## Sınırlar

- Tek dedektör ve iki alet; aileler yalnız C ve R. Z (periyodiklik) alt proje 3'te.
- Arecibo sonuçları retrospektif (veri daha önce görüldü).
- Kova bağlantısı çekirdekte ve NADİR parça hattında var; canlı arayüz kartında sertifika gösterimi henüz yok.

---

# 62. dal (F1) — Evrişimli ağ için sertifika ve yan bant cetveli (sonuç, 26 Kasım 2026)

Ön kayıt: `docs/superpowers/specs/2026-11-26-cnn-sertifika-f1-onkayit.md` (4c46e91; sonuçtan önce commit edildi; **kör değil**:
girdiler 18. ve 19. dallarda görülmüştü). Kod: `gercek/oz_kalibrasyon_cnn.py`. Çıktı: `data/gercek/oz_kalibrasyon/F1_cnn.json`.
Test: `testler/test_oz_kalibrasyon_cnn.py` (5).

## Kapılar

| Kapı | Sonuç | Karar |
|---|---|---|
| **G0** 18. dalın gün eşikleri ve B/C sayıları yeniden üretilir | eşikler 1e-12 içinde aynı; 19/8 ve 18/9 | **TUTTU** |
| **G1** tüm adaylarla cetvel sertifikayla uyumsuz | sertifika 1.06/sa (0.80–1.38); cetvel 8 aday / 1.72 etkin sa = **4.65/sa (2.01–9.17)** → uyumsuz | **TUTTU** |

Sertifika: iki gün de **gecerli** (C ailesi; (b) geçti, (c) p = 0.66 ve 0.37); uyarı: "(a) sızıntı ölçülmedi". Birleşik:
54 eşik üstü aday / 50.9 dünya saati.

## Betimleyici (G2, duyarlılık)

| Değişke | k | yan bant payı f (57644 / 57645) | cetvel hızı /sa (95%) | sertifikayla |
|---|---|---|---|---|
| i tümü | 8 | 0.53 / 0.56 | 4.65 (2.01–9.17) | uyumsuz |
| ii DM 612–620 hariç | 5 | 0.47 / 0.39 | 3.63 (1.18–8.48) | uyumlu (kıl payı: 1.18 ≤ 1.38) |
| iii ayrıca dosya sonu hariç | 4 | 0.37 / 0.39 | 3.32 (0.91–8.51) | uyumlu |

Ön kayıtlı yazma kuralı: **"yalnız i'de uyumsuz"** → v5 ifadesi korunur ("probably optimistic; the size depends on the sideband
limits and candidate rules"), cetvel aralığı Results'a eklenir.

## Yorum

- Motor, CNN için sıfır dünya hızının ileri veride tutmadığını tüm adaylarla **kendisi işaretledi**: 41. dalın S1'inde S/N
  kuralıyla göremediği sorun, sorunun ölçüldüğü dedektörde görünür oldu.
- Nokta kestirimler üç değişkede de sıfır dünya hızının 3–4.7 katı; fark ancak 612–620 kümesi çıkarılınca istatistiksel
  olarak ayırt edilemez hale geliyor. Bu, 19. daldaki "2–5 kat" okumasını destekler; kesin bir oran vermez.
- Sınırlar: kör değil; yan bant sayısı küçük (4–8); f payı sıfır dünyaların DM dağılımına dayanır; (a) CNN için ölçülmedi.
- MATLAB çapraz doğrulaması (`matlab/cetvel_capraz.m`, girdi `araclar/f1_matlab_icin.py`; 26 Kasım, kullanıcı): **GEÇTİ**.
  İki günde sertifika (eşik fark 0; aile istatistikleri en büyük fark 1.2e-15; durum aynı), birleşik aralık 2.6e-15, üç
  değişkede k, f, etkin saat, cetvel aralığı ve uyum aynı (en büyük fark 5.3e-15).

---

# 64. dal (F2) — Lovell sıfır dünyalarında sızıntı (sonuç, 26 Kasım 2026)

Ön kayıt: `docs/superpowers/specs/2026-11-26-lovell-sizinti-f2-onkayit.md` (e550a81; ekleme yapılmadan). Kod:
`gercek/lovell_sizinti.py`, test `testler/test_lovell_sizinti.py` (4). Çıktı: `data/lovell/sizinti/{sizinti.csv, ozet.json,
sertifika_F2.json}`.

| Hedef S/N | C (kanal blok permütasyonu) | R (zaman tersi) |
|---|---|---|
| 8 | 0/40 | 0/40 |
| 15 | 0/40 | 0/40 |
| 30 | 0/40 | 1/40 |
| 60 | 5/40 | 0/40 |
| 120 | 21/40 | 9/40 |

- **K1** (C, S/N 8 + 15 ≤ 4/80): 0/80 → **TUTTU**. **K2** (R): 0/80 → **TUTTU**.
- Parlak darbeler sızıyor (Arecibo'daki gibi); bu yüzden dünya adayları parlak ileri adayların (S/N ≥ 15) ±2 s'sinde maskelenir.
- **Sertifika (ön kayıtlı etki):** (a) iki ailede "gecti"; aile silinmedi; durum **aralikli** (değişmedi, (c) kaldı p = 0.0088);
  hız 1.85/sa, aralık 0–7.93/sa; "(a) sızıntı ölçülmedi" uyarısı kalktı. S2 kapsaması değişmedi (2.01/sa aralıkta).
- **Koşu notu:** bilgisayar pilde uykuya alındı; koşu sürerken ikinci bir koşu başlatıldı ve 19 iş iki kez yazıldı. Yinelenen
  satırların değerleri birebir aynıydı (iş deterministik); ilk kopyalar tutuldu. Kapı düzeylerinde (8, 15) yineleme yoktu.
- MATLAB: `matlab/lovell_sizinti_capraz.m` (girdi `data/lovell/sizinti/sizinti_sayisal.csv`, `ozet_py.csv`; 26 Kasım,
  kullanıcı): **GEÇTİ** — on düzeyin hepsinde sayımlar aynı, K1 ve K2 TUTTU.
