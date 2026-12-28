# Ön kayıt — P5: dış kör test (H4) ve J1819-1458

Tarih: 28 Aralık 2026. MeerTRAP arşivi açılmadan, J1819-1458 dosyasının örnekleri okunmadan, tetik ve darbe listelerine bakılmadan
yazıldı. Görülenler: Zenodo kayıt açıklamaları, dosya listeleri, SIGPROC başlıkları; indirme sırasında dosya özetleri (MD5) denetlendi.
P2, P2b, P3 ve P4 sonuçları bilinerek yazıldı. Ortak kurallar: 2026-12-19-revizyon-onkayit.md. Kod: gercek/p5_kor.py.

## Dondurulan ayar ve gerekçesi
- Temizleme: lowrank. H2'nin sınanan ve desteklenen yöntemidir. IQRM+lowrank P3'te ayırt edilemez sonuç verdi; seçilmedi.
- Sıfır dünya ailesi: C16, 12 dünya. P4'teki kuralla: sertifikası geçersiz olmayan ilk aile (sıra C8, C16, C5; C8 geçersiz).
- Nominal FAR 10/saat, DM 20-2000, S/N tabanı 6, 16 s parça, 0,768 ms hedef örnekleme. Yalnız S/N kuralı; triage ve teşhis yoktur.
- Rank kesmesi Marchenko-Pastur kenarının 1,0 katıdır. P3'teki betimleyici bulgu (daha az kip silmek akıyı daha çok korur) ayarı
  değiştirmedi; çünkü yanlış alarma etkisi ölçülmedi.
- Dosya özetleri çalışma kopyasınındır (Windows, CRLF satır sonu). Dondurma kaydı LF sürümünün özetini de verir.

## Sıra
0. Dondurma kaydı ve bu belge herkese açık yüklenir. Sonra gercek/p5_on_denetim.py koşulur: yalnız dosya sayısı yazılır. Aynı adlı iki
   .fil varsa ya da hiç .fil yoksa işlem durur ve hiçbir örnek okunmadan ek ön kayıt yazılır.
1. isle: iki küme. Bitince ön denetim yeniden koşulur (arşiv tam açılmış mı). Kesilen koşu kaldığı yerden sürer, satır silinmez.
2. kilitle: ortak eşik ve aday listesi; liste SHA-256'sıyla commit edilir.
3. Etiket tablosu kilitten SONRA, veri sahiplerinin kaydından ve yayınından derlenir (kaynak, dosya, varsa darbe zamanı ve genişliği, DM),
   kaynağıyla yazılır ve değerlendirmeden önce commit edilir. Yayında adı geçen her kaynak girer; hiçbir satır sonuca bakılarak çıkarılmaz.
4. ac: karar bir kez hesaplanır.

## H4 kararı
- Ölçüt: en az bir kesitinde bulunan kaynak oranının Wilson %95 alt sınırı > 0,5. 26 kaynakta bu en az 18 kaynak demektir. Güç: gerçek
  oran 0,6 / 0,7 / 0,8 / 0,9 iken 0,23 / 0,63 / 0,94 / 1,00.
- Eşleştirme: darbe zamanı verilmişse zaman ±(50 ms + genişliğin yarısı); verilmemişse DM farkı en çok max(10, %10).
- Payda bütün kaynaklardır. Dosyası dışlanan (okunamayan ya da 10 s'den kısa) ya da DM'si 20'nin altında kalan kaynak bulunamadı
  sayılır; dışlananlar çıkarılmış oran ikincil verilir. Kaynakların yarısından azının işlenebilir dosyası varsa H4 "sınanamadı" yazılır.
- Rastlantı oranı (dünya adaylarının aynı ölçütle eşleşmesi) yanında verilir. 0,10'u aşarsa sonuç "rastlantıdan ayrılamaz" notuyla yazılır.
- Holm düzeltmesi H1-H4 için ortak protokoldeki gibidir; H4 aralık kararıdır.
- Kesitler tetikle seçilmiştir: sonuç kesit içi bulma oranıdır, saatlik gök taraması başarısı ya da FRB iddiası değildir.

## İkincil: J1819-1458 (Lovell, 29,5 dk)
- Eşik üstü bütün adayların dönme evresinde toplanması (Rayleigh, P = 4,2633 s), 12 dünyanın aynı değeriyle birlikte. P, etiket açılırken
  katalogla karşılaştırılır; fark 0,0005 s'yi aşarsa asıl değer değişmez, düzeltilmiş hesap sonradan diye ayrıca yazılır.
- Aynı teleskop olduğu için bağımsız teleskop kanıtı sayılmaz.

## Önceden bilinen sınırlar
- C16'nın geçerliliği MeerKAT verisinde sınanmadı. Lovell'de "aralık" sertifikalıdır; GREENBURST'te boş gökyüzü oranı 0,43 [0,21-0,80]
  çıktı (H1 desteklenmedi). FAR bu yüzden "nominal dünya FAR'ı" diye yazılır.
- Güçlü ve düşük DM'li darbeler C16'dan sızar; sızıntı eşiği yükseltir, yani bulma oranını düşürebilir. S/N >= 15 çevresi ±2 s maskelenir.
- Low-rank darbeden de siler (P3'te ortanca kalan akı 0,61); parlak ve kısa kesitlerde etkisi bilinmiyor.
- Donmuş sıra sahte dosyalarla uçtan uca denendi (testler/test_p5_uctan_uca.py); gerçek dış veriyle denenmedi.

## Olumsuz sonuç
Desteklenmeyen ya da sınanamayan H4 aynen yayımlanır. Kod hatası bulunursa asıl karar değişmez, düzeltme sonradan diye ayrı yazılır;
yeni deneme yeni ön kayıt ve yeni veri ister.
