"""Varsayılan modül kayıt defteri (2a): motorun bildiği bütün veri türleri tek yerde. Tür tanıma çekirdeğin yarışmasıyla
yapılır (cekirdek.kayit_defteri): eşik altı ya da beraberlik "bilinmiyor" döner, tahmin yapılmaz. Arayüz ve koşucular
bunu kullanır. Bağlı: cekirdek.kayit_defteri, moduller.{rf, parcacik, bl, isik}.
"""
from __future__ import annotations

from cekirdek.kayit_defteri import Registry


def varsayilan_kayit() -> Registry:
    from moduller.bl.modul import BLModulu
    from moduller.isik.modul import KeplerModulu
    from moduller.parcacik.modul import ParcacikModulu
    from moduller.rf.modul import RFModule
    kd = Registry()
    for m in (RFModule(), ParcacikModulu(), BLModulu(), KeplerModulu()):
        kd.register(m)
    return kd
