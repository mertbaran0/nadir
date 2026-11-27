# 56 — Yönetici (6b): risk sınıfına göre yanlış alarm bütçesi

Tarih: 25 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-25-yonetici-56-onkayit.md` (0a934c5; kapı kipi ayrı
commit'te, sonuç görülmeden). Koşu: `py -I gercek/yonetici_frb.py kapi` → `data/yonetici/ozet_56.json`.
Kod: `cekirdek/yonetici.py`, `gercek/yonetici_frb.py`.

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| Y1 C dünyalarında kalibrasyon | 15 aşım; beklenen 12.7; Poisson p = 0.30 | p ≥ 0.01 | **TUTTU** |
| Y2 katalog kazancı | 110 (yönetici) − 105 (küresel) = **+5** | ≥ +3 | **TUTTU** |
| Y3 zarar | küresel eşiğin bulup yöneticinin kaçırdığı 0 | ≤ 1 | **TUTTU** |

**Gün başına:**

| Gün | Parça (yeşil/sarı/kırmızı) | İzin (yeşil/sarı/kırmızı) | C aşımı (yön./kür.) | Katalog (yön./kür.) | Eklemeler (yön./kür.) |
|---|---|---|---|---|---|
| 57644 | 596 / 112 / 38 | 16 / 0 / 3 | 9 / 7 | 46 / 42 | 1 872 / 1 827 |
| 57645 | 555 / 104 / 35 | 16 / 1 / 1 | 6 / 5 | 64 / 63 | 1 886 / 1 884 |

**Yorum.**
- Gerçek yönetici risk sınıflarını yalnız A dünyalarından, bütçeyi yalnız eklenen darbelerden seçti. Katalogla seçilen
  kâhinin 10 Kasım'daki üst sınırına (+5) tam olarak ulaştı.
- Kazancın çoğu, yanlış alarmların zamanda yığıldığı 57644'te (+4). 57645'te +1. Geliştirme ölçümüyle (eklemelerde
  57644 +2.2%, 57645 0) tutarlı.
- Bütçe bekleneni yaptı: sarı sınıftan izin çekip sakin yeşil parçalara verdi. Böylece sakin dakikalarda daha zayıf darbeler
  bulundu, toplam yanlış alarm oranı bozulmadı (C'de 15'e karşı 12.7 beklenen).
- Karar kuralı gereği yönetici varsayılan olarak **açılır**.

**Sınırlar.**
- Puan özellik sınıflandırıcısından geliyor (bu ayarda küresel eşikte 105 darbe). CNN (119) ile yönetici, eklemelerin
  Colab'da puanlanmasını gerektirir; sınanmadı.
- Risk aynı günün A dünyalarından kestirildi. Canlı kullanımda risk yalnız geçmiş dakikalardan kestirilebilir; bu ayrı bir
  sınamadır.
- Tek kaynak ve iki gün. Kazanç küçük (%5) ama yanlış alarm pahasına değil.
