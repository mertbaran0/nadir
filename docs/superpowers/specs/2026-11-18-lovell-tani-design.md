# 37. Dal — Ayırıcı tanının Lovell kalibrasyonu (ön kayıt)

Tarih: 18 Kasım 2026 · Önceki: 36. dal (B2): ayırıcı tanı NADİR'de çekirdeğin puanlayıcısı; tablo Arecibo'da kalibre. Lovell'de
gerçek katalog darbesi (lovell_000, S/N 16) "parazit" teşhisi aldı (ham ortak zemin dm0'ı şişiriyor). Beyin fırtınası
(`docs/beyin-firtinalari.md`, 37. dal): **(a) tanım ve testler aynı, olabilirlik tablosu alete yerel** + emniyet supabı.
**Bu belge hiçbir Lovell G/S özelliği hesaplanmadan yazıldı.**

## Yöntem (sabit)

- Hat: NADİR'in parça hattı (`arayuz/canli.parca_isle`: seyreltme 8, tam kanal, çekirdek döngüsü, S/N ≥ 6, DM 450–650);
  özellikler 36. daldaki tanımlarla (`moduller/rf/tani.py`: dm0 oranı ham kesitte, en parlak kanal payı temizlenmişte, sınır,
  kimlik DM 540–600). Doygunluk testi parça hattında yok (36. dalla aynı).
- **G (gerçek):** Lovell listesindeki darbeler (Rajwade ve ark. 2020; 4.5 < t < 55.5 s), ileri taramada ±`TOL_S` içinde bulunan en
  yüksek S/N'li aday. **S (sıfır dünya yanlışı):** d1–d4 dünyalarında (kanal bloğu karıştırma, `gercek.dunya.uygula`) bulunan
  tüm adaylar. 31 dosyanın 7 parçası.
- Tablo kuralı 21. dal / 36. dalla AYNI (`araclar/tani_tablosu.tablo`: H1 ← G, H4 ← S, Laplace +1; H2/H3 ön bilgi).
- **Çapraz doğrulama (dosya grubu):** 28. dal bölmesi (ön ölçüm 8 dosya / sınama 23). Ön ölçüm tablosu sınama grubunda, sınama
  tablosu ön ölçüm grubunda sınanır; sayılar birleştirilir. NADİR'e konan son tablo tüm dosyalardan.

## Ölçütler (çapraz doğrulanmış)

- **T1:** G'nin H1 teşhisi alan payı ≥ 0.80 (Arecibo 21. dal V1 ile aynı eşik).
- **T2:** S'nin H1 teşhisi alan payı ≤ 0.20 (Arecibo'da bu ölçüt TUTMAMIŞTI: 0.30; betimleyici olarak yine raporlanır).
- **Emniyet supabı (dm0 kör mü):** G ve S'de dm0 = "evet" payları arasındaki fark < 0.10 ise dm0 testi bu alette ayırt edici
  değildir → **(b)** (temizlenmiş veride dm0) ikinci aşama olarak ayrı bir ön kayıtla denenir. Fark ≥ 0.10 ise (a) kalır.
- Betimleyici: test başına G/S "evet" payları; Arecibo tablosuyla Lovell tablosunun farkı; lovell_000'daki S/N 16 darbenin
  yeni teşhisi.
- Hiçbir eşik sonuç görüldükten sonra değişmez. "Ayar yapmadan" iddiası şöyle yazılır: **tanı mantığı ve testler aynı;
  olabilirlik tablosu alet başına kendi sıfır dünyalarından ve az sayıda bilinen darbeden öğrenilir.**
