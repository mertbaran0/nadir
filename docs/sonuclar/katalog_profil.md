# 45. Dal — Katalog bağlama ve tür profili: sonuçlar (bilim döngüsü, alt proje 5)

Tarih: 23 Kasım 2026. Ön kayıt: `docs/superpowers/specs/2026-11-23-katalog-profil-onkayit.md` (uygulama notuyla; ikisi de
kapı sonuçları görülmeden). Kod: `cekirdek/katalog_bag.py`, `cekirdek/tur_profili.py`, `moduller/rf/denetim.py`,
`moduller/parcacik/denetim.py`, koşucu `gercek/katalog_profil.py`. Çıktı: `data/katalog/ozet.json`.

## Özet

| Kapı | Ölçülen | Eşik | Sonuç |
|---|---|---|---|
| K1 RF regresyonu (yeni bağlama = `kiyas.eslestir`) | 20/20 (yöntem, gün) dosyasında çiftler aynı | %100 | **TUTTU** |
| K2 parçacık regresyonu (yeni bağlama = `tumsek.eslestir`) | 4/4 tümsek (J/ψ, ψ(2S), Υ(1S), Z) | %100 | **TUTTU** |
| K3 rastlantı eşleşmesi (havuz) | Σ E0 / Σ eşleşme = 62.7 / 1229 = 0.051 | ≤ 0.05 | **TUTMADI** |
| K4 köken | kaynak özetleri bağımsız SHA-256'ya eşit; dosyalar koşudan önce ve sonra aynı | %100 | **TUTTU** |
| T1 gerçek veride denetim | Arecibo (2 gün), Lovell, CMS: çelişki yok; CMS M, Q, E doğrulanmış | — | **TUTTU** |
| T2 çelişki yakalama (200 bozulmuş örnek) | yakalama 1.00; bozulmamışta yanlış çelişki 0.00 | ≥ 0.95 / ≤ 0.05 | **TUTTU** |
| T3 tanınmayan girdi (50) | 50/50 "bilinmiyor" | %100 | **TUTTU** |

## K3: rastlantı eşleşmesi yöntemden yönteme çok değişiyor

Adaylar zamanda 1–100 s kaydırılınca (200 kaydırma) katalogla eşleşen ortalama aday sayısı (E0), gözlenen eşleşmeyle
oranlandı:

| Yöntem grubu | Aday sayısı (gün başına) | E0 / eşleşme |
|---|---|---|
| ham, etiketle, hızlı avcı, rf korumalı | 3 700–5 300 | 0.054–0.097 |
| kalbur, medyan zemin, zdmf | 3 500–4 400 | 0.051–0.076 |
| komşu fark | 2 200–2 400 | 0.035–0.041 |
| svd prizma, svd zdmf | 320–370 | 0.006–0.007 |

Havuzda oran 0.051, eşik 0.05: kapı kıl payı tutmadı ve öyle yazılır. Anlamı: S/N eşiği uygulanmamış ham aday listelerinde
katalog eşleşmelerinin yaklaşık %5–10'u şans eseri beklenir (57644'te daha çok: gün başına daha çok aday, daha az darbe).
SVD tabanlı yöntemlerde bu oran %1'in altında. Bundan sonra her katalog bağlamasında E0 / eşleşme oranı raporlanır; "bulunan
darbe" sayıları bu oranla birlikte okunmalıdır. Daha önceki RF sonuçlarının çoğu S/N eşiği ve geçerlilik kurallarından
geçmiş listelerle verilmişti; bu ölçüm onları geçersiz kılmaz, ama ham listelerle verilen sayılarda düzeltme payıdır.

## Tür profili

- Arecibo ve Lovell `.fil`: kanal sayısı **bayt akışının katlanmasıyla** bağımsız olarak doğrulandı (bant geçiren şekil
  yalnız başlıktaki kanal sayısında belirdi). `tsamp`, `fch1`, `foff` belgelenmiş kaldı: başlıkta bağımsız bir süre yok ve
  frekans sırasının doğrulanması dağılmış bir darbe ister.
- CMS: bildirilen değişmez kütle (M), (E, p)'den yeniden hesaplananla tutuyor; yükler ±1; E ≥ |p|.
- Hiçbir alan tahmin edilmedi; akı birimi "bilinmiyor" kaldı.

## Mühendislik düzeltmeleri (sonuç görülmeden, uygulama notunda)

RF modülünün tanıma adımı 4.6 GB'lık dosyanın tamamını okuyordu ve standart SIGPROC alanı `rawdatafile`'ı tanımıyordu;
artık yalnız başlığı tam alan tablosuyla okur. `.fil` okuyucusu veriyi başlıktaki kanal sayısıyla biçimlendirdiği için
"kanal sayısı = veri kanal sayısı" denetimi bağımsız değildi; katlama denetimi bunun yerine geçti.

## Sonraki adımlar

1. Alt proje 6: kovalar, terfi kuralı ve kovalarda FDR denetimi; bağlama durumları (eşleşme / uyuşmazlık / yeni) kovalara
   girdi olur. Rastlantı oranı, "yeni" kovasının beklenen sahte payına eklenir.
2. Frekans sırası doğrulaması: katalogdaki parlak bir darbenin dağılma yönünden (ayrı ön kayıt).
