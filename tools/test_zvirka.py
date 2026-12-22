#!/usr/bin/env python3
"""Тести pages_zvirka.py на вигаданих файлах і локальному сервері 127.0.0.1: python3 -I test_zvirka.py. Автор: В'ячеслав Плескач, 22.12.2026."""
import functools, http.server, json, os, shutil, subprocess, sys, tempfile, threading, unittest
from pathlib import Path
Z = Path(__file__).resolve().with_name("pages_zvirka.py")


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


class T(unittest.TestCase):
    def setUp(s):
        td = tempfile.TemporaryDirectory(); s.addCleanup(td.cleanup); s.t = Path(td.name)
        for n, k in (("baza", 1), ("nova", 2)):
            d = s.t / n; (d / "ua").mkdir(parents=True); (d / "vpvs").mkdir(); (d / ".nojekyll").touch(); (d / "index.html").write_text(n)
            r = [{"id": "1", "o": "1дп"}, {"id": "2", "o": "ВП ВС", **({"pt": "по суті"} if k == 2 else {})}]
            (d / "ua/dani.json").write_text(json.dumps({"rishennia": r}, ensure_ascii=False), encoding="utf-8"); (d / "ua/dodatky.json").write_text(str(k)); (d / "vpvs/dajdzhest.json").write_text(str(k))
        (s.t / "nova/ua/perenapravlennia.json").write_text("{}")          # у базі цього файла немає — як на чинному сайті
        (s.t / "nova/tekst/ua").mkdir(parents=True); (s.t / "nova/tekst/ua/index.html").write_text("t"); (s.t / "nova/llms.txt").write_text("l")
        shutil.copytree(s.t / "baza", s.t / "www")
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(s.t / "www"))); threading.Thread(target=srv.serve_forever, daemon=True).start()
        s.addCleanup(srv.server_close); s.addCleanup(srv.shutdown); s.u = f"http://127.0.0.1:{srv.server_port}"; s.p = s.t / "p.json"
        k, m = s.go("pasport", "--baza", s.t / "baza", "--artefakt", s.t / "nova", "--out", s.p); s.assertEqual(k, 0, m); s.sha = m.strip()

    def go(s, *a):
        r = subprocess.run([sys.executable, "-I", str(Z), *map(str, a)], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
    def zh(s, stan, *a): return s.go("zhyva", "--pasport", s.p, "--stan", stan, "--url", s.u, *a)
    def tar(s, *a):
        subprocess.run(["tar", "-cf", str(s.t / "a.tar"), "-C", str(s.t / "nova"), "--exclude=.git", *a, "."], check=True); return s.go("paket", "--tar", s.t / "a.tar", "--pasport", s.p, "--sha", s.sha)
    def stop(s, r, x): s.assertEqual(r[0], 2, r[1]); s.assertIn(x, r[1])
    def vykl(s): shutil.copytree(s.t / "nova", s.t / "www", dirs_exist_ok=True)

    def test_01_baza_z_vidsutnim_failom(s): r = s.zh("baza"); s.assertEqual(r[0], 0, r[1]); s.assertIn("відсутніх 3", r[1])
    def test_02_z_iavyvsia_fail(s): (s.t / "www/ua/perenapravlennia.json").write_text("{}"); s.stop(s.zh("baza"), "perenapravlennia")
    def test_03_baza_zminylasia_za_chas_ochikuvannia(s): (s.t / "www/ua/dani.json").write_text("{}"); s.stop(s.zh("baza"), "dani.json")
    def test_04_znyk_fail(s): (s.t / "www/ua/dodatky.json").unlink(); s.stop(s.zh("baza"), "dodatky")
    def test_05_nova_ne_rozghornulas(s): s.stop(s.zh("nova", "--sprob", 2, "--pauza", 0.1), "≠ nova")
    def test_06_nova_rozghornulas(s): s.vykl(); s.assertEqual(s.zh("nova")[0], 0); s.stop(s.zh("baza"), "≠ baza")
    def test_07_server_nedostupnyi(s): s.stop(s.go("zhyva", "--pasport", s.p, "--stan", "baza", "--url", "http://127.0.0.1:9"), "СТОП")
    def test_08_paket(s): r = s.tar(); s.assertEqual(r[0], 0, r[1])
    def test_09_paket_bez_prykhovanykh(s): s.stop(s.tar("--exclude=.[^/]*"), "пакет відрізняється")       # поведінка upload-pages-artifact v4
    def test_10_paket_zmineno(s): (s.t / "nova/index.html").write_text("x"); s.stop(s.tar(), "пакет відрізняється")
    def test_11_paket_z_posylanniam(s): os.symlink("/etc/passwd", s.t / "nova/z"); s.stop(s.tar(), "посилання")
    def test_12_pidminenyi_pasport(s): s.p.write_text(s.p.read_text() + " "); s.stop(s.tar(), "паспорт не той")
    def test_13_sumisnist(s):
        import hashlib
        h = hashlib.sha256((s.t / "nova/ua/dani.json").read_bytes()).hexdigest(); f = lambda *a: s.go("sumisnist", "--teka", s.t / "nova", *a)
        s.assertEqual(f()[0], 0); s.assertEqual(f("--ochik", f"{h}:2:2", "--vymahaty")[0], 0); s.stop(f("--ochik", f"{h}:2:9"), "очікував")
        s.stop(f("--vymahaty"), "власник має задати"); s.stop(f("--ochik", "0" * 64 + ":2:2", "--vymahaty"), "саме цього зрізу")
        s.assertEqual(f("--ochik", "0" * 64 + ":9:9")[0], 0); s.stop(f("--ochik", "2509:2495"), "записано не як")   # числа попереднього зрізу наступних не стримують
    def test_14_novyi_kod_stari_dani(s): s.stop(s.go("sumisnist", "--teka", s.t / "baza"), "постанов без типу 1")
    def test_15_dani_novi_storinka_stara(s): s.vykl(); shutil.copy(s.t / "baza/index.html", s.t / "www/index.html"); s.stop(s.zh("nova"), "['index.html']")
    def test_16_pokhidna_storinka_stara(s): s.vykl(); (s.t / "www/tekst/ua/index.html").write_text("0"); s.stop(s.zh("nova"), "tekst/ua/index.html")
    def test_17_paket_bez_storinky(s): (s.t / "nova/tekst/ua/index.html").unlink(); s.stop(s.go("pasport", "--baza", s.t / "baza", "--artefakt", s.t / "nova", "--out", s.t / "p2.json"), "немає сторінки")


if __name__ == "__main__":
    unittest.main()
