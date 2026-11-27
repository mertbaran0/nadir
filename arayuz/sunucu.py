"""Yerel arayüz sunucusu (yol haritası 8): yalnız standart kitaplık (http.server). Sayfa: arayuz/index.html.
Uç noktalar: /api/ozet, /api/frb?gun=&katalog_disi=&sirala=, /api/resim?i=, /api/tani?gun=&t=, /api/genel?gun= (tüm kayıt),
/api/kayitli?gun=&t= (canlı adayın ağ puanı + tanısı), /api/canli?gun=&bas=&adet=&dunya= (SSE; dunya verilirse sıfır dünya
kopyası da), /api/parcacik (çekirdeği CANLI çalıştırır).
Keşif stüdyosu (27. dal): /studyo; /api/studyo/kaynaklar, /api/studyo/tani?k=, /api/studyo/akis?k=&<parametreler> (SSE),
POST /api/studyo/yukle?ad= (gövde = dosya), POST /api/studyo/aciklama {k, aday}. Bağlı: arayuz.studyo.
Yalnız bu bilgisayardan (127.0.0.1) erişilir. Kullanım: python arayuz/sunucu.py [port]. Bağlı: arayuz.veri.
"""
from __future__ import annotations

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from arayuz import veri

SAYFA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
STUDYO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studyo.html")
MOTOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "motor.html")


