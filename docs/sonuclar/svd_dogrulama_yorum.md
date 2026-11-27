# SVD + sınıflandırıcının katalog dışı adayları — doğrulama yorumu (10 Kasım 2026)

Tablo: `svd_dogrulama.md`. Ön kayıt: `docs/superpowers/specs/2026-11-10-svd-aday-dogrulama-design.md`. Bu yorum sonuçlar görüldükten sonra yazıldı.

## 1. Ön kayıtlı ana ölçüm (D1): KABUL

Katalog dışı 29 adayın 20'si DM penceresinde (560–575). Ampirik boş dağılım, tutulan günün en yüksek puanlı %10 ters adayından (33 aday, %9.1'i pencerede) alındı. Buna göre yanlış olsalardı pencerede 2.6 aday beklenirdi.

- P(≥ 20) ≈ 7e-15, ölçüt P < 1e-3 → **D1 kabul**.
- Boş örnek küçük (33). Sağlamlık için tüm ters adaylarla da hesaplandı (338 aday, %7.7): beklenen 2.2, P ≈ 3e-16. Sonuç değişmiyor.

## 2. Testlerin gücü bu kez yüksek

| Grup | "Tutarlı" oranı |
|---|---|
| katalog (gerçek darbe) | %90 |
| ters (kesin yanlış) | %22 |
| **katalog dışı** | **%66** |

**9. dalla fark.** 9. dalda (ZDMF) aynı testlerde kesin yanlışların %62–68'i "tutarlı" çıkıyordu; testler gerçekle yanlışı ayıramıyordu. SVD prizma ile temizlenmiş kesitte bu oran %22'ye indi. Doğrulama testlerinin kendisi de prizmadan fayda gördü.

**Karışım tahmini (keşif niteliğinde, S/N ≤ 10 alt kümesi).** Gerçek kesri iki ölçüyle hesaplandı:
- "tutarlı" ölçüsüyle f ≈ 0.71, yani ~21 gerçek darbe;
- "≥ 2 alt bant" ölçüsüyle f ≈ 0.65, yani ~19 gerçek darbe.

DM fazlalığıyla (~17) uyumlu. Bu üç kaba tahmine göre 29 adayın **~17–21'i gerçek darbe olabilir**. Tek tek kanıt değil; toplu tahmin.

## 3. Aday bazında gözlemler (hipotez)

**En güçlü adaylar.** "Tutarlı", DM penceresinde ve tam çözünürlükte S/N ≥ 9 olanlar:

| Gün | t (s) | Tam çözünürlük S/N | Not |
|---|---|---|---|
| 57645 | 347.65 | 10.8 | Galeride bandın üst kısmında, bant sınırlı dikey iz; FRB 121102 darbelerinde bilinen bir görünüm |
| 57645 | 1565.99 | 10.4 | DM 583, pencerenin biraz dışında |
| 57645 | 3170.67 | 9.3 | |
| 57645 | 3657.57 | 9.3 | |
| 57645 | 3214.26 | 9.0 | |

**Muhtemel yanlışlar.** "Tutarsız" ve DM penceresi dışında olanlar:

| Gün | t (s) | DM | Not |
|---|---|---|---|
| 57644 | 5964.38 | 472.8 | Galeride dosya sonuna denk geliyor (verinin büyük kısmı boş): dosya sonu kalıntısı |
| 57645 | 3552.41 | 474 | |
| 57645 | 4947.29 | 607 | |
| 57645 | 2486.42 | 537 | |
| 57645 | 2317.41 | 509 | |

## 4. Makale için doğru ifade

> "Yayımlanmış katalogda olmayan 29 aday; 20'si kaynağın DM penceresinde (ampirik P ≈ 1e-14). Bağımsız testlerin gerçek ve kesin yanlış kontrol gruplarındaki oranlarına göre tahminen ~17–21'i gerçek darbe. Tek tek doğrulanmadı."

## 5. Sınırlar

- Testler, sınıflandırıcı ve tarama aynı veriyi kullanıyor. Bağımsızlık kısmi: farklı çözünürlük ve farklı istatistik.
- Tek tek kesinlik için bağımsız bir araçla yeniden arama gerekir (Heimdall/PRESTO). Katalog yazarlarının görüşü de değerli olur.
- Galeri yorumu görseldir, fiziksel kanıt değildir.
