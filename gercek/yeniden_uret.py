"""Gerçek veri zincirini baştan sona yeniden üretir (her adım kaldığı yerden devam eder): tarama (3 yöntem × 2 yön) →
sınıflandırıcı veri kümesi → gün gün çapraz sınıflandırıcı → rapor → inceleme galerisi → doğrulama. 10. dalda S/N
düzeltmesinden sonra kullanıldı; günlük data/gercek/yeniden_log.txt. Bağlı: gercek/*.py betikleri.
"""
from __future__ import annotations

import datetime
import os
import subprocess
import sys

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
ADIMLAR = ([["gercek/tarama.py", y, d] for y in ("zdmf", "ham", "rf_korumali") for d in ("ileri", "ters")]
           + [["gercek/egitim_kumesi.py", "4000"], ["gercek/siniflandirici.py"], ["gercek/rapor.py"],
              ["gercek/inceleme.py"], ["gercek/dogrulama_calistir.py"]])


def main() -> int:
    gunluk = os.path.join(KOK, "data", "gercek", "yeniden_log.txt")
    with open(gunluk, "a", encoding="utf-8") as g:
        for a in ADIMLAR:
            g.write(f"{datetime.datetime.now():%H:%M:%S} BAŞLA {' '.join(a)}\n")
            g.flush()
            r = subprocess.run([PY, *a], cwd=KOK, stdout=g, stderr=subprocess.STDOUT)
            g.write(f"{datetime.datetime.now():%H:%M:%S} BİTTİ {' '.join(a)} (çıkış {r.returncode})\n")
            g.flush()
            if r.returncode != 0:
                return r.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
