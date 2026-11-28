"""Lovell katalog denetimi: filterbank başlığındaki tstart ile dosya adındaki başlangıç zamanını karşılaştırır.
Neden: hakem raporu A6 — tablo/liste arasındaki ~1 s kaymanın kaynağı. Tar arşivinden yalnız başlık baytları okunur
(dosya çıkarılmaz, orijinal değişmez). Çalıştırma: py -I araclar/lovell_tstart.py
"""
import os
import struct
import tarfile

TAR = "data/lovell/indirilen/R1_Lovell_files.tar"
# lovell_ag.md tablosu: (dosya öneki, liste zamanı s, tablodan dosya adıyla çevrilmiş zaman s)
SATIR = [("57611_38898", 56.145, 57.14), ("57625_19751_J0532+3305_000026", 4.232, 4.92),
         ("57625_19751_J0532+3305_000027", 26.484, 27.43), ("57758_12646", 22.698, 23.68),
         ("57763_82789", 7.833, 7.76), ("57762_12049", 57.075, 53.07)]


def baslik(b: bytes) -> dict:
    i = 0

    def s():
        nonlocal i
        n = struct.unpack("<i", b[i:i + 4])[0]
        i += 4
        v = b[i:i + n].decode("latin1")
        i += n
        return v

    h = {}
    assert s() == "HEADER_START"
    while (k := s()) != "HEADER_END":
        if k in ("tstart", "tsamp", "fch1", "foff", "src_raj", "src_dej", "az_start", "za_start"):
            h[k] = struct.unpack("<d", b[i:i + 8])[0]
            i += 8
        elif k in ("source_name", "rawdatafile"):
            h[k] = s()
        else:
            h[k] = struct.unpack("<i", b[i:i + 4])[0]
            i += 4
    return h


def main():
    t = tarfile.open(TAR)
    uyelr = {os.path.basename(m.name): m for m in t if m.name.endswith(".fil")}
    for onek, liste, tablo in SATIR:
        ad = next(a for a in uyelr if a.startswith(onek))
        h = baslik(t.extractfile(uyelr[ad]).read(4096))
        p = ad.split("_")
        adtan = int(p[0]) + (int(p[1]) + 60 * int(p[-1][:6])) / 86400
        kayma = (h["tstart"] - adtan) * 86400
        print(f"{ad}: tstart - ad = {kayma:.3f} s; tablo (tstart ile) = {tablo - kayma:.2f} s; "
              f"liste - tablo = {liste - (tablo - kayma):+.2f} s")


def dosya_sureleri(tar_yol: str) -> dict:
    """Arşivdeki düz .fil üyeleri → {ad: (başlık tstart MJD, süre s)}. Bağlantı üyeleri (boyut 0) atlanır: hakem raporu 4
    Ö1 — 57781_65987_…_000010.fil için kendine işaret eden sabit bağlantı gerçek dosyanın süresini eziyordu."""
    dosya = {}
    with tarfile.open(tar_yol) as t:
        for m in t:
            if not (m.isfile() and m.name.endswith(".fil")):
                continue
            b = t.extractfile(m).read(4096)
            h = baslik(b)
            hl = b.index(b"HEADER_END") + len("HEADER_END")
            n_ornek = (m.size - hl) // (h["nchans"] * h["nbits"] // 8)
            dosya[os.path.basename(m.name)] = (h["tstart"], n_ornek * h["tsamp"])
    return dosya


def tum_karsilastirma() -> list[dict]:
    """Hakem raporu 2 (§3): Rajwade ve ark. 2020 Tablo 2'nin 32 satırının hepsi. Her darbe, başlık tstart'ı ile süresi
    (dosya boyutundan) içine düşen dosyaya atanır; tablo zamanı = (MJD − tstart) · 86400 s; listede aynı dosyadaki en yakın
    girişle farkı. Tablo zamanları 1712 MHz'e göredir (dipnot); liste de aynı başvuruyu kullanır varsayılır."""
    import csv
    dosya = dosya_sureleri(TAR)
    liste = {}
    for satir in open(LISTE, encoding="utf-8"):
        if not satir.split():
            continue
        f, z = satir.split()[:2]
        liste.setdefault(f, []).append(float(z))
    out = []
    for r in csv.DictReader(open(TABLO, encoding="utf-8")):
        mjd = float(r["mjd_topo_1712"])
        ad = [f for f, (ts, d) in dosya.items() if 0 <= (mjd - ts) * 86400 <= d]
        if not ad:
            out.append({"id": int(r["id"]), "dosya": None})
            continue
        f = ad[0]
        tz = (mjd - dosya[f][0]) * 86400
        lz = liste.get(f, [])
        en = min(lz, key=lambda z: abs(z - tz)) if lz else None
        out.append({"id": int(r["id"]), "dosya": f, "tablo_s": round(tz, 3), "liste_s": en,
                    "fark_s": None if en is None else round(en - tz, 3)})
    return out


LISTE = "data/lovell/indirilen/R1_filelist.txt"
TABLO = "data/lovell/katalog_tablo/rajwade2020_tablo2.csv"


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "tum":
        import json
        o = tum_karsilastirma()
        for r in o:
            print(r)
        json.dump(o, open("data/lovell/katalog_tablo/karsilastirma.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    else:
        main()
