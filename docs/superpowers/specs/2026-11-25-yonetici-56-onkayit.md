# 56. Dal — Yönetici (6b): risk sınıfına göre yanlış alarm bütçesi (ön kayıt)

Tarih: 25 Kasım 2026. **Katalog eşleşmesi ve C dünyası sonuçları görülmeden yazıldı.** Yalnız eklenen darbelerle bir geliştirme
ölçümü yapıldı (aşağıda). 10 Kasım tavan ölçümü (`docs/sonuclar/triyaj_tavan.md`) katalogla seçilen bir kâhinin üst
sınırını vermişti (+5); bu dal o kâhinin yerine gerçek bir yöneticiyi koyar.

## Fikir (beyin fırtınası 4, kullanıcının triyaj benzetmesi)

Her 8 s'lik parça ucuz bir ölçüyle yeşil, sarı ya da kırmızı sınıfa ayrılır. Toplam yanlış alarm izni (saatte 1) sınıflara
eşit değil, hedef sinyallerin en çok yakalandığı biçimde dağıtılır. Kazanç küresel eşiği geçmiyorsa küresel eşik kalır.

## Yöntem (`cekirdek/yonetici.py`, `gercek/yonetici_frb.py`; kod bu ön kayıtla birlikte commit edildi)

- **Puan.** Özellik sınıflandırıcısı (`gercek/siniflandirici.py`), günler arası çapraz: gün g'nin satırları, öbür günün
  eklemeleri ve temiz A dünyası adaylarıyla eğitilen modelle puanlanır (10 Kasım tavanıyla aynı). CNN'in eklenen
  darbeleri puanlanmadığı için o kullanılmaz; bu bir sınır olarak yazılır.
- **Risk.** Parça başına, gün g'nin A dünyalarındaki (d1–d8) temiz (parlak darbe maskesi dışı) aday sayısı. Sınıflar: en
  riskli %5 kırmızı, sonraki %15 sarı, kalan yeşil.
- **Bütçe.**
  - İzin: ⌊12 · saat_g⌋. B dünyaları (d9–d20) kullanılır; saatte 1 yanlış alarm.
  - Dağıtım: sınıf başına izinler, gün g'nin A dünyalarına eklenmiş darbelerin (hedef) yakalanmasını en büyütür
    (dinamik programlama).
  - Küresel eşik: aynı B havuzunda tek eşik.
  - Yönetici küresel eşikten fazla hedef bulmuyorsa küresel eşik kullanılır.
- **Kullanılmayanlar.** Katalog ve C dünyaları (d21–d24) yalnız değerlendirmede kullanılır.

## Geliştirme (yalnız eklemeler; katalog yok)

Eklemeler iki yarıya bölündü. Bir yarıyla dağıtım yapıldı, öbür yarıda yakalama sayıldı; her iki yön hesaplandı.

| Gün | Yönetici | Küresel | n | Kullanılan |
|---|---|---|---|---|
| 57644 | 1 870 | 1 827 | 1 934 | yönetici, yönetici |
| 57645 | 1 884 | 1 884 | 1 940 | yönetici, küresel |

Bu, 57644'te yanlış alarmların yığılmasıyla (Fano 2.34) tutarlıdır. 57645'te kazanç yok. Katalogda beklenen kazanç küçüktür
(57644'te yaklaşık 1–2 darbe).

## Kapılar (iki gün birlikte)

- **Y1 (kalibrasyon).** Yöneticinin eşikleriyle C dünyalarındaki toplam aşım sayısı X, beklenen λ = 4 · (saat_57644 +
  saat_57645) ile tutarlı olmalı: Poisson P(X' ≥ X | λ) ≥ 0.01.
- **Y2 (kazanç).** Yöneticinin bulduğu katalog darbesi − küresel eşiğin bulduğu ≥ **+3**.
- **Y3 (zarar yok).** Küresel eşiğin bulup yöneticinin kaçırdığı katalog darbesi ≤ 1.

**Karar kuralı.** Y1 ve Y2 tutarsa yönetici varsayılan olarak açılır. Y2 tutmazsa yönetici motorda kalır ama varsayılan
kapalıdır; sonuç "bu veride kazanç yok" diye raporlanır.

## Sınırlar

- Puan, CNN değil özellik sınıflandırıcısıdır. CNN sürümü eklemelerin Colab'da puanlanmasını gerektirir.
- Risk ölçüsü aynı günün A dünyalarından gelir. Gerçek zamanlı kullanımda yalnız ilk dakikalardan kestirilebilir; bu
  sınanmadı.
- Geliştirme beklentisine göre Y2'nin tutmama olasılığı yüksektir. Bu bilerek yazılır.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır.
