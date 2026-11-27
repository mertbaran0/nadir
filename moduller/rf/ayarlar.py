"""RF modülünün eşikleri ve ızgaraları — tek yerde.
"KALİBRE" notlu olanlar 6. dalda ölçülerek seçildi (docs/sonuclar/kalibrasyon.md); geri kalanlar KEYFİDİR ve kalibre edilmedi.
Bağlı: hiçbir şey.
"""

IQR_K = 3.0                     # dar parazit: kanal istatistiği > Q3 + IQR_K·IQR ise aykırı
SIFIR_DM_SIGMA = 5.0            # geniş parazit: sıfır-DM serisinde aykırı örnek eşiği (σ_MAD)
DISPERSIYON_USTUNLUK = 0.15     # KALİBRE (9 Kasım, uçtan uca, bağımsız tohum 7777; docs/sonuclar/kalibrasyon.md §4). Önceki: keyfi 0.10, hatalı ilk kalibrasyon 0.30
PERIYODIK_DM_USTUNLUK = 0.10    # periyodik parazit/pulsar ayrımı (keyfi, kalibre edilmedi)
TEK_DARBE_SNR = 7.2             # KALİBRE (9 Kasım): 60 s 'kucuk' dosyada saf gürültüde %0.1 yanlış alarm (Gumbel; önceki keyfi 7.0)
TAYF_KAT = 25.0                 # periyot: tepe gücü medyan gücün bu katından büyük olmalı
ARKA_PLAN_PENCERE_S = 2.0       # arka plan kayan medyan penceresi (en geniş darbe 0.8 s'nin ≥ 2.5 katı)
DAR_PARAZIT_PENCERE_S = 0.2     # dar parazit seviyesi kayan medyan penceresi
DM_MAX = 3100.0                 # DM araması üst sınırı (pc/cm³)
KABA_KAT = 8                    # kaba DM ızgarası = ince ızgaranın her 8. elemanı
KUTU_IZGARASI = (1, 2, 3, 4, 6, 9, 14, 20, 30, 45, 68, 100, 150, 225, 340, 510, 770, 1150)  # 2^n'den sık
ARKA_PLAN_ESIK = 5.0            # arka plan: taban, kayan medyanın kendi gürültüsünün (1.2533σ/√pencere) bu katını aşmalı
ALT_BANT_GECIKME_ORNEK = 1.25    # KALİBRE (9 Kasım, uçtan uca; darbe başına ROC da aynı noktayı verdi). Önceki: keyfi 2.0, hatalı 0.75
ALT_BANT_PENCERE_S = 0.05        # alt bant gecikme testinin en küçük penceresi (bir darbe parçası tüm darbeyi görsün)
