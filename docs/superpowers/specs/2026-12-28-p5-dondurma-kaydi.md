# Dondurma kaydı — P5 dış kör test

Tarih: 28 Aralık 2026. Bu kayıt yazıldığında dış test verisinin hiçbir örneği işlenmemişti. Kurallar: 2026-12-28-p5-kor-test-onkayit.md.

| Ayar | Değer |
|---|---|
| yontem | lowrank |
| aile | C16 |
| dunya | 12 |
| nominal | 10.0 |
| dm | [20.0, 2000.0] |
| parca_s | 16.0 |
| hedef_ts | 0.000768 |
| esleme_s | 0.05 |
| dm_tol | max(10, %10) |
| yerel commit | fa7444109d37865d4051be10b40721fd56bd4213 |
| ayar dosyası (p5_donmus.json) SHA-256 | 35d52da752255eecbeb4221224ffa7d7a88c1a1ec65092e6f821475c9c8b97b0 |
| ön kayıt SHA-256 (LF) | ae3bf07a5f55acdf93bede0778e85d90d74fbb4454e264ec6a295ab1195ea906 |

Kod özetleri (SHA-256). İlki koşuda denetlenen çalışma kopyasınındır, ikincisi aynı içeriğin LF satır sonlu sürümünündür. Üç dosyanın
(iqrm, fizik, okuyucu) çalışma kopyası CRLF, ötekilerinki LF satır sonludur; ön kayıttaki "CRLF" notu yalnız bu üçü için geçerlidir.

| Dosya | Çalışma kopyası | LF |
|---|---|---|
| gercek/p5_kor.py | 30e8a8d39a15af59c9482637d9fb2f3bde0cead8f363d718cc29b860c3eb7ac3 | 30e8a8d39a15af59c9482637d9fb2f3bde0cead8f363d718cc29b860c3eb7ac3 |
| gercek/temizleyiciler.py | 0931bf46bf7b5d1f5054ba12ade7523ad3c0aefc1682b1bcb3647da413ffa4b1 | 0931bf46bf7b5d1f5054ba12ade7523ad3c0aefc1682b1bcb3647da413ffa4b1 |
| gercek/hizli_ara.py | e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7 | e15de62be117972acf4e458f4734835628ef94716e159d037dbf7b23261d6fd7 |
| gercek/null_aileleri.py | 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc | 91e8f099543e4d34aa22451122bacaac19cc3f8a9763caf8e088b484a949c9fc |
| gercek/zaman_dogrula.py | ead395ef645edca6d761e6e6a89a621920ac12aa58bf7e7533993338210308a8 | ead395ef645edca6d761e6e6a89a621920ac12aa58bf7e7533993338210308a8 |
| kiyas/iqrm.py | 443b1b4ae90871bb8689dcc48076f00209e0daf545a6e02e940154e0f462bbc2 | 8bb568c3a334f85b9cd84938d93684252251186e680df429bad870b195724b5e |
| sentetik/fizik.py | b6dd692ebaa536169e378df7060d766d0c8ff28acb8253cefa26fcc46187aad2 | b7535227d68ffe4fcfa751eed0ea6597d979138024bea68b6855032b2cfcf323 |
| moduller/rf/okuyucu.py | 4c6318975dab430735eab215e6b2cb2a9d5e2954649eebe5b2d8ab9ab955df67 | f47c20b2dc14e96272db24c802a1d0b0012784bfc008093b678071948a4cfb13 |

Kod, kör test sonucuyla birlikte yayımlanacak; özetler o zaman karşılaştırılabilir.
