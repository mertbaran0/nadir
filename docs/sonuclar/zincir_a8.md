# 77 — Zincir adım 2: A8 kaynak bağlama, DM önbilgisi zincirden

Tarih: 10–11 Aralık 2026 (gece). Ön kayıt (sonuçtan önce, commit 212b765): `docs/superpowers/specs/2026-12-10-zincir-a8-onkayit.md`.
Kod: `moduller/rf/kaynaklar.py`, `gercek/zincir_a8.py`. Testler: `testler/test_zincir_a8.py` (7/7).
Koşu: `py -I -X utf8 gercek/zincir_a8.py degerlendir` → `data/zincir77/sonuc.json`.

## Kapılar

| Kapı | Ölçüt | Sonuç | Karar |
|---|---|---|---|
| B1 bağlama | 31 dosyanın 31'i FRB 121102'ye (≤ 6′) | 31/31, ayrım 0.82′ | TUTTU |
| B2 tuzak | src_dej +1° kaydırılmış kopya bağlanmaz, DM önbilgisi almaz | "yeni" (en yakın kaynak 59.2′), pencere yok | TUTTU |
| B3 kalibrasyon | E_oto denetim dünyalarında P ≥ 0.01 | T 3 / C 2, P = 1.0 | TUTTU |
| B4 bulma | E_oto ≥ 23/24 | **24/24**, eşik 6.417 | TUTTU |

## Betimleyici

- **DM penceresi:** zincirin kendi hesabı **550.1–582.1**; 75a'da elle verilen 540–600 idi.
  - Katalog: Aggarwal 2021, 133 Arecibo darbesi.
  - δ = 2.29: motorun 1413 bulunan eklemedeki DM hatasının 97.5. yüzdeliği.
- **Kimlik testi:** 321 adayın 26'sında değişti (yeni pencere daha dar).
- **Uygun adaylar:** H1'den geçen 58 aday; 75a'da 84 idi. Dünya adayları azaldığı için eşik 6.911'den 6.417'ye indi. Darbeler
  yine 24/24 bulundu.
- **Başlık:** kaynak adı J0532+3305. Bağlama adla değil konumla yapıldı. Başlık konumu ile VLA konumu arasındaki fark 0.82′.

## Yorum ve sınırlar

- Bilinen kaynak izleme modu artık insansız kurulabiliyor:
  1. A0 başlıktaki konumu okuyor;
  2. A8 onu kaynağa bağlıyor;
  3. DM penceresi başka teleskobun kataloğundan ve motorun ölçülmüş hatasından geliyor.

  Sonuç, elle verilen pencereyle aynı düzeyde (24/24) ve daha dar bir pencereyle.
- **Sınırlar:**
  - Kaynak tablosunda yalnız FRB 121102 var. Başka bir kaynağın konumu tabloya, DM'i bir kataloğa ihtiyaç duyar.
  - Konum ve atıf (Chatterjee ve ark. 2017) kodda sabit, "belgelenmiş" düzeyinde. İnsan gözüyle doğrulanmalı.
  - Kör aramaya (75b) bir katkısı yok. Kaynak bağlanmazsa motor kimliksiz çalışır.

## MATLAB

`py -I -X utf8 gercek/zincir_a8.py matlab` → `matlab/zincir77_capraz.m`. Sonuç (11 Aralık): **GEÇTİ** — pencere, ayrımlar ve E_oto aynı; en büyük fark 4.6e-13 (bağıl).
