# 11. Dal — Zemin yarışı: gerçek veride ortak zemin dalgalanmasını ayırma — Tasarım ve Plan

Tarih: 9 Kasım 2026 · Dal: `dal-11-zemin-yarisi` · Onay: [onay] (beyin fırtınası 1'in sonucu).

## Sorun (teşhis, 10. dal sonu)

Gerçek veride (FRB 121102, Arecibo) parazit yokken bile tüm kanallar sürekli birlikte dalgalanıyor (kanal ortalamasının
std'si bağımsız kanallardan beklenenin ~1.7 katı; parazitte 4–7 katı). Sentetikte bu sürekli ortak zemin yoktu; bizim
zincir (`rf_korumali`) ayrık olay aradığı için gerçek veride verinin %0–2'sini temizliyor ve ham veriden farksız.
ZDMF her an ortak kısmı körlemesine silerek kazanıyor ama düşük DM'li gerçek darbeleri de zayıflatır (bilinen bedel).

## Yarışacak yöntemler (kullanıcının beyin fırtınası fikirleri → teknik karşılık)

Hepsi `kiyas/yontemler.py`'de `(x, geo) → temiz` biçiminde; ayrıştırma mantığı `moduller/rf/zemin.py`'de bileşen +
kalıntı olarak (korunum: x = temiz + bileşen, maskeli kanallar dokunulmaz).

| Ad | Fikir (kullanıcı) | Yöntem |
|---|---|---|
| `zdmf` | — (kıyas) | her örnekte ağırlıklı kanal ortalaması çıkarılır |
| `medyan_zemin` | antikor: yabancıyı (darbeyi) zemine katma | ortak zemin r(t) = aktif kanalların MEDYANI; kanal kazancı g_c sağlam EKK; g_c·r(t) çıkarılır |
| `komsu_fark` | diferansiyel / zeminle birlikte dalgalan | her kanaldan komşularının ortalaması çıkarılır (ortak kip bastırma, CMRR) |
| `svd_prizma` | prizma: bileşenlerine ayır | kanal × zaman SVD; tekil değeri beyaz gürültünün Marchenko–Pastur üst sınırını (σ(√T+√C)) aşan kipler çıkarılır (eşik kuramsal, ayarsız) |
| `hizli_avci` | avcı: zeminden hızlı ol, kimseyi yok etme | kanal başına kısa pencereli (0.25 s) kayan medyan taban çıkarılır |
| `kalbur` | anne/yavru koyun: küçüğü geçir, büyüğü tut | kanal başına morfolojik beyaz top-hat (yapı elemanı 0.1 s) — 0.1 s'den geniş yapılar tutulur |
| `etiketle` | virüs: istenmeyene yapış, silme, işaretle | ortak zemin r(t) sağlam z > 3 olan örnekler tüm kanallarda maskelenir (0) |

Sabitler (0.25 s, 0.1 s, z > 3) sonuçlardan ÖNCE, fiziksel gerekçeyle seçildi: en geniş gerçek darbe + kanal içi yayılma
(~40 ms) < 0.1 s < zemin değişim ölçeği; z > 3 alışılmış aykırılık sınırı. Ayarlanmayacak.

## Ölçüt (önceden yazılı)

Bir yöntem "kazandı" sayılır ancak İKİSİNİ BİRDEN sağlarsa:
1. **Gerçek veri:** ters zaman kontrolünden seçilen eşikte (saatte ≤ 1 yanlış alarm, aday kurallarıyla) katalog geri
   kazanımı ZDMF'den büyük (eşitse: katalog dışı aday sayısı ZDMF'den küçük).
2. **Düşük DM koruması:** gerçek veriye eklenen darbelerde (DM 20–100, S/N 15, 200 ekleme, 57644+57645 rastgele zaman)
   ekleme konumunda bulunan S/N'nin medyanı ZDMF'ninkinden büyük. Aynı eklemeler tüm yöntemlere aynen uygulanır.
Ayrıca rapor: S/N ≥ 6 katalog geri kazanımı, katalog dışı aday sayısı, yüksek DM eklemelerinde (DM 450–650) S/N medyanı.

## Dosyalar

- `moduller/rf/zemin.py` — 6 yöntem (bileşen + temiz), korunum.
- `kiyas/yontemler.py` — YONTEMLER'e eklenir (tarama.py bunları kullanabilir).
- `gercek/ekleme_sinavi.py` — düşük/yüksek DM ekleme sınavı (kaldığı yerden).
- `gercek/zemin_yarisi.py` — orkestrasyon + `docs/sonuclar/zemin_yarisi.md`.

## Testler (önce)

Sentetik: ortak zemin (kanal kazançlı yavaş + hızlı ortak dalgalanma) + beyaz gürültü + dispers darbe (DM 30 ve 565):
her yöntem korunumu sağlar, maskeli kanala dokunmaz, ortak kip varyansını düşürür (etiketle hariç: maskelenen oran),
DM 565 darbesinin S/N'sini %50'den fazla düşürmez. Kalbur: 0.3 s genişlikli geniş bant tümseği bastırır, 5 ms darbeyi korur.
