# Ön kayıt — Zincir adım 5: A5 fikir motoru, açıklanamayan bölgelerde (80. dal)

Tarih: 11 Aralık 2026. Sonuçlardan önce yazıldı ve commit edildi; sonradan değiştirilmez (yalnız tarihli düzeltme).

## Amaç

44c'nin bütçesiz fikir motoru kapısı Lovell zincirine bağlanır. Kapı `gercek/fikir_motoru.kapi` ile, değiştirilmeden kullanılır:

- dört sınanabilir şablon (T1+, T1−, T2, T3) her bölgeye uydurulur;
- her şablon, bölgenin kendi 80 sıfır dünyasında (C ailesi) aynı aramayla sınanır;
- deneysel p ≤ α/4 = 0.0125 ise kabul edilir;
- karar şablonu, kabul edilenler içinde kazancı en büyük olandır.

Kabul edilen bir şablon **hipotezdir, bulgu değildir**.

## Bölge

Merkez, adayın zamanıdır. Sekiz saniyelik pencere okunur (`pencere_lovell._oku`); dünyası varsa motorun permütasyonu
uygulanır. Pencere çekirdek döngüsüyle temizlenir (`parca_cekirdek`, eşik 6). Bölge, merkezin ±2.25 s'idir (4.5 s, 44c ile
aynı boy).

## Çözünürlük (birleşik plan)

**Ana analiz.** Bölge 64 kanal grubuna indirilir. Etkin kanallar bitişik 64 gruba ortalanır; grubun frekansı ortalama
frekanstır; hiç etkin kanalı olmayan grup pasif sayılır. Zaman çözünürlüğüne dokunulmaz (Lovell'de 0.768 ms). Gerekçe:
A5, 44c'de 64 kanallı sentetik veride (0.655 ms) doğrulandı; ana analiz doğrulama ayarında yapılır. Ölçülen süre: bölge
başına yaklaşık 3 dakika, dört şablon paralel. Tam çözünürlükte tek şablon 7.9 saat sürmüştü.

**Sağlamlık denetimi.** Tam çözünürlükte (kanal indirmesiz) dört bölge × dört şablon çalışır:

- ileri verideki tek K4 bölgesi;
- T havuzundan sabit sırayla ilk 3 K4 bölgesi (dosya adı, dünya, zaman sırası).

## Bölge kümeleri

- **İleri:** zincirin ileri verideki K4 adayı (1 bölge). Kararı betimleyici olarak raporlanır.
- **Sıfır:** T + C dünyalarındaki K4 adayları (48 bölge). Bunlar açıklanamayan ama gökyüzü sinyali içermeyen bölgelerdir.
- **Pozitif denetim:** d29–d32 dünyalarında, ham pencereye eklenmiş iki yeni tür, her biri 10 bölge:
  - `ters`: negatif DM; doğru şablon T1−.
  - `dizi`: beş darbelik dizi; doğru şablon T3.

  Ekleme kuralları:
  - Temizlemeden önce eklenir.
  - S/N 30.
  - Desen 44c'deki `bilinmeyen_tur.desen`; DM 565.
  - Dosyalar sabit sırayla seçilir; her bölge farklı bir dosyadan.
  - Dünya (29 + i mod 4), zaman pencerenin ortası.
  - Tohum 80 000 + i.

## Kapılar

| Kapı | Ölçüt |
|---|---|
| F1 sıfırda yanlış kabul | 48 sıfır bölgede en az bir şablonun kabul edildiği bölge sayısı, p = 0.05'e göre tek yönlü iki terimli fazlalık sınamasında P ≥ 0.01 |
| F2 pozitif denetim | 20 eklemede karar şablonunun doğru olduğu bölge oranı ≥ 0.8 |
| F3 korunum | Bütün uydurmalarda en büyük korunum hatası < 1e-9 |
| F4 sağlamlık | Tam çözünürlükle seyreltilmiş arasında 16 (bölge, şablon) kabul kararından en az 15'i aynı |

## Önceden yazılmış beklenti (kanıt değil)

- 44c'de sıfır bölgelerde kabul oranı 0.04 ve yeni türlerde doğru şablon oranı 0.95 idi. Lovell'in gerçek alet arka planı
  sentetikten zor olabilir; F2'nin düşmesi mümkündür.
- Ölçüm denemesinde ileri bölgede hiçbir şablon kabul edilmedi (T3 p = 0.037 > 0.0125). Bu, ön kayıttan önce yapılmış bir
  süre ölçümüdür ve sonuç sayılmaz; ana koşu bölgeyi yeniden hesaplar.
- Dar bantlı yapılar (birkaç kanallık ton) 64 grupta silikleşebilir. Seyreltmenin kaybettirebileceği tek sınıf budur. F4 bu
  yüzden vardır.

## Çapraz doğrulama

MATLAB, Python'un kazançları ve sıfır dünya kazançları üzerinde şunları bağımsız olarak yeniden hesaplar: deneysel p (44c
tanımıyla), kabul kararları, karar şablonu, F1 iki terimli P, F2 oranı ve F4 uyuşması.
