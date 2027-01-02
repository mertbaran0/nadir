# Dondurma kaydı — H15: Lovell'in gerçek patlamalarında düşük rank ve IQRM + Zero-DM

2 Ocak 2027. Ön kayıt: 2027-01-01-h15-lovell-rakip-onkayit.md (SHA-256 38440713a76abf8eb50a71bd69d19d68a9650b6830fef05448c509658fdc8777). Bu kayıt sınama koşusundan önce yazıldı.

## Sınama öncesi denetim
- Ön kayıt, ayar koşusundan sonra ve sınamadan önce değişti; neyin neden değiştiği ön kaydın "Ayar koşusundan sonra değişenler" bölümündedir. Değişiklikler rakibin lehinedir.
- Bir düşük rank işi 72. dalın kaydıyla, bir IQRM + Zero-DM işi ayar koşusunun kaydıyla birebir aynı çıktı.
- Kayıtlı düşük rank satırları yeni değerlendirmede 72. dalın eşiğini ve aynı 22 patlamayı verir (otomatik test).
- MATLAB kontrolü yinelenmedi: temizleme H7'deki koddur, dünya eşiğinin kuralı 72. dalda MATLAB ile denetlenmişti. Yan bant eşiği aynı eşik işlevini başka adaylarla çağırır.

## Sınamada koşan kollar
Temizlenmemiş; Zero-DM; IQRM (dünya eşiği için ayar 4, gerçek veri eşiği için ayar 0); IQRM + Zero-DM (dünya eşiği için ayar 0, gerçek veri eşiği için ayar 4). Toplam 1674 iş;
ayar koşusunda koşmuş 160 iş (geliştirme dosyaları) yeniden koşmaz. Düşük rankın satırları kayıtlıdır.

## Donmuş kod (SHA-256, satır sonu LF)
Paketler: iqrm 0.2.0, numba 0.68.1, numpy 2.5.4, scipy 1.18.1.
- `docs/revizyon/h15_ayar.json` (seçilen ayarlar): c057f3ba9046c959d4ea755c81df432f5c7465a3debaca47903ffee4fcc58b94
- `gercek/h15_lovell.py`: 01841bf3e1e811e2a4caa29a528bb060d340268f70e0f734a82cbc5eea926b7a
- `gercek/h7_yontem.py`: a7a94ebb722e6fbf15279b73ef99e62228836d468141741338eeaf350daeb76a
- `gercek/lovell_ag.py`: 18079216127cb6944b9c33e08b4bcba862439e8457898cdc64d16ce85017870d
- `gercek/tarama.py`: abdd9092915a5b1ebecb503bcff065fab7b664d04a2d9e8230a1a9823185cadc
- `gercek/hizli_pencere.py`: 2047c7819521729a8fed7f0a647ee66d3bf65c79c9a900be066d02af34ee6ed4
- `gercek/pencere_lovell.py`: cfe240c1e21a19f37c8e2c325d942b5133bdcfb42aea853734e3b3ef8dc71f54
- `gercek/lovell.py`: f0ea4eb081e31d6eae2c67730ab4023293f43bf94fbe61456bdc4876ac84a0ad
- `gercek/lovell_deney.py`: b7f155cbe5fd37912f432427122edb109adaf117a77dbec22d9d5e4a7f5d3367
- `gercek/lovell_ag_analiz.py`: e75963dc8cfe05955c665a1712e0f34d9042cb2874384979547b662e896f85f1
- `gercek/standart_72.py`: 8902a5a795558f8b5ad6c6e23d54dce15cca8fd1489e354f7f577c7604d7fd62
- `gercek/f4_standart.py`: c97e5fe2a7d1aef8a428f9d4e79a7054af59d0b236146d6f19d8a4a3a01a76b6
- `gercek/dunya.py`: 1424471111a3933bd174c002aa1cd3f7027ed9b74d9fe28aed260c2ada40f6b3
- `gercek/dunya_analiz.py`: 52231038f738b35214b5ace9dbdf072f3fa4aa1ecb0109eb1e73b20a3d0420a1
- `gercek/siniflandirici.py`: d56f1ab003378bddb48f9ac6328a1d577bf3a62f7b12aa6b8db616ca350887f7
- `gercek/geri_bulma.py`: 1275c66e8378f5c16044d0d688021f1e01524967f4a580afc39721273309d5b9
- `gercek/kesme_lovell.py`: b204f70fddc41496db7b2f8eef7ac42cba98cb3211b864344ed29b6796deb192
- `gercek/temizleyiciler.py`: 0931bf46bf7b5d1f5054ba12ade7523ad3c0aefc1682b1bcb3647da413ffa4b1
- `gercek/kanit.py`: e7995ec239b10e8aa122f2d3cc62af9dcc378e10614c89c690ec7be7dd430338
- `gercek/pencere.py`: 9ea2d767c1eaa7cecf54b543d5db364d1fd2d455acdb8c50bb6e6cfdec02d15d
- `gercek/goruntu.py`: 464b8d3ad222398a894ceb639a4b3a0a8393e239669cf57f66e0745c1b700e63
- `gercek/yalniz_dm.py`: a0255fec1bdb0c73868cacc4a3f9e0281bb13686febf2b7f19c3239d57ea1149
- `moduller/rf/okuyucu.py`: f47c20b2dc14e96272db24c802a1d0b0012784bfc008093b678071948a4cfb13
- `moduller/rf/kenar_alici.py`: 4027f15201d85fb08ccdca60d353be75ce40c0f6e2e50d2d0a85a351501ed3a5
- `moduller/rf/arama.py`: 57041f0242ce5a54ad9528757f1905f86308ef2d3623d626b22d782bc0d20049
- `sentetik/fizik.py`: b7535227d68ffe4fcfa751eed0ea6597d979138024bea68b6855032b2cfcf323
