# Ön kayıt kaydı — Extended Data Table 2 taslağı (19 Kasım 2026)

Her satır, sonuç görülmeden commit edilmiş bir ön kayıttaki (`docs/superpowers/specs/`) tek bir sayısal kapıdır. "Commit" ön
kaydın ilk eklendiği commit'tir. Sonuç ve karar ilgili `docs/sonuclar/` belgesinden aynen alınmıştır. Karar sütunu:
**T** = tuttu / kabul, **X** = tutmadı / red, **S** = sınırda tuttu (p 0.01–0.02), **K** = kısmen, **D** = durduruldu
(ön ölçüm tasarımı yetersiz gösterdi; asıl sınama çalıştırılmadı, ayrılmış veri kullanılmadan kaldı).
Betimleyici ve ön kayıt dışı analizler sayılmaz. Sayım satırları en altta (`araclar/on_kayit_say.py` ile yeniden üretilir).

| Dal | Ön kayıt (commit, tarih) | Kapı | Sonuç | Karar | Belge |
|---|---|---|---|---|---|
| 11 | zemin-yarisi (9e8678b, 11-09) | ölçüt 1 ve 2 birlikte (yöntem seçimi) | hiçbir yöntem ikisini birden geçmedi; svd_prizma ölçüt 1 ✓ | X | zemin_yarisi.md |
| 7 | imza-tarayici (5823869, 11-09) | makro-F1 ≥ 0.90 | 0.998 | T | imza_tarayici.md |
| 7 | imza-tarayici | ECE ≤ 0.05 | 0.003 | T | imza_tarayici.md |
| 7 | imza-tarayici | açık küme AUROC ≥ 0.85 | 0.976 | T | imza_tarayici.md |
| 7 | imza-tarayici | boru hattında kural tabanlıya yakın ya da iyi | 119/166 vs 128/166 | K | imza_tarayici.md |
| 12 | svd-prizma (058e70c, 11-10) | H1 svd_prizma > zdmf (p < 0.01) | 296 vs 51 /400; p = 1.8e-74 | T | svd_prizma.md |
| 12 | svd-prizma | H2 svd_zdmf > svd_prizma | p = 1.0 | X | svd_prizma.md |
| 12 | svd-siniflandirici (ea675f9, 11-10) | H3 svd+sınıf. > zdmf+sınıf. (p < 0.05) | p = 0.005 | T | svd_siniflandirici.md |
| 12 | svd-siniflandirici | H4 svd+sınıf. > svd yalnız S/N | p = 2.4e-4 | T | svd_siniflandirici.md |
| 13 | svd-aday-dogrulama (a1542e8, 11-10) | D1 tutarlı aday sayısı, P < 1e-3 | P ≈ 7e-15 | T | svd_dogrulama.md |
| 8 | gercek-veri (1fb80ef, 11-09) | geri kazanım ≥ %80 @ ≤ 1 YA/sa, ham/zdmf'den yüksek | %2–5 | X | frb121102.md |
| 8 | aday-siniflandirici (c6332fc, 11-09) | geri kazanım ≥ %50 ve %5'ten belirgin yüksek | 80/133 = %60 | T | frb121102.md |
| 14 | dava-dosyasi (878e04d, 11-10) | H5 "gerçek" kesinliği ≥ 0.95 | 0.852 | X | dava_dosyasi.md |
| 14 | dava-dosyasi | H5 G'de "gerçek" oranı ≥ 0.30 | 0.78 | T | dava_dosyasi.md |
| 14 | dava-dosyasi-v2 (700f945, 11-10) | H6 dengeli kesinlik ≥ 0.95 | 0.948 | X | dava_dosyasi_v2_yorum.md |
| 14 | dava-dosyasi-v2 | H6 TPR ≥ 0.30 | 0.15 | X | dava_dosyasi_v2_yorum.md |
| 15 | triyaj-tavan (cb9b89b, 11-10) | karar kuralı: kâhin kazancı ≥ 5 darbe → yönetici deneyi tasarla | +5 | T | triyaj_tavan.md |
| 15 | sifir-dunyalar (2ea2fcd, 11-10) | S1 sızıntı ≤ 4/80 | 2 | T | sifir_dunyalar.md |
| 15 | sifir-dunyalar | S2a ters zaman oranı 0.85–1.18 ve p ≥ 0.01 | oran 1.19 | X | sifir_dunyalar.md |
| 15 | sifir-dunyalar Ek 1 | T1 td'de S/N 15 sızıntısı ≥ %50 (öngörü) | 15/40 | X | sifir_dunyalar.md |
| 15 | sifir-dunyalar Ek 1 | S1′ sızıntı ≤ 4/80 | 3 | T | sifir_dunyalar.md |
| 15 | sifir-dunyalar Ek 1 | S2a′ oran 0.85–1.18 ve p ≥ 0.01 | 1.04; p = 1.0 | T | sifir_dunyalar.md |
| 15 | sifir-dunyalar | S3 kalibrasyon B/C (p ≥ 0.01) | 0.97 vs 0.94 /sa; p = 1.0 | T | sifir_dunyalar.md |
| 15 | sifir-dunyalar | S4 C dünyalarında q ≤ 0.05 ≤ 1 | 0 | T | sifir_dunyalar.md |
| 15 | sifir-dunyalar | H7 yeni > önceki (aynı dünya eşiği) | p = 0.0037 (ama Ek 1 kuralı gereği iddia edilmez) | X | sifir_dunyalar.md |
| 15 | sifir-dunyalar | H9 önceki sınıflandırıcının kör noktası var | yok | X | sifir_dunyalar_yorum.md |
| 16 | bagimsiz-liste (f4826e5, 11-11) | zaman hizalaması artık MAD ≤ 10 ms | ~22 ms | X | bagimsiz_liste.md |
| 17 | parcacik (df7b5a4, 11-11) | H10 J/ψ, Υ(1S), Z bulunur ve doğru eşleşir | 5 rezonans, ≤ %0.4 | T | parcacik.md |
| 17 | parcacik | K1 taze karıştırma dünyaları (binom) | 5/40; p = 0.048 | T | parcacik.md |
| 17 | parcacik | K2 aynı-yüklü çiftlerde tümsek ≤ 1 | 0 | T | parcacik.md |
| 18 | derin-ag (718aa5b, 11-11) | H12 CNN > MLP (McNemar) | 119 vs 105; p = 7e-4 | T | derin_ag.md |
| 18 | derin-ag | S5 kalibrasyon B/C | 0.97 vs 1.34 /sa; p = 0.27 | T | derin_ag.md |
| 21 | hipotez-uretec (a0e5dfe, 11-12) | V1 gerçek → H1 ≥ %80 | %93 (111/119) | T | hipotez.md |
| 21 | hipotez-uretec | V2 sıfır dünya → H1 ≤ %20 | %30 | X | hipotez.md |
| 21 | hipotez-uretec | V3 bilinen kalıntı → H3 | H2 | X | hipotez.md |
| 23 | ogrenen-puanlayici (bea3309, 11-12) | K1 öğrenen > kural; oran ≥ R_min | 91 vs 65; p = 2e-5 | T | ogrenen_puanlayici.md |
| 23 | ogrenen-puanlayici | K2 ECE ≤ 0.030 | 0.012 | T | ogrenen_puanlayici.md |
| 23 | ogrenen-puanlayici | K3 C'de BİLİNMİYOR ≤ 0.016 | 0.002 | T | ogrenen_puanlayici.md |
| 23 | ogrenen-puanlayici | K4 YA hızı B/C | p = 0.87 | T | ogrenen_puanlayici.md |
| 23 | ogrenen-puanlayici Ek | E1 güvenlik C'de ≤ 1 | 0/1391 | T | ogrenen_puanlayici.md |
| 23 | ogrenen-puanlayici Ek | E2 kayıp yok (≥ 91) | 91 | T | ogrenen_puanlayici.md |
| 23 | ogrenen-puanlayici Ek | E3 K3 ve K4 korunur | ikisi de | T | ogrenen_puanlayici.md |
| 28 | lovell-dogrulama (d4bd00c, 11-12) | L1 geri bulma ≥ 0.306 | 13/24 | T | lovell.md |
| 28 | lovell-dogrulama | L2 kalibrasyon taşınır (p ≥ 0.01) | p = 0.014 | S | lovell.md |
| 28 | lovell-dogrulama Ek 1 | E1 yeni kural > ilk (McNemar) | 19 vs 13; p = 0.016 | T | lovell.md |
| 28 | lovell-dogrulama Ek 1 | E2 geri bulma ≥ 0.409 | 19/24 | T | lovell.md |
| 28 | lovell-dogrulama Ek 1 | E3 kalibrasyon taşınır | p = 0.36 | T | lovell.md |
| 30 | bilinmeyen-asama1 (c33f357, 11-12) | N1 kalibrasyon | p = 0.82 | T | bilinmeyen_asama1.md |
| 30 | bilinmeyen-asama1 | N2 katalog ≥ 0.020 | 0.027 | T | bilinmeyen_asama1.md |
| 30 | bilinmeyen-asama1 | N3a bilinmeyen türler ≥ 0.212 | 0.269 | T | bilinmeyen_asama1.md |
| 30 | bilinmeyen-asama1 | N3b aramanın kaçırdığını yakalar | 3 vs 17 | X | bilinmeyen_asama1.md |
| 30 | bilinmeyen-asama2 (79272f3, 11-12) | N1 kalibrasyon | asıl sınama çalıştırılmadı (ön ölçümde tasarım yetersiz) | D | bilinmeyen-asama2 ön kaydı |
| 30 | bilinmeyen-asama2 | N2 katalog pencereleri | çalıştırılmadı (ön ölçüm 0/56) | D | bilinmeyen-asama2 ön kaydı |
| 30 | bilinmeyen-asama2 | N3a bilinmeyen türler | çalıştırılmadı (ön ölçüm AE 3/160) | D | bilinmeyen-asama2 ön kaydı |
| 30 | bilinmeyen-asama2 | N3b aramanın kaçırdığı | çalıştırılmadı | D | bilinmeyen-asama2 ön kaydı |
| 30 | bilinmeyen-asama3 (c1ed40b, 11-13) | N1 kalibrasyon | p = 0.016 | S | bilinmeyen_asama3.md |
| 30 | bilinmeyen-asama3 | N3a ≥ 0.523 | 0.34 | X | bilinmeyen_asama3.md |
| 30 | bilinmeyen-asama3 | N3b | 28 vs 78 | X | bilinmeyen_asama3.md |
| 33 | bilinmeyen-lovell (086965e, 11-13) | N1 kalibrasyon | p = 1.0 | T | bilinmeyen_lovell.md |
| 33 | bilinmeyen-lovell | N3a ≥ 0.858 | 0.756 | X | bilinmeyen_lovell.md |
| 33 | bilinmeyen-lovell | N3b | 39 vs 39; p = 0.55 | X | bilinmeyen_lovell.md |
| 33 | bilinmeyen-lovell | N3c ters süpürme | 40 vs 1; p = 1.8e-12 | T | bilinmeyen_lovell.md |
| 34 | ayna-arama (bb16254, 11-18) | A1 ayna arama ≥ 36/40 | 40/40 | T | ayna_arama.md |
| 37 | lovell-tani (b5b6dc9, 11-18) | T1 gerçek → H1 ≥ 0.80 | 25/25 | T | lovell_tani.md |
| 37 | lovell-tani | T2 sıfır dünya → H1 ≤ 0.20 | 0.165 | T | lovell_tani.md |
| 37 | lovell-tani | emniyet supabı: dm0 "evet" payı farkı ≥ 0.10 (yoksa test yeniden tanımlanır) | 0.40 vs 0.91 | T | lovell_tani.md |
| 40 | ag-lovell (6bddde0, 11-19) | K1 (A) ≥ 19/24 | 24/24 | T | lovell_ag.md |
| 40 | ag-lovell | K2 (A) kalibrasyon | p = 0.009 | X | lovell_ag.md |
| 40 | ag-lovell | K3 (B) K1 | 8/24 | X | lovell_ag.md |
| 40 | ag-lovell | K3 (B) K2 | p = 0.23 | T | lovell_ag.md |
| 41 | oz-kalibrasyon (14b0269, 11-19) | S1 Arecibo: sistem sorunu P'siz görür ve cetvel aralıkla kesişir (retrospektif) | durum gecerli; cetvel uyumlu | X | oz_kalibrasyon.md |
| 41 | oz-kalibrasyon | S2 Lovell: aralık, d25–d32 hızını kapsar | aralikli; 0–7.93 ∋ 2.01/sa (düşük güç) | T | oz_kalibrasyon.md |
| 41 | oz-kalibrasyon | S3 sentetik: gecerli, silme yok, aralıklar 1/sa'i kapsar | gecerli; C 0–3.5, R 0.28–62.7 (düşük güç) | T | oz_kalibrasyon.md |
| 41 | oz-kalibrasyon | S4 bozuk aile (td) (a) ile silinir, C ve R kalır | td silindi | T | oz_kalibrasyon.md |
| 42 | kalinti-muayenesi (6047fcb, 11-19) | M1 sıfıra karşı sıfır: KS p ≥ 0.01 ve hasta karo ≤ 3/20 | KS p 0.078; 0/20 | T | kalinti_muayenesi.md |
| 42 | kalinti-muayenesi | M2 güç: gökyüzü havuzu ≥ 0.5 ve parazit bölge bulma ≥ 0.8 (her biri) | 0.72; dar_ton 0.70, anlik_genis 1.00 | X | kalinti_muayenesi.md |
| 42 | kalinti-muayenesi | M3 teşhis doğruluğu ≥ 0.6 | 19/94 = 0.20 | X | kalinti_muayenesi.md |
| 42 | kalinti-muayenesi | M4 "ters": yanlış-emin ≤ 0.2 ve BİLİNMİYOR ters > kitaplık | 0/14; 0.024 > 0.021 (zayıf) | T | kalinti_muayenesi.md |
| 43 | periyodiklik (e0374f1, 11-20) | P1 sıfır seride genel p < 0.05 ≤ 0.08 ve KS p ≥ 0.01 | 0.09; KS 2e-8 | X | periyodiklik.md |
| 43 | periyodiklik | P2 dizi bulma ≥ 0.8 | 0.50 | X | periyodiklik.md |
| 43 | periyodiklik | P3 tek darbede "periyodik" ≤ 0.1 ve dizide "tek darbe" ≤ 0.1 | 0.14; 0.00 | X | periyodiklik.md |
| 43 | periyodiklik | P4 korunum ≤ 1e-9 | 1.8e-15 | T | periyodiklik.md |
| 43 | periyodiklik | P5 Z sızıntısı (≥ 0.9) ve alet korunumu (KS p ≥ 0.01) | 0.18; KS 2e-8 | X | periyodiklik.md |
| 43 | periyodiklik | P6 Lovell: Crab periyodu ≥ 3/4 dosyada | 0/4 (50 Hz şebeke harmonikleri bulundu) | X | periyodiklik.md |
| 43b | periyodiklik-43b (e967523, 11-20) | P1 sıfırda genel p < 0.05 ≤ 0.08 ve KS p ≥ 0.01 | 0.175; KS 4e-6 | X | periyodiklik.md |
| 43b | periyodiklik-43b | P2 dizi bulma ≥ 0.8 | 0.57 | X | periyodiklik.md |
| 43b | periyodiklik-43b | P3 tek darbede "periyodik" ≤ 0.1 ve dizide "tek darbe" ≤ 0.1 | 0.16; 0.00 | X | periyodiklik.md |
| 43b | periyodiklik-43b | P4 korunum ≤ 1e-9 | 1.8e-15 | T | periyodiklik.md |
| 43b | periyodiklik-43b | P5 Z sızıntısı (≥ 0.9) ve alet korunumu (KS p ≥ 0.01) | 0.58; KS 1.00 | X | periyodiklik.md |
| 43b | periyodiklik-43b | P6b Lovell kör 8 dosya: Crab ≥ 6/8 | 0/8 (Crab girdide bilinen P/DM'de de görünmüyor) | X | periyodiklik.md |
| 44 | fikir-motoru (da6e094, 11-20) | F1 sıfır bölgede kabul ≤ 0.10 | 0.04 | T | fikir_motoru.md |
| 44 | fikir-motoru | F2 körleştirilmiş yeniden keşif (kural motoru) ≥ 0.6 | 0.50 | X | fikir_motoru.md |
| 44 | fikir-motoru | F3 kural − rastgele ≥ 0.15 | 0.50 − 0.49 | X | fikir_motoru.md |
| 44 | fikir-motoru | F4 parazitte gökyüzü şablonu kabulü ≤ 0.10 | 0.20 | X | fikir_motoru.md |
| 44 | fikir-motoru | F5 korunum ≤ 1e-9 | 8.9e-16 | T | fikir_motoru.md |
| 44c | fikir-motoru-44c (ec389e1, 11-21) | G1 sıfır bölgede herhangi bir kabul ≤ 0.10 | 0.04 | T | fikir_motoru.md |
| 44c | fikir-motoru-44c | G2 tam sınamada karar şablonu doğru ≥ 0.8 | 0.95 | T | fikir_motoru.md |
| 44c | fikir-motoru-44c | G3 parazitte kabul ≤ 0.10 | 0.025 | T | fikir_motoru.md |
| 44c | fikir-motoru-44c | G4 korunum ≤ 1e-9 | 8.9e-16 | T | fikir_motoru.md |
| 44b | fikir-motoru-44b (b5d9879, 11-23) | B1 K2 havuz ≥ 0.8 ve K2 − K0 ≥ 0.15 | 0.9875 − 0.498 | T | fikir_motoru.md |
| 44b | fikir-motoru-44b | B2 sıfırda kabul ≤ 0.10 | 0.06 | T | fikir_motoru.md |
| 44b | fikir-motoru-44b | B3 parazitte kabul ≤ 0.10 | 0.05 | T | fikir_motoru.md |
| 44b | fikir-motoru-44b | B4 dil modeli K3 − K0 ≥ 0.15 | 0.9625 − 0.498 | T | fikir_motoru.md |
| 44b | fikir-motoru-44b | B5 geçerli cevap ≥ 0.9 | 1.00 | T | fikir_motoru.md |
| 44b | fikir-motoru-44b | B6 korunum ≤ 1e-9 | 8.9e-16 | T | fikir_motoru.md |
| 45 | katalog-profil (e7aa5c0, 11-23) | K1 RF bağlama = kiyas.eslestir | 20/20 | T | katalog_profil.md |
| 45 | katalog-profil | K2 parçacık bağlama = tumsek.eslestir | 4/4 | T | katalog_profil.md |
| 45 | katalog-profil | K3 rastlantı E0 / eşleşme ≤ 0.05 | 0.051 | X | katalog_profil.md |
| 45 | katalog-profil | K4 köken özetleri ve dosya değişmezliği | %100 | T | katalog_profil.md |
| 45 | katalog-profil | T1 gerçek veride çelişki yok, CMS M doğrulanmış | 4/4 | T | katalog_profil.md |
| 45 | katalog-profil | T2 çelişki yakalama ≥ 0.95, yanlış ≤ 0.05 | 1.00 / 0.00 | T | katalog_profil.md |
| 45 | katalog-profil | T3 tanınmayan girdi bilinmiyor | 50/50 | T | katalog_profil.md |
| 46a | kova-fdr (0bb1fa7, 11-23) | Q1 genel sıfırda K1/K2 ≤ 0.10 | 0.00 | T | kovalar_terfi.md |
| 46a | kova-fdr | Q2 FDR ≤ 0.10 | 0.00 | T | kovalar_terfi.md |
| 46a | kova-fdr | Q3 güç ≥ 0.80 | 0.873 | T | kovalar_terfi.md |
| 46a | kova-fdr | Q4 doğru şablon ≥ 0.80 | 0.989 | T | kovalar_terfi.md |
| 46b | terfi (ddcca47, 11-23) | P1 sıfır kampanyalarında öneri ≤ 0.10 | 0.00 | T | kovalar_terfi.md |
| 46b | terfi | P2 öneri saflığı ≥ 0.8, K4 gülümsemelerin ≥ 0.5'i | 1.00, 26/27 | T | kovalar_terfi.md |
| 46b | terfi | P3 B gülümsemede T5 ≥ 0.8, sıfırda ≤ 0.10 | 0.75, 0.05 | X | kovalar_terfi.md |
| 46b | terfi | P4 eski kararlar korunur ≥ 0.9 | 1.00 | T | kovalar_terfi.md |
| 46b | terfi | P5 korunum ≤ 1e-9 | 8.9e-16 | T | kovalar_terfi.md |
| 47a | zaman-degisim (84c2b84, 11-24) | Z1 genel sıfırda red ≤ 0.13 | 0.100 | T | zaman_degisim.md |
| 47a | zaman-degisim | Z2 FDR ≤ 0.12 | 0.076 | T | zaman_degisim.md |
| 47a | zaman-degisim | Z3 basamak gücü ≥ 0.8, dönem ≥ 0.8 | 0.888, 0.956 | T | zaman_degisim.md |
| 47a | zaman-degisim | Z4 doğru biçim ≥ 0.80 | 0.554 | X | zaman_degisim.md |
| 47a | zaman-degisim | Z5 gerçek veride enjeksiyon ≥ 0.8 | 0.76/0.74, 0.53/0.57 | X | zaman_degisim.md |
| 47a | zaman-degisim | Z6 korunum ≤ 1e-9 | 5.6e-17 | T | zaman_degisim.md |
| 47c | isik-egrisi-47c (9b18138, 11-24) | C1 en yüksek iki çeyrek ⊂ {Q8, Q16, Q17} | Q17, Q1 | X | zaman_degisim.md |
| 47c | isik-egrisi-47c | C2 sönüm doluluğunda p ≤ 0.05 | 0.387 | X | zaman_degisim.md |
| 47c | isik-egrisi-47c | C3 merkez kontrolü p > 0.05, tepe farklı | 1.0 (bilgisiz) | T | zaman_degisim.md |
| 47c | isik-egrisi-47c | C4 korunum ≤ 1e-9 | 5.8e-11 | T | zaman_degisim.md |
| 47b | bl-47b (73a5e00, 11-24) | V1 Voyager taşıyıcısı reddedilir ve hedefe bağlı | bant 1288–1289, z ≈ 26 | T | zaman_degisim.md |
| 47b | bl-47b | V2 pencere/DC dışında red ≤ 2 | 0 | T | zaman_degisim.md |
| 47b | bl-47b | V3 ON enjeksiyonu saptama ≥ 0.80 | 0.00 | X | zaman_degisim.md |
| 47b | bl-47b | V4 her taramada enjeksiyon hedefe bağlı ≤ 0.10, DC değil | 0.00 (bilgisiz) | T | zaman_degisim.md |
| 47b | bl-47b | V5 korunum ≤ 1e-9 | 0 | T | zaman_degisim.md |
| 57 | periyodiklik-kepler-57 (7606339, 11-25) | K1 12 Kepler gezegeninde doğru periyot ≥ 10 | 12/12 | T | periyodiklik.md |
| 57 | periyodiklik-kepler-57 | K2 korunum ≤ 1e-9 | 3.5e-18 | T | periyodiklik.md |
| 56 | yonetici-56 (0a934c5, 11-25) | Y1 C dünyalarında kalibrasyon, Poisson p ≥ 0.01 | 15 / 12.7; p = 0.30 | T | yonetici.md |
| 56 | yonetici-56 | Y2 katalog kazancı ≥ +3 | +5 (110 / 105) | T | yonetici.md |
| 56 | yonetici-56 | Y3 kaybedilen ≤ 1 | 0 | T | yonetici.md |
| 43c | periyodiklik-43c (a823055, 11-25) | P1 genel p < 0.05 oranı ≤ 0.08 ve KS p ≥ 0.01 | 0.050; 0.24 | T | periyodiklik.md |
| 43c | periyodiklik-43c | P2 periyodik bulundu ≥ 0.8 | 0.50 | X | periyodiklik.md |
| 43c | periyodiklik-43c | P3 tek darbede periyodik ≤ 0.1, dizide tek darbe ≤ 0.1 | 0.06; 0.00 | T | periyodiklik.md |
| 43c | periyodiklik-43c | P4 korunum ≤ 1e-9 | 1.8e-15 | T | periyodiklik.md |
| 48 | tau-ic-48 (6121a95, 11-24) | D1 genel sıfırda red ≤ 0.13 | 0.080 | T | zaman_degisim.md |
| 48 | tau-ic-48 | D2 FDR ≤ 0.12 | 0.085 | T | zaman_degisim.md |
| 48 | tau-ic-48 | D3 basamak gücü ≥ 0.8, dönem ≥ 0.8 | 0.911, 0.956 | T | zaman_degisim.md |
| 48 | tau-ic-48 | D4 gerçek Lovell enjeksiyonu ≥ 0.8 | 0.95/1.00, 0.71/0.79 | X | zaman_degisim.md |
| 48 | tau-ic-48 | D5 BL V1–V4 | T, 0, 1.00, 0.00 | T | zaman_degisim.md |
| 48 | tau-ic-48 | D6 korunum ≤ 1e-9 | 5.6e-17 | T | zaman_degisim.md |
| 48b | seviye-48b (99c9614, 11-25) | H1 seviye saptama ≥ 0.8, sınıf ≥ 0.8 | 0.71, 0.93 | X | zaman_degisim.md |
| 48b | seviye-48b | H2 beliren saptama ≥ 0.8, sınıf ≥ 0.8 | 0.92, 1.00 | T | zaman_degisim.md |
| 48b | seviye-48b | H3 korunum ≤ 1e-9 | 1.7e-18 | T | zaman_degisim.md |
| 48c | yuruyus-48c (e8f031e, 11-25) | Y1 yürüyüşte bilinmiyor artışı ≥ 0.15 | +0.308 | T | zaman_degisim.md |
| 48c | yuruyus-48c | Y2 gerçek biçimlerde doğru sınıf düşüşü ≤ 0.06 | 0.030 | T | zaman_degisim.md |
| 48c | yuruyus-48c | Y3 doğru modelde p_oz < 0.05 oranı ≤ 0.07 | 0.039 | T | zaman_degisim.md |
| 48c | yuruyus-48c | Y4 korunum ≤ 1e-9 | 5.6e-17 | T | zaman_degisim.md |
| 49 | olay-49 (74562f3, 11-24) | E1 sıfırda genel p ≤ 0.05 oranı ≤ 0.07 | 0.097 | X | zaman_degisim.md |
| 49 | olay-49 | E2 tek dönem saptama ≥ 0.8, yer ≥ 0.9 | 0.99, 1.00 | T | zaman_degisim.md |
| 49 | olay-49 | E3 iki dönem saptama ≥ 0.8, yer ≥ 0.8 | 0.992, 1.00 | T | zaman_degisim.md |
| 49 | olay-49 | E4 üç olay saptama ≥ 0.8, işaret ≥ 0.6, yanlış ≤ 0.5 | 0.998, 0.998, 0.466 | T | zaman_degisim.md |
| 49 | olay-49 | E5 korunum ≤ 1e-9 | 0 | T | zaman_degisim.md |
| 49 | olay-49 | R1 kör KIC 3542116 genel p ≤ 0.05 | 0.001 | T | zaman_degisim.md |
| 49 | olay-49 | R2 işaretlilerden ≥ 3'ü bilinen kümede | 5/5 | T | zaman_degisim.md |
| 49 | olay-49 | R3 bilinen küme dışı işaret ≤ 1 | 0 | T | zaman_degisim.md |
| 49b | olay-49b (0cec0ab, 11-25) | F1 sıfırda p ≤ 0.05 oranı ≤ 0.07 ve p ≤ 0.01 oranı ≤ 0.02 | 0.033, 0.009 | T | zaman_degisim.md |
| 49b | olay-49b | F2 tek dönem saptama ≥ 0.8, yer ≥ 0.9 | 0.972, 1.00 | T | zaman_degisim.md |
| 49b | olay-49b | F3 iki dönem saptama ≥ 0.8, yer ≥ 0.8 | 0.974, 1.00 | T | zaman_degisim.md |
| 49b | olay-49b | F4 üç olay saptama ≥ 0.8, işaret ≥ 0.6, yanlış ≤ 0.5 | 0.950, 0.950, 0.434 | T | zaman_degisim.md |
| 49b | olay-49b | F5 korunum ≤ 1e-9 | 0 | T | zaman_degisim.md |
| 62 | cnn-sertifika-f1 (4c46e91, 11-26) | G0 18. dal eşikleri ve B/C sayıları yeniden üretilir | 1e-12; 19/8, 18/9 | T | oz_kalibrasyon.md |
| 62 | cnn-sertifika-f1 | G1 tüm adaylarla yan bant cetveli CNN sertifikasıyla uyumsuz (kör değil) | 4.65 (2.01–9.17) vs 0.80–1.38 /sa | T | oz_kalibrasyon.md |
| 63 | yalniz-dm-f6 (154b3bb, 11-26) | L1 Lovell: tanı sıfır dünyada yalnız-DM'den az "gerçek" der (McNemar P < 0.05) ve G kaybı ≤ 1 | b = c = 0; P = 1.0 | X | lovell_tani.md |
| 64 | lovell-sizinti-f2 (e550a81, 11-26) | K1 Lovell C ailesinde sızıntı (S/N 8+15) ≤ 4/80 | 0/80 | T | oz_kalibrasyon.md |
| 64 | lovell-sizinti-f2 | K2 Lovell R ailesinde sızıntı (S/N 8+15) ≤ 4/80 | 0/80 | T | oz_kalibrasyon.md |
| 65 | kontrol-yildizlari-f5 (02f3c88, 11-26) | Y1 20 olaysız kontrol yıldızında genel P ≤ 0.05 olan ≤ 3 | 2/20 | T | zaman_degisim.md |
| 66 | blok-yeniden-c3 (8f34989, 11-26) | C3a Arecibo CNN: 60 s blok yeniden örneklemede π aralığı π₀ = 0.25'i içerir | 0.19–0.45 | T | sifir_dunyalar.md |
| 66 | blok-yeniden-c3 | C3b Lovell: dosya yeniden örneklemede π aralığı π₀ = 1/3'ü içermez | 0.67–1.00 (11 aday; zayıf) | T | sifir_dunyalar.md |
| 70 | standart-araclar-f4 (8ff3694, 11-26) | S1 Lovell sınama: motor b − c ≥ 0, FETCH (motorun adayları) karşısında, saatte 1 yanlış alarm | 24 vs 17; b 7, c 0 | T | standart_araclar.md |
| 70 | standart-araclar-f4 | S2 Lovell sınama: motor b − c ≥ 0, Heimdall + FETCH karşısında, saatte 1 yanlış alarm | 24 vs 13; b 11, c 0 | T | standart_araclar.md |
| 72 | standart-araclar-2 (e8bac6e, 11-28) | K1 N kalibrasyonu: eşik d33–d40'ta saatte 1, denetim d41–d44, iki yanlı binom P ≥ 0.01 | T 3, C 1; P = 1.00 | T | standart_araclar.md |
| 72 | standart-araclar-2 | K2 S/N kuralı kalibrasyonu, aynı test | T 3, C 3; P = 0.41 | T | standart_araclar.md |
| 72 | standart-araclar-2 | K3 FETCH a (motorun adayları) kalibrasyonu, aynı test | T 3, C 0; P = 0.56 | T | standart_araclar.md |
| 72 | standart-araclar-2 | K4 Heimdall (motorun temizliği) + FETCH a kalibrasyonu, aynı test | T 3, C 3; P = 0.41 | T | standart_araclar.md |
| 72 | standart-araclar-2 | G1 ağ S/N kuralından çok bulur (tek yanlı McNemar P < 0.05) | 19 vs 22; b 0, c 3; P = 1.00 | X | standart_araclar.md |
| 72 | standart-araclar-2 | G2 ağ FETCH a'dan çok bulur | 19 vs 16; b 3, c 0; P = 0.125 | X | standart_araclar.md |
| 72 | standart-araclar-2 | G3 ağ Heimdall + FETCH a'dan çok bulur | 19 vs 23; b 0, c 4; P = 1.00 | X | standart_araclar.md |
| 74 | merdiven-74 (c701e4d, 11-28) | P1 negatif DM fiziksel boş, S/N kuralı (7.69): ileri ve eşik dünyası hızlarının Garwood aralıkları örtüşür | 0 / 0.50 sa vs 3 / 3.97 sa | T | merdiven.md |
| 74 | merdiven-74 | P2 aynısı, ağ (0.982) | 1 / 0.50 sa vs 3 / 3.97 sa | T | merdiven.md |
| 73 | bl-cband (cdf58fd, 11-28) | K1 S/N kuralı kalibrasyonu: eşik d9–d16'da saatte 1 (maskeli), denetim d21–d24, iki yanlı binom P ≥ 0.01 | eşik 6.10; T 7, C 3; P = 1.00 | T | bl_cband.md |
| 73 | bl-cband | K2 ağ kalibrasyonu, aynı test | eşik 0.0032; T 7, C 4; P = 1.00 | T | bl_cband.md |
| 73 | bl-cband | A0 hizalama: tek MJD sütunu ve taramaya düşen listelenmiş darbelerin en az yarısında ±0.2 s içinde ileri aday | sütun Bary_TOA(MJD) bulundu; taramaya düşen darbe 0 (değerler 0.41–0.60, gün kesri; başvuru günü yazılı değil) | X | bl_cband.md |
| 74 | merdiven-74 | R0 yeniden üretim: L3, 72. dal Heimdall + FETCH a ile aynı darbeleri bulur | 23 ve 23, aynı küme | T | merdiven.md |
| 74 | merdiven-74 | M1 L1 (kanal maskesi) L0'dan (ham) çok bulur, tek yanlı McNemar P < 0.05 | 14 vs 13; b 1, c 0; P = 0.50 | X | merdiven.md |
| 74 | merdiven-74 | M2 L2 (normalleştirme) L1'den çok bulur | 11 vs 14; b 0, c 3; P = 1.00 | X | merdiven.md |
| 74 | merdiven-74 | M3 L3 (norm + Gram-SVD) L2'den çok bulur | 23 vs 11; b 12, c 0; P = 2.4e-4 | T | merdiven.md |
| 74 | merdiven-74 | M4 Ft (temiz görüntü) F'den (temizlenmemiş, 72. dal) çok bulur | 18 vs 16; b 3, c 1; P = 0.31 | X | merdiven.md |

## Notlar

- Kapsam: `docs/superpowers/specs/` altındaki 32 ön kaydın hepsi okundu (19 Kasım 2026). Sayısal kapısı **olmayanlar**:
  çekirdek iskelet (0), sentetik üreteç (1), RF modülü (3), kıyas (4; ölçütler betimleyici), çok hüzme (5; eşikler "keyfi,
  kalibre edilecek"), kalibrasyon (6; eşik seçimi, geçti/kaldı yok), bilinmeyen dedektörü çerçevesi (30; kapıları aşama
  belgelerinde). Bunlar mühendislik tanımları ve "bitti" ölçütleridir; sayılmaz.
- Kimlik–yan bant (19. dal, 053dade) ön kaydı kendi metninde "bu iki günde keşif niteliğinde; doğrulayıcı kullanım yeni
  veride" der: Arecibo'daki p = 4e-5 sonucu **ön kayıtlı kapı sayılmaz** (makalede "designed after the excess was seen").
- 15. daldaki H7'nin p'si 0.0037 olmasına rağmen X: Ek 1'in karar kuralı (T1 tutmazsa H7/H8 iddia edilmez) önceden yazılıydı.
- 74. dal P2 ERRATUM (30 Kasım 2026): negatif DM adayları maskeyle ters zamanlarında karşılaştırılmıştı; ileri zamana
  çevrilince ağ sayısı 1 değil 0 (0.50 sa); P1 değişmedi; ikisi de tutuyor. O aday parlak bir darbenin maskesinde
  (`merdiven.md` erratum). Adayların puanları 62/64. dallarda kullanılmıştı; kapılar kör değil.
- 73. dalda A0 tutmadığı için B1, Y1, Y2 hesaplanmadı (ön kayıtta yazılı) ve sayılmadı.
  ERRATUM (30 Kasım 2026): A0 satırındaki açıklama yanlış; değerlendirme kodu listeye günü (57991) eklemiyordu ve liste başvuru
  gününü veriyor. Gün eklenince 6 darbe taramalara düşer, hiçbiri adayla eşleşmez (listenin MJD sütunu verinin barisentrik
  zamanından sabit 4 sa 1.34 s farklı; nedeni bilinmiyor). Karar koşulduğu gibi kalır. Sonradan (kör değil): ATel #10675'in
  15 darbesinin 15'i eşik üstü adayla eşleşir (`bl_cband.md` erratum). Okuyucu düzeltmesi ce222ac (başlıkta
  boş `rawdatafile` dizgisi) Colab koşusu sırasında, hiçbir sonuçtan önce yapıldı; motor ayarı değişmedi.
