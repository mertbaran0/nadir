# 44. Dal — Fikir motoru (alt proje 4): tasarım ve ön kayıt

Tarih: 20 Kasım 2026. **F1–F5'in hiçbir sonucu görülmeden yazıldı.** Program: `2026-11-19-bilim-dongusu-design.md` A.6,
A.7 (alt proje 4). Literatür: ajan B, aday 1 ("hipotez = ayrıştırıcı adayı", boş dünyada sahte alarm sınavı, körleştirilmiş
yeniden keşif). Kararlar Claude'un (kullanıcı kuralı, 19 Kasım).

## Fikir

Bir fikir metin değildir; **yürütülebilir bir ayrıştırıcı şablonu ve parametre aralığıdır**. Fikrin kaynağı (kural motoru,
açık model, Claude API) ne olursa olsun, fikir aynı motor kapısından geçer:

1. **Korunum:** bölge = bileşen + kalan (tam).
2. **Kazanç:** şablonun bölgede açıkladığı enerji (ΔNLL, birim varyans) ölçülür.
3. **Boş dünya sınavı:** aynı şablon, aynı aramayla, şablonun **kendi bildirdiği yok edici ailenin** 40 sıfır dünyasında
   uydurulur. Deneysel p = (1 + #{boş kazanç ≥ veri kazancı}) / 41. Kabul: p ≤ α / k (k = sınanan fikir sayısı, α = 0.05;
   Bonferroni).
4. **Sınanamaz:** yok edici ailesi olmayan şablon (ör. dağılmamış anlık geniş bant, dar bant ton) kabul edilemez. Fikir
   silinmez; "sınanamaz (alet ile ayırt edilemez)" olarak kalır.

## Şablon dilbilgisi (`moduller/rf/sablonlar.py`)

Her şablon: parametre ızgarasında eşleşmiş süzgeç araması → şekil S(kanal, zaman) → kanal başına en küçük kareler genliği
(negatifse 0) → bileşen. Kazanç = Σ_kanal (Σ_t x·S)² / Σ_t S² (pozitif genlikli kanallar).

| Şablon | Parametreler | Yok edici aile |
|---|---|---|
| T1 süpürme | gecikme = a·(ν⁻² − ν_üst⁻²), 30 ≤ |a| ≤ 1000 (DM ızgarası; dağılmış); genişlik 1–16 örnek | C; a = 0 yalnız açıkça {a: 0} ile → sınanamaz |
| T2 doğrusal kayma | gecikme = b·(ν_üst − ν), b ∈ ±[0, 0.4] s / bant; genişlik 1–16 | C |
| T3 dizi | T1 süpürmesinin P aralıklı 5 kopyası, P ∈ 20–100 ms (adım 1 ms), a T1'in en iyisinde | C |
| T4 dar bant | 1–3 komşu kanal, bölge boyunca sürekli | sınanamaz |

## Fikir kaynakları (`cekirdek/fikir.py`; tek arayüz `fikir_uret(parmak_izi, butce) → [Fikir]`)

- **Kural motoru (bağlı değil):** 42. dalın tahlil bulgularından (dm_isareti, yayilim, sure, periyodik, desen) öncelik sırası
  üretir. Kurallar (sabit, bu belgede): periyodik = var → T3; dm_isareti pozitif/negatif → T1 (işaretli); desende R
  bozuldu ve dm sıfır değil → T2; yayilim dar ve sure sürekli → T4; dm sıfır ve anlık → T1(a = 0). Kalan şablonlar
  sırayla eklenir. Bütçe k = 2 fikir.
- **Dışa aktar / içe al (açık model ve Claude API için):** bölge özeti + şablon dilbilgisi JSON'a yazılır; dönen JSON aynı
  şemayla (şablon, parametre aralığı, öngörü, kaynak) okunur ve aynı kapıdan geçer. Bu dalda yalnız arayüz ve sahte
  (mock) kaynakla test edilir; dil modeli koşusu ayrı ön kayıtla yapılacak (44b).

## Sınama yatağı

42. dalın sentetik aleti (`sentetik_arka_plan`, 64 kanal, 16 s). Bölge: olay haritasında en küçük p'li 1 s'lik karo. Tahlil bulguları 42. daldaki gibi karonun ±0.25 s çevresinde;
şablonlar, DM 1000 süpürmesini (≈ 2.9 s) içerecek şekilde karonun ±1.75 s çevresinde (4.5 s) uydurulur. Aday karo (eklemeli verilerde, eklemenin ±0.5 s içine düşen en olağan dışı bölge; yoksa "bulunamadı" = başarısız). Her
bölgede dört sınanabilir şablon (T1 işaretli, T2, T3 ve T1 a = 0 sınanamaz) bir kez uydurulur ve kapı sonuçları kaydedilir.
Kural motoru ve rastgele seçim aynı kayıtlardan değerlendirilir.

Doğru şablon eşlemesi (önceden): bilinen → T1 (a > 0); ters → T1 (a < 0); ton → T2; trombon → T2 ya da T1 (a > 0); dizi →
T3; anlik_genis ve dar_ton → kabul edilen şablon olmamalı.

## Kapılar

- Tohumlar: sıfır 44000–44049; eklemeler 44100 + 100·tür_sırası + i (i = 0…19), S/N 30.
- **F1 (yanlış keşif):** 50 sıfır bölgede (ekleme yok) kural motorunun en az bir fikrinin kabul edilme oranı ≤ 0.10.
- **F2 (körleştirilmiş yeniden keşif):** kitaplıkta olmayan gökyüzü benzeri türlerde (ters, ton, trombon, dizi; 20'şer)
  kural motorunun bütçe içinde doğru şablonu kabul ettirme oranı (havuz) ≥ 0.6.
- **F3 (kuralların değeri):** aynı bölgelerde, rastgele 2 sınanabilir şablon seçiminin (her bölge için 1000 rastgele
  seçim ortalaması) yeniden keşif oranından en az 0.15 yüksek.
- **F4 (parazitte sınanamaz):** anlik_genis ve dar_ton (20'şer) bölgelerinde kabul edilen gökyüzü şablonu oranı ≤ 0.10.
- **F5 (korunum):** tüm uydurmalarda |bölge − (bileşen + kalan)| ≤ 1e-9.
- **Betimleyici:** bilinen (kontrol, 20) için aynı ölçüler; kazanç p dağılımları.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır; eşikler ve sabitler sonuç görüldükten sonra değiştirilmez. Dil modeli kaynakları bu
ön kayda dahil değildir.

## Uygulama notu (20 Kasım 2026, kapı tohumlarının hiçbir sonucu görülmeden)

Kapı dışı bir tohumla (999) yapılan duman testinde 1.5 s'lik tahlil bloğunun DM 565 süpürmesini (≈ 1.66 s) göremediği ve
"dm_isareti = sıfır" verdiği görüldü. Bu yüzden tahlil de şablonlarla aynı ±1.75 s (4.5 s) blokta yapılır; tahlil
referansı (bulgu sınıfları için sıfır dağılımı) aynı kuralla kurulur: 42. dalın 40 C dünyasında (tohum 42) olay
haritasının en küçük p'li karoları, ±1.75 s blok, 20 bölge. T1'in tam DM araması dünya başına bir kez yapılıp işaretlere
göre önbellekten okunur (sonuç aynı). Kapılar, eşikler ve tohumlar değişmedi.