class Isleyici(BaseHTTPRequestHandler):
    def _gonder(self, kod: int, govde: bytes, tur: str) -> None:
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(govde)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(govde)

    def _json(self, nesne) -> None:
        self._gonder(200, json.dumps(nesne, ensure_ascii=False, default=float).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            if u.path in ("/", "/motor"):          # 31. dal: ana sayfa deney motoru
                with open(MOTOR, "rb") as f:
                    self._gonder(200, f.read(), "text/html; charset=utf-8")
            elif u.path == "/api/motor/tani":
                from arayuz import motor, studyo
                yol = studyo.yol_coz(q["k"])
                t = motor.tani(yol, zorla=q.get("tur") or None)
                self._json({**t, "kataloglar": motor.kataloglar(t, yol)})
            elif u.path == "/api/motor/akis":
                self._motor_akis(q)
            elif u.path == "/api/motor/indir":
                from arayuz import motor
                self.send_response(200)
                govde = motor.zip_kosu(q["kosu"])
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="bulgular_{q["kosu"]}.zip"')
                self.send_header("Content-Length", str(len(govde)))
                self.end_headers()
                self.wfile.write(govde)
            elif u.path == "/api/motor/goruntu":
                from arayuz import motor
                klasor = motor._kosu_klasoru(q["kosu"])
                ad = os.path.basename(q["ad"])
                with open(os.path.join(klasor, "bulgular", ad), "rb") as f:
                    self._gonder(200, f.read(), "image/png")
            elif u.path in ("/eski", "/index.html"):
                with open(SAYFA, "rb") as f:
                    self._gonder(200, f.read(), "text/html; charset=utf-8")
            elif u.path in ("/studyo", "/studyo.html"):
                with open(STUDYO, "rb") as f:
                    self._gonder(200, f.read(), "text/html; charset=utf-8")
            elif u.path == "/api/studyo/kaynaklar":
                from arayuz import studyo
                self._json(studyo.kaynaklar())
            elif u.path == "/api/studyo/tani":
                from arayuz import studyo
                self._json(studyo.veri_tani(studyo.yol_coz(q["k"])))
            elif u.path == "/api/studyo/akis":
                self._studyo_akis(q)
            elif u.path == "/api/ozet":
                self._json(veri.ozet())
            elif u.path == "/api/frb":
                self._json(veri.suz(veri.frb_tablosu(), gun=q.get("gun") or None,
                                    sadece_katalog_disi=q.get("katalog_disi") == "1", sirala=q.get("sirala", "t_s")))
            elif u.path == "/api/resim":
                self._gonder(200, veri.aday_resmi(int(q["i"])), "image/png")
            elif u.path == "/api/canli":
                self._canli(q)
            elif u.path == "/api/tani":
                self._json(veri.tani(q["gun"], float(q["t"])))
            elif u.path == "/api/genel":
                self._json(veri.genel_bakis(q.get("gun", "57645")))
            elif u.path == "/api/kayitli":
                self._json(veri.kayitli_aday(q["gun"], float(q["t"]), dm=float(q["dm"]) if q.get("dm") else None))
            elif u.path == "/api/parcacik":
                self._json(veri.parcacik_calistir())
            else:
                self._gonder(404, b"yok", "text/plain; charset=utf-8")
        except Exception as e:  # hata sayfada görünsün, sunucu düşmesin
            self._gonder(500, f"{type(e).__name__}: {e}".encode("utf-8"), "text/plain; charset=utf-8")

    def do_POST(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        try:
            from arayuz import studyo
            n = int(self.headers.get("Content-Length", "0"))
            if u.path == "/api/studyo/yukle":
                kimlik = studyo.yukle(q.get("ad", "dosya"), self.rfile, n)
                self._json({"kimlik": kimlik, "tani": studyo.veri_tani(studyo.yol_coz(kimlik))})
            elif u.path == "/api/motor/test":
                if n > 1_000_000:
                    raise ValueError("request too large")
                from arayuz import motor
                g = json.loads(self.rfile.read(n).decode("utf-8"))
                self._json(motor.ek_test(studyo.yol_coz(g["k"]), g["tur"], g["aday"], g["test"]))
            elif u.path == "/api/studyo/aciklama":
                if n > 1_000_000:
                    raise ValueError("request too large")
                g = json.loads(self.rfile.read(n).decode("utf-8"))
                self._json(studyo.aciklama(studyo.yol_coz(g["k"]), g["aday"]))
            else:
                self._gonder(404, b"yok", "text/plain; charset=utf-8")
        except Exception as e:
            self._gonder(400 if isinstance(e, ValueError) else 500, f"{type(e).__name__}: {e}".encode("utf-8"),
                         "text/plain; charset=utf-8")

    def _motor_akis(self, q: dict) -> None:
        """Deney motoru koşusu (SSE): basla → aşamalar → parça / eşleşme / metrik → bitti."""
        from arayuz import canli, motor, studyo
        yol = studyo.yol_coz(q.pop("k"))
        tur, katalog = q.pop("tur"), q.pop("katalog", "yok")
        p = motor.param(tur, q)
        kosu = motor.yeni_kosu()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(canli.sse("parametre", p))
            for olay, v in motor.akis(yol, tur, katalog, p, kosu):
                self.wfile.write(canli.sse(olay, v))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
        except Exception as e:
            try:
                self.wfile.write(canli.sse("hata", {"metin": f"{type(e).__name__}: {e}"}))
                self.wfile.flush()
            except OSError:
                pass

    def _studyo_akis(self, q: dict) -> None:
        """Stüdyo taraması (SSE): veri tanıma → katalog → aşamalar → pencereler → bitti."""
        from arayuz import canli, studyo
        yol = studyo.yol_coz(q.pop("k"))
        tur = studyo.veri_tani(yol)["tur"]
        p = studyo.param_dogrula(tur, q)
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(canli.sse("parametre", p))
            for olay, veri_ in studyo.akis(yol, p):
                self.wfile.write(canli.sse(olay, veri_))
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass
        except Exception as e:   # akış ortasında hata: istemciye bildir
            try:
                self.wfile.write(canli.sse("hata", {"metin": f"{type(e).__name__}: {e}"}))
                self.wfile.flush()
            except OSError:
                pass

    def _canli(self, q: dict) -> None:
        """SSE akışı: seçilen günün dosyasında, başlangıç saniyesinden itibaren 'adet' parça; her parça işlenince yollanır."""
        from arayuz import canli
        from gercek.dunya_deney import _yollar
        from gercek.katalog import katalog_oku
        from moduller.rf.okuyucu import FilDosyasi
        gun = q.get("gun", "57645")
        d = FilDosyasi(_yollar()[gun])
        parca_s = 12207 * d.geometri.tsamp_s * 8
        i0 = int(float(q.get("bas", "0")) // parca_s)
        adet = max(1, min(int(q.get("adet", "10")), 60))
        dunya = int(q["dunya"]) if q.get("dunya") else None
        if dunya is not None:
            from gercek.dunya import SIRALAR
            if not 1 <= dunya <= len(SIRALAR):
                raise ValueError(f"world id must be 1–{len(SIRALAR)}: {dunya}")
        kat = [k for k in katalog_oku() if k.gun == gun]
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        pk = None
        if q.get("puan", "1") == "1":   # öğrenen puanlayıcı: bu günü sınayan kat (öbür günde eğitildi), dondurulmuş eşik
            from gercek.ogrenen_puanlayici import canli_puanlayici
            pk = canli_puanlayici(gun)
        bilgi = None if pk is None else {"model": pk["model"], "esik": pk["esik"], "egitim_gunu": pk["egitim_gunu"],
                                         "asimetrik": pk.get("asimetrik", False)}
        self.wfile.write(canli.sse("basla", {"gun": gun, "adet": adet, "sure_s": d.sure_s, "parca_s": parca_s, "dunya": dunya,
                                             "puanlayici": bilgi}))
        self.wfile.flush()
        try:
            for i in range(i0, min(i0 + adet, int(d.sure_s // parca_s) + 1)):
                s = canli.parca_isle(d, i, puanlayici=pk)
                s["katalog"] = [{"t_s": round(k.t_s, 3), "snr": k.snr, "x": round((k.t_s - s["t0"]) / (s["t1"] - s["t0"]), 4),
                                 "bulundu": any(abs(a["t_s"] - k.t_s) <= 0.05 for a in s["adaylar"])}
                                for k in kat if s["t0"] <= k.t_s < s["t1"]]
                if dunya is not None:   # aynı parçanın sıfır dünya kopyası: dispers darbe toplanamaz, parazit kalır
                    z = canli.parca_isle(d, i, dunya=dunya, puanlayici=pk)
                    s["sifir"] = {k: z[k] for k in ("ham_png", "temiz_png", "bilesen_png", "dmt_png", "adaylar", "korunum_hata", "kip", "dunya", "puanlayici")}
                self.wfile.write(canli.sse("parca", s))
                self.wfile.flush()
            self.wfile.write(canli.sse("bitti", {}))
            self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass   # kullanıcı durdurdu

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    # Windows'ta SO_REUSEADDR iki sunucunun aynı porta bağlanmasına izin verir (eski sürüm cevap verir); kapat.
    ThreadingHTTPServer.allow_reuse_address = False

    class Sunucu(ThreadingHTTPServer):
        def handle_error(self, request, client_address):
            # tarayıcı isteği yarıda kesince (sayfa yenileme/kapama) Windows 10053/10054 verir: zararsız, ekrana basma
            e = sys.exc_info()[1]
            if isinstance(e, (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)):
                return
            super().handle_error(request, client_address)

    try:
        sunucu = Sunucu(("127.0.0.1", port), Isleyici)
    except OSError:
        print(f"ERROR: port {port} is in use. Probably an old server is still running: stop it with Ctrl+C in that terminal "
              f"or give another port: python arayuz/sunucu.py {port + 1}", flush=True)
        raise SystemExit(1)
    print(f"NADIR Discovery Engine: http://127.0.0.1:{port}", flush=True)
    sunucu.serve_forever()
