# 8b — Aday sınıflandırıcı (gerçek veri, katalogsuz eğitim): Tasarım ve Plan

Tarih: 10 Kasım 2026 · Dal: `dal-8-gercek-veri` · Onay: [onay].

## Sorun

Tarama darbelerin %90+'ını buluyor (S/N ≥ 6) ama gerçek verideki ağır kuyruklu gürültü/parazit binlerce yanlış aday
üretiyor; saatte ≤ 1 yanlış alarm eşiğinde geri kazanım %2–5. Ayırma için aday sınıflandırıcı gerekir.

## İlke: katalog eğitimde hiç görülmez

- **Olumsuz:** ters zaman verisinin kendi adayları (dispers darbe ters yönde toplanamaz → kesinlikle darbe değil).
- **Olumlu:** ters zaman verisine eklenmiş sentetik dispers darbeler (DM 455–645, genişlik 0.5–15 ms, Gauss bant zarfı
  merkez 1150–1775 MHz, FWHM 80–1000 MHz; hedef S/N 6–30 log-düzgün). Genel FRB önbilgisi; katalogdan ayar yok.
- İki sınıf da **ters veriden** → model "ileri/ters" farkını kısayol olarak öğrenemez; tek fark eklenen darbe.
- Ekleme, temizlemeden ÖNCE yapılır (gerçek darbe de temizlemeden geçer) ve eklenen darbe aramadan geçip aday olursa örnek
  olur (tespit edilemeyen eklemeler örnek değildir).

## Değerlendirme (gün gün çapraz)

Bir günün ters verisiyle eğit → öbür günün (a) ters adaylarında sınıflandırıcı eşiğini saatte ≤ 1 yanlış alarm olacak
şekilde seç, (b) ileri adaylarında katalogla geri kazanımı ölç. İki yön (57644 → 57645, 57645 → 57644) toplanır.
Temizleme: ZDMF (taramada en iyisi). Aday kuralları (DM tepesi aralıkta, genişlik, süpürme) aynen uygulanır.

## Özellikler (bakış açıları; DM ve S/N'nin kendisi girmez — eklenen dağılıma bağlı kısayol olmasın)

Aday DM'inde dedisperse edilmiş ±0.5 s kesit üzerinde:
1. **DM eğrisi:** ΔDM = 3, 10, 30 pc/cm³ uzaklıkta S/N / en iyi S/N (iki yan ortalaması) — dispers darbe sivri, parazit düz.
2. **Sıfır DM:** aynı pencerede DM 0 S/N'si / en iyi S/N.
3. **Alt bantlar:** aktif bant 4'e bölünür; alt bant S/N'lerinin en büyük payı, eşiği (S/N > 2) aşan alt bant sayısı,
   alt bant varış zamanlarının yayılımı / genişlik.
4. **Tayf:** darbe penceresi tayfının kanal ACF'si (pürüzsüzlük), 2σ üstü kanal kesri.
5. **Yerel gürültü:** darbe dışı dedisperse serinin basıklığı ve std / sağlam σ oranı (ağır kuyruk).
6. **Yalıtım:** ±2w kaydırılmış kutuların S/N'si / en iyi.
7. **Genişlik:** log w.

## Model

`cekirdek/ogrenme.py` (lojistik / MLP, doğrulamayla seçim, sıcaklık). Puan = olasılık(darbe).

## Dosyalar

- `gercek/kesit.py` — kesit alma (ileri/ters), ekleme (`darbe_ekle`).
- `gercek/aday_ozellik.py` — özellikler.
- `gercek/egitim_kumesi.py` — ters adaylar + eklemeler → CSV (kaldığı yerden).
- `gercek/siniflandirici.py` — gün gün çapraz eğitim/değerlendirme → rapora bölüm.

## Testler (önce)

- kesit: ters kesit, ileri kesitin zamanda tersidir; ekleme sonrası aramada eklenen DM/zaman bulunur.
- özellikler: sentetik dispers darbe vs sıfır-DM geniş bant parazit → DM eğrisi ve sıfır-DM özellikleri ayrışır; sonlu.
- eşik seçimi ve geri kazanım: elle kurulmuş küçük kümede doğru.

## Başarı ölçütü (önceden yazılı)

Saatte ≤ 1 yanlış alarmda (tutulan günün ters adaylarından) katalog geri kazanımı ≥ %50 ve kuralsız/sınıflandırıcısız
%5'ten belirgin yüksek. Tutmazsa olduğu gibi yazılır.
