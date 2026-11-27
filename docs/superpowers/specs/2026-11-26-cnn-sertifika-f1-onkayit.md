# 62. Dal (F1) — Evrişimli ağ için yan bant cetvelli kalibrasyon sertifikası (ön kayıt)

Tarih: 26 Kasım 2026. **Sertifika ve cetvel bu dedektör için hiç hesaplanmadan yazıldı.**

## Neden

Hakem raporu (A4, F1): makalenin manşeti "Arecibo'da saatte 1 yanlış alarmda 119/133" evrişimli ağın (CNN, 18. dal)
sonucudur. 41. dalın öz kalibrasyon sertifikası ise yalnız S/N kuralıyla koşuldu (S1). Yan bant fazlası (9 aday, beklenen
1.57; 19. dal) CNN ile ölçülmüştü. Sertifika CNN için koşulmadıkça manşetteki hızın fiziksel bir sıfırla denetlendiği
söylenemez.

## Dürüstlük notu: bu sınama kör değildir

Girdilerin hepsi önceden görüldü: CNN puanları (`data/gercek/derin_ag/puanlar.npz`), gün başına eşikler ve B/C eşik üstü
sayıları (18. dal; S5 kapısı p = 0.27), ileri verinin yan bant sayımı (19. dal: Y'de 9 aday, 1'i katalogda). Yeni olan,
41. dalın sertifika ve cetvel hesabının (`cekirdek.kalibrasyon_denetci.denetle`, `cetvel`) bu dedektöre uygulanması ve
**sonucun makaleye nasıl yazılacağının sonuç görülmeden sabitlenmesidir.** Kapı bu yüzden bir keşif değil, motorun kendi
denetiminin CNN'de ne söylediğinin kaydıdır.

## Yöntem (`gercek/oz_kalibrasyon_cnn.py`)

1. **Dedektör:** 18. dalın CNN'i, gün bazında çapraz doğrulanmış "tam" puanlar (iki gün iki ayrı model; puan ölçekleri
   farklı olduğu için sertifika **her gün ayrı** kurulur).
2. **Aile:** yalnız C (kanal blok permütasyonu). Eşik kümesi d9–d20, denetim kümesi d21–d24 (18. daldaki bölme). R ailesi
   (zaman tersi) CNN ile puanlanmadı; aileye girmez. Parlak ileri maskesi (S/N ≥ 15, ±2 s; `meta.npz`) uygulanır. Saat:
   maskeli süre × dünya sayısı (`oz_kalibrasyon._arecibo_temel`).
3. **(a) sızıntı:** CNN ile ölçülmedi → "yok"; sertifika bunu uyarı olarak yazar. **(b) alet korunumu:** S1 ile aynı
   (alet bölgesindeki adayların S/N'si, ileri katalog dışı ve B dünyaları); dedektörden bağımsızdır. **(c)** B/C hız uyumu.
4. **Eşik:** `esik_kur` (saatte 1), birincil aile C. 18. daldaki gün eşikleriyle birebir aynı çıkmalıdır (G0).
5. **Cetvel (fiziksel boş):** gün başına ileri verinin yan bantlarında (Y: DM 455–530 ve 610–645), katalog dışı, maske
   dışı ve CNN puanı ≥ gün eşiği olan aday sayısı k_g. Yan bantların payı f_g = (B dünyalarının eşik üstü adaylarından
   Y'dekilerin oranı). İki gün toplanır: k = Σ k_g, etkin saat = Σ saat_g · f_g. `cetvel(sertifika, k, saat)` 95% Garwood
   aralığını verir ve sertifika aralığıyla örtüşüp örtüşmediğini ("uyumlu") söyler. Birleşik sertifika aralığı: iki günün
   C sayımları toplanır (Σ k_C / Σ saat_C) ve Garwood aralığı alınır; gün sertifikalarından biri "aralikli" ise birleşik
   aralık gün aralıklarının birleşimidir.
6. **Duyarlılık (önceden belirlenmiş üç değişke, aynı kod):** (i) tümü; (ii) DM 612–620'deki adaylar hariç (yan bant
   kümelenmesi; 19. dal eki); (iii) ayrıca 57644 günü, t > 5960 s adaylar hariç (bilinen dosya sonu kalıntısı).
   Değişkeler yalnız cetvelin k sayısını ve f payını etkiler; sertifika değişmez.

## Kapılar

- **G0 (yeniden üretim, ön koşul):** gün eşikleri 18. dalın `sonuc.json` eşikleriyle 1e-12 içinde aynı; B ve C eşik üstü
  sayıları (19/8, 18/9) aynı. Tutmazsa analiz durur, hata aranır.
- **G1 (asıl):** tüm adaylarla (değişke i) cetvel sertifikayla **uyumsuz** çıkar; yani motor, CNN için sıfır dünya
  hızının ileri veride tutmadığını kendisi işaretler. Öngörü: uyumsuz (19. daldaki 9 / 1.57 fazlası).
- **G2 (betimleyici, kapı değil):** değişke ii ve iii için uyum durumu ve cetvel hızı.

## Makaleye yazma kuralı (sonuç görülmeden sabit)

Cetvel hızının 95% aralığı [c_alt, c_ust] /sa olsun.
- **i, ii ve iii'nin üçünde de uyumsuz:** özet ve Results: "at one false alarm per hour of null worlds; the dispersion
  sideband check gives a real-data rate of c (c_alt–c_ust) per hour". Sıfır dünya hızı manşette tek başına kalmaz.
- **Yalnız i'de (ya da i ve ii'de) uyumsuz:** v5'teki ifade korunur ("probably optimistic; the size depends on the sideband
  limits and candidate rules") ve cetvel aralığı Results'a eklenir.
- **i'de uyumlu (G1 tutmaz):** "the sideband check is consistent with the null-world rate for this detector" yazılır ve
  19. daldaki fazlanın neden görünmediği (katalog dışı sayım, pay) Results'ta açıklanır.

Her durumda: (a) sızıntının CNN için ölçülmediği yazılır.

## Çapraz doğrulama

Sertifika algoritması 41. dalda MATLAB'la doğrulandı. Bu dalda gün başına aile girdileri aynı biçimde dışa aktarılır ve
`matlab/oz_kalibrasyon_dogrulama.m` klasör argümanıyla her gün için koşulur; cetvel (Garwood aralığı ve örtüşme) için
`matlab/cetvel_capraz.m` yazılır. Kullanıcı çalıştırır.

## Sınırlar

- Kör değil (yukarıda). Değişke ii ve iii'nin dışlama kuralları 19. dalda veri görüldükten sonra konmuştur.
- Yan bant sayısı küçük (≈ 10); aralık geniş olacaktır.
- f payı sıfır dünyalardaki yanlışların DM dağılımına dayanır; frekansla kayan parazit bu varsayımı bozabilir.
- Sızıntı (a) ölçülmeden aile kullanılır.
