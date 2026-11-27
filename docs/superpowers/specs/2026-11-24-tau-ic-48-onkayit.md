# 48. Dal — Grup içi saçılma (τ²_iç): değişimi saçılma saymamak (bilim döngüsü, düzeltme; ön kayıt)

Tarih: 24 Kasım 2026. **τ²_iç ile hiçbir sonuç görülmeden yazıldı.**

## Neden

47a ve 47b iki ayrı yerde aynı kökten tutmadı. 47a'da Z5 (gerçek Lovell enjeksiyonu: beliren 0.76, seviye 0.53) ve 47b'de V3
(BL ON enjeksiyonu: 0/100). Tanı (47b, tek enjeksiyon): DerSimonian–Laird τ² tüm dönemlerden kestiriliyor. Değişim varsa
değişimin kendisi "dönemler arası saçılma" sayılıyor, ağırlıklar düşüyor ve z bastırılıyor (ON y ≈ 8, OFF ≈ 3.6, z ≈ 3).
Bu bir hipotezdir; bu dal onu sınar.

## Yöntem (`cekirdek/zaman_degisim.py`, yeni seçenek `tau="ic"`; eski `"dl"` değişmez)

- **Basamak (47a):** her bölme c için saçılma iki yanın kendi ortalamalarından kestirilir:
  - Q_c = Σ_sol w(y − m_sol)² + Σ_sağ w(y − m_sağ)², w = 1/se².
  - C_c = Σ_yan (Σw − Σw²/Σw).
  - τ²_c = max(0, (Q_c − (E − 2)) / C_c).
  - Sonra W_c = 1/(se² + τ²_c) ve z_c 47a'daki gibi hesaplanır; S = max_c z_c².
  - τ² artık sıraya bağlı olduğu için **her permütasyonda yeniden kestirilir**. Permütasyon geçerliliği (değiştirilebilirlik)
    korunur.
- **Biçim yarışı:** seçilen bölmenin τ²_c'si kullanılır, başka bir şey değişmez.
- **ON/OFF (47b):** her atama için τ² ON içi ve OFF içi saçılmadan kestirilir (aynı formül, iki grup, E − 2 = 4 sd).
- **Havuzlanmış sıfır (47b), iki aşama:**
  - Aşama 1: tüm bantların 18 alternatif atamasıyla p ve BH.
  - Aşama 2: aşama 1'de reddedilen bantların alternatif atamaları havuzdan çıkarılır; p ve BH yeniden yapılır. Sonuç aşama
    2'dir.
  - Neden: güçlü bir sinyalin kendi alternatif atamaları sıfırın kuyruğunu şişiriyor.

## Kapılar (47a ve 47b'nin aynısı, yeni tohumlar; τ = "iç")

Tohum kaydırma: 47a'nın her tohumuna +6000 eklenir. Kampanya 57000 + b, 57300 + b, 57700 + i; permütasyon 67000 + b,
67300 + b, 67700 + i; gerçek sınama 59000 + j; Z5 enjeksiyon 58000 + i, Z5 seri 60000 + i. 47b enjeksiyonları 62000 + i.

- **D1 = Z1:** genel sıfırda herhangi bir red ≤ 0.13.
- **D2 = Z2:** FDR ≤ 0.12.
- **D3 = Z3:** basamak gücü ≥ 0.80 ve değişim dönemi ± 1 ≥ 0.80.
- **D4 = Z5:** gerçek Lovell enjeksiyonu; beliren ve seviye için saptama ≥ 0.80 ve doğru sınıf ≥ 0.80.
- **D5 = V1–V4:** BL'de taşıyıcı hedefe bağlı; pencere ve DC dışında red ≤ 2; ON enjeksiyonu saptama ≥ 0.80; her taramaya
  enjeksiyon hedefe bağlı ≤ 0.10. Bu dört alt koşulun hepsi tutmalı.
- **D6:** korunum ≤ 1e-9.
- **Betimleyici:** Z4 (biçim doğruluğu), rastgele yürüyüş "bilinmiyor" oranı, gerçek Lovell redleri, BL yan bantları
  (±22.9 kHz) reddedildi mi?

## Çapraz doğrulama

MATLAB (`matlab/tau_ic_capraz.m`) bağımsız olarak şunları hesaplar:
- 5 sentetik seride τ²_c, S ve c; aynı permütasyon indeksleriyle p eşit olmalı;
- 47b bant değerlerinde aşama 2 z, p ve red kümesi.

Fark ≤ 1e-9 olmalı.

## Raporlama

Tutmayan kapılar olduğu gibi yazılır. 47a ve 47b'nin eski sonuçları silinmez; bu dal bir düzeltme önerisinin sınamasıdır.
