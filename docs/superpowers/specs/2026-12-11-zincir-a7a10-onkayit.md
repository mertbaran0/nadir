# Ön kayıt — Zincir adım 4: A7 örüntü + A10 terfi, açıklanamayanlar (K4) motor yolunda (79. dal)

Tarih: 11 Aralık 2026 (gece). Sonuçlardan önce yazıldı ve commit edildi; sonradan değiştirilmez (yalnız tarihli düzeltme).

## Amaç

46b. dalın terfi kuralı (`cekirdek/terfi.py`, değiştirilmeden) zincirin K4 çıktısına bağlanır. Kural şöyle işler:

- açıklanamayan adayların biçimleri bağımsız gözlemler arasında kümelenir;
- ≥ 5 gözlemde tekrar eden bir biçim "yeni şablon önerisi" olur;
- öneri insan onayı gerektirir ve bulgu değildir.

Bilinen sayılar: Lovell'de K4 üye sayısı ileri veride 1, eşik dünyalarında (T) 28, denetim dünyalarında (C) 20, eğitim
dünyalarında (d25–d32) 34.

## Yöntem

**Tanımlayıcı.** 46b'deki serbest iz (`moduller/rf/iz.py`) bu dalda ham parça yerine adayın zaten üretilmiş frekans–zaman
resmine uygulanır. Bu resim, adayın DM'inde hizalanmış 64 kanal grubu × 64 kutudan oluşur ve 75a/75b'de diske yazılmıştı.
Parametreler: tüm kanallar etkin, `adim = 4`, `gen = 2`. Tanımlayıcı `tanimlayici(d, tsamp=1, n_bant=8)` olur; birimi resim
kutusudur. Böylece veri yeniden okunmaz. Bu, 46b'den bir farktır ve raporda yazılır.

**Gözlem kimliği.** (dosya, dünya). Aynı gözlemdeki birden çok üye bir sayılır.

**Kalibrasyon.** Yalnız d25–d32 K4 üyeleri kullanılır. `d0_kalibre` ayarları:

- s0 = puanların 95. yüzdeliği;
- ızgara: 0.1–3.0 kutu, 30 değer;
- kampanya boyu 10, 200 kampanya, hedef öneri olasılığı ≤ 0.10, k = 5, tohum 79.

## Kapılar

| Kapı | Ölçüt |
|---|---|
| A1 sıfır kampanyaları | T + C K4 havuzundan (48 üye), boyu 10 olan 200 önyükleme kampanyasında (tohum 790) öneri oranı ≤ 0.10 |
| A2 havuzun tamamı | T + C havuzunun tamamında öneri sayısı 0 |
| A3 ileri veri | İleri verideki K4 sayısı, T dünyalarının dünya başına K4 hızından beklenenden anlamlı olarak çok değil. Tek yönlü Poisson, P ≥ 0.01. Yani "açıklanamayan fazlası yok". |

Betimleyici olarak raporlanır:

- ileri verideki öneriler (k = 5 gerektiği ve 1 üye olduğu için beklenen 0);
- s0, d0;
- K4 üyelerinin S/N ve DM dağılımı.

## Önceden yazılmış beklenti (kanıt değil)

Bu dalda pozitif denetim yoktur. 46b'nin pozitif denetimi sentetik veride yapılmıştı: gülümseme türü 26/26 saf öneri verdi.
Lovell'de böyle bir eklemenin boyu (0.5 s'lik parabolik gecikme) aday resmine sığmaz. Bu dalın sorusu, bağlantının sıfır
veride yanlış öneri üretip üretmediğidir. Lovell'in ileri verisinde terfi edilecek bir şey beklenmez.

## Çapraz doğrulama

MATLAB, Python'un tanımlayıcıları ve puanları üzerinde şunları bağımsız olarak yeniden hesaplar:

- s0 (95. yüzdelik);
- A2 havuzunda RMS uzaklıklar, bileşenler ve ≥ 5 bağımsız gözlemli küme sayısı (d0 Python'dan);
- A3 Poisson P.
