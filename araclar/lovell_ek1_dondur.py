"""28. dal Ek 1: ön ölçüm sonucunu (data/lovell/sonuc_ek1/on_olcum.json) ön kayda yazar ve commit eder — asıl sınamadan ÖNCE.
Eşik türetme kuralı ön kayıtta yazılı; bu betik yalnız sayıları aktarır. Bağlı: git.
"""
import json
import os
import subprocess

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
on = json.load(open(os.path.join(KOK, "data", "lovell", "sonuc_ek1", "on_olcum.json"), encoding="utf-8"))
u = on["uyarlama"]
metin = f"""
### Ek 1 ön ölçüm sonucu ve dondurulan eşikler (asıl sınamadan ÖNCE; otomatik; `data/lovell/sonuc_ek1/on_olcum.json`)

| Ölçü | Değer |
|---|---|
| Kanal (ilk dosya) | {u['n_kanal']} → {u['kanal_cikis']} (kat {u['kanal_kat']}) |
| d1–d20'de S/N ≥ 6 aday | {on['dunya_aday']} ({on['dunya_saat']:.2f} saat) |
| Saatte ≤ 1 yanlış alarm eşiği | **S/N {on['esik_snr']:.2f}** (eşik üstü {on['dunya_esik_ustu']}) |
| Geri bulunan | {on['bulunan']} / {on['n_darbe']} → r₀ = {on['r0']:.3f} (Wilson %95: {on['r0_wilson'][0]:.3f}–{on['r0_wilson'][1]:.3f}) |

Dondurulan: E2 r ≥ **{on['r0_wilson'][0]:.3f}**; E1 ve E3 yukarıdaki tanımlarla; eşik S/N {on['esik_snr']:.2f}.
"""
yol = os.path.join(KOK, "docs", "superpowers", "specs", "2026-11-12-lovell-dogrulama-design.md")
with open(yol, "a", encoding="utf-8") as f:
    f.write(metin)
subprocess.run(["git", "add", yol], cwd=KOK, check=True)
subprocess.run(["git", "commit", "-q", "-m", f"on-kayit(28 Ek 1): on olcum esikleri donduruldu (S/N {on['esik_snr']:.2f}, E2 r>={on['r0_wilson'][0]:.3f}) asil sinamadan once\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"],
               cwd=KOK, check=True)
print("donduruldu:", on["esik_snr"], on["r0_wilson"][0])