- 16. dalda (bağımsız liste) hizalama kapısı tutmadığı için sonraki karşılaştırma ön kayıt dışıdır.
- 28. dalda L1–L2 ilk kuralın, E1–E3 ön kayıtlı ekin (kanal içi yayılma sınırı) kapılarıdır; 15. dalda S1′/S2a′ ve 23. dalda
  E1–E3 de böyledir. Ekler, asıl kapı sonucu görüldükten sonra ama **yeni ölçümün sonucu görülmeden** commit edildi; asıl
  satırlar silinmez.
- 70. dalda S1/S2 (b − c ≥ 0) motorun 24/24 sonucu bilinerek kuruldu; c = 0 zorunluydu, kapılar tutmamazlık edemezdi
  (kapı tasarım hatası; hakem raporu 3). Satırlar silinmez; bilgi taşımazlar.
- 72. dalda FETCH g–j modelleri Colab'da yüklenemedi (ön kayıt a–k diyordu); kapılar yalnız model a'ya bağlı, karar etkilenmez.
- Dal 9–10, 20, 22, 24–27, 29, 31, 35, 36, 38, 39: altyapı, arayüz, belge ya da yeniden düzenleme dalları; ön kayıtlı kapı yok.

## Sayım

30 Kasım 2026 (74. dal sonrası) (`python araclar/on_kayit_say.py`): **54 ön kayıtta 194 kapı; 136 tuttu, 55 tutmadı, 2 sınırda tuttu, 1 kısmen;
ayrıca 4 kapı durduruldu** (Aşama 2; toplama girmez). 32 ön kaydın 7'si sayısal kapısızdır, 1'i (kimlik–yan bant) kendi
metninde keşif niteliğindedir.
