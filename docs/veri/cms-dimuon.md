# İkinci alan verisi: CMS iki-müon olayları (CERN Açık Veri)

- **Kaynak:** CERN Açık Veri Portalı, kayıt 700: McCauley, T. (2014), "Dimuon event information derived from the Run2010B public Mu dataset", DOI 10.7483/OPENDATA.CMS.CB8H.MFFA. Portal sayfasındaki bildirime göre CC0; API kaydında lisans alanı boş.
- **İndirme:** kullanıcı onayıyla, 11 Kasım 2026. `data/parcacik/indirilen/MuRun2010B.csv`, 15 164 517 bayt. Adler-32 `19050705`, portaldaki değerle aynı. `data/` git'te değil; dosya değiştirilmez.
- **Biçim:** düz metin CSV, 100 000 olay + başlık satırı.
- **Sütunlar:** `Run, Event`, sonra iki müon için ayrı ayrı `Type` (G = küresel, T = izleyici müon), `E, px, py, pz, pt, eta, phi, Q` (yük), ve `M` (iki müonun değişmez kütlesi, GeV). `px1` sütun adının sonunda bir boşluk var.
- **Seçim (kaynağın açıklaması):** tam iki müonlu olaylar, kütle 2–110 GeV, müonlardan en az biri yüksek kaliteli "küresel" müon. Kaynak, seçimin CMS'in fizik analizlerindekinden farklı olabileceğini ve verinin tam bir fizik analizi için uygun olmadığını belirtiyor; eğitim amaçlı bir veri kümesi.

**İlk tanıma (yalnız sayım; tümsek aranmadı, kütle dağılımına bakılmadı):**

| Ölçü | Değer |
|---|---|
| Olay | 100 000 (37 çarpıştırıcı koşusundan) |
| Zıt yüklü çift | 63 946 |
| Aynı yüklü çift | 36 054 |
| Kütle aralığı | 2.00–109.98 GeV |
| Müon türleri | iki küresel: 59 485; küresel + izleyici: 40 515 |

Aynı yüklü çiftler bir parçacığın bozunmasından gelemez (yük korunumu); bu alanın doğal "sıfır dünyası" olarak kullanılabilir. Ön kayıttan önce yalnız bu sayılara bakıldı.

**Daha büyük seçenek (indirilmedi):** Zenodo 10.5281/zenodo.5345875, CMS 2012 iki-müon verisi, `DataFiles_csv.tar.gz` 3.18 GB, CC-BY-4.0.
