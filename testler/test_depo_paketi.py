"""Depo paketi: GitHub'a gidecek .gitignore paketteki veri dosyalarını (sonuçlar, ağırlıklar, MATLAB girdileri) dışarıda
bırakmamalı; ham büyük biçimler yine dışarıda. Bağlı: araclar.depo_paketi.
"""
import fnmatch

from araclar import depo_paketi as D


def _yok_sayilir(yol: str, kurallar: list[str]) -> bool:
    for k in kurallar:
        k = k.strip()
        if not k or k.startswith("#"):
            continue
        if k.endswith("/") and (yol.startswith(k) or f"/{k}" in f"/{yol}"):
            return True
        if fnmatch.fnmatch(yol.split("/")[-1], k):
            return True
    return False


def test_paket_gitignore_veriyi_birakmaz():
    k = D.PAKET_GITIGNORE.splitlines()
    for yol in ("data/f4/sonuc.json", "data/model/agirlik_lovell_B.npz", "data/f4/matlab/f4b.csv", "data/lovell/ag/resimler_lovell.npz"):
        assert not _yok_sayilir(yol, k), yol
    for yol in ("data/lovell/acik/lovell_000.fil", "x/__pycache__/a.pyc", "a.npy"):
        assert _yok_sayilir(yol, k), yol


def test_onay_alintilari_karartilir():
    k = D.karart
    assert k('Dal: `d` · Onay: kullanıcı "örnek bir, iki".') == "Dal: `d` · Onay: [onay]."
    assert k('Onay: kullanıcı "örnek üç\ndört" dedi; tasarım') == "Onay: [onay]; tasarım"
    assert k('Onay: kullanıcı "örnek beş" ve\n"örnek altı" dedi; bu') == "Onay: [onay]; bu"
    assert k('(aralıklı istek; kullanıcının "örnek yedi" onayıyla)') == "(aralıklı istek; [onay])"
    s = 'Kaynak: kullanıcının "bağımsız tanık" fikri; eşik 0.05'           # fikir alıntıları ve içerik kalır
    assert k(s) == s
