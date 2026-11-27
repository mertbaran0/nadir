# 30. Dal Aşama 1 — bilinmeyen dedektörü (PCA temel çizgi) ön kaydı

Tarih: 12 Kasım 2026 · Tasarım: `2026-11-12-bilinmeyen-dedektoru-design.md` (beyin fırtınası 10, kullanıcının "doğal katil hücre"
fikri) · Kod: `cekirdek/bilinmeyen.py`, `gercek/bilinmeyen_tur.py`, `gercek/bilinmeyen_deney.py` · Testler: `testler/test_bilinmeyen.py`.

**Durum:** yöntem ve ölçüt tanımları ön ölçümden ÖNCE yazıldı. Ön ölçüm (57644) sonrası sayısal eşikler aşağıya eklenip commit
edilir; asıl sınama (57645) ondan sonra çalışır. Aynı iki gün önceki dallarda çok kullanıldı (dürüstlük notu: düzey "aynı veride,
ön kayıtlı, gün bazlı").

## Yöntem

- Temsil: 18. dalın 2 × 64 × 64 aday görüntüleri (frekans–zaman, DM–zaman), düzleştirilmiş (8192).
- Normal model: PCA, açıklanan varyans 0.95 (en çok 300 bileşen), **yalnız A dünyalarının** (d1–d8) aday görüntüleriyle (o günün).
- Puan: yeniden inşa hatası ve gizil uzaklığın B'deki yüzdelik sıralarının büyüğü; p = B'de bu puanı aşanların payı.
- Eşik: B'de (d9–d20; 12 × maskeli gün süresi) saatte ≤ 1 yanlış alarm veren p eşiği.
- Zorunlu pencere (N3): C dünyalarından (d21–d24) rastgele 5 s kesit; desen normalleştirme ve dünya dönüşümünden SONRA, SVD prizmadan
  ÖNCE eklenir; görüntü sabit DM 565'te, sabit konumda (kayan pencere taramasının bir penceresi gibi). Aynı kesitlerin eklemesiz
  hâli "saf" pencerelerdir. Eşleşik süzgeç S/N'si 15. Tür başına 40 ekleme; türler trombon, dizi, ters, ton (eğitimde yok) ve
  karşılaştırma için bilinen (dağılmış geniş bantlı darbe). Zorunlu pencerede "yakalandı": p ≤ saf pencerelerin %1'lik çeyreği.
  Klasik arama karşılaştırması: aynı eklemeli kesitte tek darbe araması (S/N ≥ 6, DM 450–650) eklemenin yakınında aday buluyor mu.

## Ölçütler

- **N1 — kalibrasyon:** C'de eşik altı (p ≤ eşik) sayı, B'yle süre oranına göre kesin binomda uyumlu: p ≥ 0.01.
- **N2 — akıl sağlığı:** katalog darbelerinin "normal değil" bulunma oranı ≥ Wilson alt (ön ölçüm oranı).
- **N3a — bilinmeyen türler:** dört bilinmeyen türün birleşik yakalanma oranı ≥ Wilson alt (ön ölçüm oranı).
- **N3b — klasik aramanın kaçırdığını yakalama:** bilinmeyen türlerde (NK evet, arama hayır) çiftleri (NK hayır, arama evet)
  çiftlerinden çok: McNemar tek yönlü p < 0.05.
- Betimleyici: tür başına oranlar, "bilinen" türle karşılaştırma, katalog dışı ileri adayların oranı.

Tutmayan ölçüt raporlanır; "bilinmeyeni yakalar" iddiası yalnız N3a ve N3b tutarsa yazılır.

---

## Ön ölçüm 1 sonucu (57644; `data/gercek/bilinmeyen/olcum_57644_r0.json`) — tasarım YETERSİZ

| Ölçü | Değer |
|---|---|
| PCA bileşen | 300 (sınır; %95 varyansa ulaşılamadı — gürültü yüksek boyutlu) |
| p eşiği (B, saatte ≤ 1) | 0.0087; N1: B 0.91 / saat, C 0.76 / saat (p = 1.0) |
| N2 katalog darbesi "normal değil" | **3 / 51** |
| N3 bilinmeyen türler (zorunlu pencere, %1 saf çeyreği) | **3 / 160**; klasik arama 58 / 160; bilinen tür NK 1 / 40, arama 40 / 40 |
| Saf zorunlu pencerelerin %1 p çeyreği | 0.174 (saf pencereler aday görüntülerinden farklı dağılıyor) |

**Teşhis:** puan görüntünün TAMAMININ ortalama kalıntısına ve küresel gizil uzaklığa dayanıyor; 8192 pikselde birkaç yüz piksellik
sinyal ortalamada kayboluyor. Bu tasarımdan türetilecek eşikler (ör. N3a Wilson alt ≈ 0.006) anlamsız olurdu; bu yüzden
**asıl sınama (57645) bu tasarımla ÇALIŞTIRILMADI.**

**Düzeltme (Revizyon 1; kullanıcının "kalıntı ısı haritası / tuhaflığın tam konumu" fikrinin doğrudan uygulanması):** piksel
başına kalıntı, A dünyalarındaki piksel kalıntı sapmasıyla ölçeklenir; puan = ölçekli kalıntının k × k pencere ortalamalarının
en büyüğü ("en tuhaf yerel bölge"). Birleşik puan: küresel hata, gizil uzaklık ve yerel puanın B yüzdelik sıralarının büyüğü.
Revizyon 1'in ön ölçümü de 57644'te yapılır; 57645 hâlâ kullanılmamıştır. **Dürüstlük:** aynı günde tasarımı yinelemek aşırı
uyum riski taşır; revizyon sayısı raporlanır.

## Revizyon 1 ön ölçümü (57644; `olcum_57644_r1.json`) ve DONDURULAN eşikler — 57645'ten ÖNCE

| Ölçü | Değer |
|---|---|
| p eşiği (B, saatte ≤ 1) | 0.0091; N1: B 0.91 / saat, C 0.45 / saat (p = 0.32) |
| N2 katalog | 3 / 51 (Wilson %95: 0.020–0.159) |
| N3 tür başına (NK / arama) | trombon 40/40 · 40/40; dizi 3/40 · 18/40; ters 0/40 · 0/40; ton 1/40 · 0/40; bilinen 23/40 · 40/40 |
| N3 bilinmeyen birleşik | 44 / 160 (Wilson %95: 0.212–0.349); yalnız NK 3, yalnız arama 17 (McNemar p ≈ 1.0) |

**Teşhis:** yerel puan, görüntü penceresine giren türleri (trombon, bilinen) yakalıyor; ama temsil FRB'ye özgü (tek kısa darbe,
DM 565'te hizalı, ~84 ms pencere). Uzun (ton, dizi) ve ters süpürmeli sinyaller görüntüye hiç girmiyor. Darboğaz puan değil
temsildir → Aşama 2: sinyal türü varsaymayan, çok ölçekli ham dinamik tayf pencereleri.

**Dondurulan (57645 için):** N1 p ≥ 0.01; N2 oran ≥ **0.020**; N3a bilinmeyen birleşik oran ≥ **0.212**; N3b McNemar p < 0.05.
Revizyon sayısı: 1 (ön ölçüm 1 yetersizdi).
