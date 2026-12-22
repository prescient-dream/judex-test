#!/usr/bin/env python3
"""Локальний емулятор GitHub для pages.yml.proiekt: виконує СПРАВЖНІ кроки run цього файла по черзі, з умовами if, needs, outputs,
артефактами, Releases (підроблений gh) і «живим» сайтом на 127.0.0.1. Дії uses замінено моделями (upload-pages-artifact — той самий tar, що в v5).
Мережі GitHub, push і секретів немає. Автор: В'ячеслав Плескач, 22.12.2026; для редакції 6 (облік розгортань, реєстр відновлень).
  python3 -I emuliator.py <pages.yml> <хаб: клон з vypusk-1 і main> <sdi-tools> <кандидат: клон> <SHA кандидата> <SHA чинного main> <тека джерел> <нова робоча тека>"""
import functools, http.server, json, os, re, shutil, subprocess, sys, threading, time
from pathlib import Path
import yaml
YML, HUB, SDI, KAND, KSHA, MAIN, DZ, T = [Path(x).resolve() if i in (0, 1, 2, 3, 6, 7) else x for i, x in enumerate(sys.argv[1:9])]
T.mkdir(); W = yaml.safe_load(YML.read_text(encoding="utf-8")); (T / "bin").mkdir(); (T / "releases").mkdir()
rev = lambda r: subprocess.run(["git", "-C", str(r), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
VARS = {"KHAB_REV": rev(HUB), "SDI_REV": rev(SDI)}
(T / "stan").mkdir(); ST = T / "stan"
def zap(n, x): (ST / n).write_text(json.dumps(x))
def cht(n): return json.loads((ST / n).read_text())
LEG = [{"id": 1, "sha": "1" * 40, "statuses": [{"state": "error", "environment_url": ""}]}, {"id": 2, "sha": MAIN, "statuses": [{"state": "success", "environment_url": "URL"}, {"state": "in_progress", "environment_url": ""}]}]   # перша збірка скасована — як на judex-test
zap("deploy.json", LEG); zap("pages.json", {"build_type": "legacy", "html_url": "URL"}); 
OK_ENV = {"protection_rules": [{"type": "required_reviewers", "reviewers": [{"type": "User"}]}]}
zap("env.json", {"github-pages": OK_ENV, "persha-baza": OK_ENV})
(T / "bin/gh").write_text(f'''#!/usr/bin/env python3
import json,os,shutil,sys,time
from pathlib import Path
R=Path({str(T / "releases")!r}); S=Path({str(ST)!r}); a=sys.argv[1:]; assert os.environ.get("GH_TOKEN") and os.environ.get("GH_REPO"),a
def opt(n): return [a[i+1] for i,x in enumerate(a) if x==n]
def j(n): return json.loads((S/n).read_text())
def nema(): sys.exit("gh: Not Found (HTTP 404)")
if a[0]=="api":
    p=a[-1]; sl="--slurp" in a; assert p.startswith("repos/em/em/"),p; p=p[12:].split("?")[0].split("/")
    if p==["releases"]: x=[json.loads((d/".meta").read_text()) for d in sorted(R.iterdir(),reverse=True)]
    elif p==["deployments"]: x=[{{"id":d["id"],"sha":d["sha"]}} for d in j("deploy.json")]
    elif p[0]=="deployments": x=[d["statuses"] for d in j("deploy.json") if d["id"]==int(p[1])][0]
    elif p[0]=="environments": x=j("env.json").get(p[1]) or nema()
    elif p==["pages"]: x=j("pages.json") or nema()
    else: nema()
    print(json.dumps([x[i:i+2] for i in range(0,len(x),2)] or [[]] if sl else x)); sys.exit()
assert a[0]=="release"
if a[1]=="create":
    if (S/"vidmova_release").exists(): sys.exit("HTTP 500")
    d=R/a[2]
    if d.exists(): sys.exit("release already exists")
    d.mkdir(); [shutil.copy(x,d) for x in a[3:] if os.path.isfile(x)]; n=int(time.time()*1000)
    (d/".meta").write_text(json.dumps({{"id":n,"tag_name":a[2],"draft":False,"published_at":"2026-12-22T00:00:00Z","body":opt("--notes")[0],"name":opt("--title")[0],"author":{{"login":"github-actions[bot]"}}}}))
elif a[1]=="download":
    d=R/a[2]
    if not d.exists(): sys.exit("release not found")
    if opt("-O"): sys.stdout.write((d/opt("-p")[0]).read_text(encoding="utf-8")); sys.exit()
    o=Path(opt("-D")[0]); o.mkdir(exist_ok=True); [shutil.copy(d/x,o) for x in opt("-p")]
''')
(T / "bin/gh").chmod(0o755)


class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
def server(d):
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=str(d))); threading.Thread(target=s.serve_forever, daemon=True).start(); return f"http://127.0.0.1:{s.server_port}"
WWW = T / "www"; WWW.mkdir(); p = subprocess.run(f"git -C '{KAND}' archive {MAIN} | tar -x -C '{WWW}'", shell=True, check=True); shutil.rmtree(WWW / ".github"); (WWW / ".gitignore").unlink(missing_ok=True)
POCH = T / "www0"; shutil.copytree(WWW, POCH); URL, DU = server(WWW), server(DZ)
x = cht("pages.json"); x["html_url"] = URL + "/"; zap("pages.json", x)
SECRETS = {"DZHERELA": json.dumps({k: f"{DU}/{k}.json" for k in ("k", "d", "vs", "vk", "vc", "cj")}), "DZHERELA_TOKEN": ""}
nomer = [1000]; ZM = {}


def pidst(s, ctx):
    def f(m):
        k = m[1].strip()
        if k not in ctx: raise KeyError(k)
        return str(ctx[k])
    return re.sub(r"\$\{\{(.*?)\}\}", f, str(s))


def umova(c, ctx):
    if not c: return True
    e = re.sub(r"\b(github\.event_name|inputs\.\w+)\b", lambda m: repr(ctx.get(m[1], "")), c).replace("&&", " and ").replace("||", " or ")
    return bool(eval(e, {"__builtins__": {}}))


def zapusk(dija="", sha="", tag="", podija=None, mizh=None, deploy=None, pislia_zavdannia=None, vidkhyleno=False, sproba="1"):
    """mizh() — зміна світу, поки чекаємо затвердження; deploy — режим deploy-pages: None | 'vidmova' | 'chastkovo'."""
    nomer[0] += 1; run = T / f"run{nomer[0]}"; run.mkdir(); art = run / "_art"; art.mkdir(); ksha = KSHA
    ctx = {"github.event_name": podija or ("workflow_dispatch" if dija else "push"), "inputs.dija": dija, "inputs.sha": sha, "inputs.tag": tag, "github.token": "x",
           "github.repository": "em/em", **{f"vars.{k}": v for k, v in VARS.items()}, **{f"secrets.{k}": v for k, v in SECRETS.items()}, "steps.d.outputs.page_url": URL + "/", "github.run_id": nomer[0], **{"vars." + k: "" for k in ("VIDNOVLENNIA", "PISLIA_VIDKATU", "OCHIKUVANI")}, **{"vars." + k: v for k, v in ZM.items()}, "steps.b.outputs.persha": "", "steps.v.outputs.revizia": ""}
    stan, zhurnal = {}, []
    for jn, j in W["jobs"].items():
        nd = j.get("needs", []); nd = [nd] if isinstance(nd, str) else nd
        if any(stan.get(x) != "ok" for x in nd) or not umova(j.get("if"), ctx): stan[jn] = "пропущено"; continue
        if j.get("environment") and mizh: mizh()                                  # змінні — ті, що були під час створення запуску
        if vidkhyleno and j.get("environment"): stan[jn] = "відхилено"; continue
        d = run / jn; d.mkdir(); stan[jn] = "ok"
        for st in j["steps"]:
            if not umova(st.get("if"), ctx): continue
            nazva = st.get("name") or st.get("uses") or st.get("id") or st["run"].strip().splitlines()[1 if "set -e" in st["run"] else 0][:60]
            try:
                if "uses" in st:
                    u, w = st["uses"].split("@")[0], {k: pidst(v, ctx) for k, v in (st.get("with") or {}).items()}
                    if u == "actions/checkout":
                        src, ref = (SDI, w["ref"]) if "sdi-tools" in w.get("repository", "") else (HUB, w["ref"]) if w.get("ref") == VARS["KHAB_REV"] else (KAND, w.get("ref") or ksha)
                        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(src), str(d / w["path"])], check=True); subprocess.run(["git", "-C", str(d / w["path"]), "checkout", "-q", "--detach", ref], check=True, capture_output=True)
                    elif u == "actions/setup-python": pass
                    elif u == "actions/upload-pages-artifact":
                        (art / "github-pages").mkdir(); subprocess.run(["tar", "--dereference", "--hard-dereference", "--directory", str(d / w["path"]), "-cf", str(art / "github-pages/artifact.tar"), "--exclude=.git", "--exclude=.github"] + ([] if w.get("include-hidden-files", "false").lower() == "true" else ["--exclude=.[^/]*"]) + ["."], check=True)
                    elif u == "actions/upload-artifact": (art / w["name"]).mkdir(); shutil.copy(d / w["path"], art / w["name"])
                    elif u == "actions/download-artifact": shutil.copytree(art / w["name"], d / w["path"], dirs_exist_ok=True)
                    elif u == "actions/deploy-pages":
                        if deploy == "vidmova": raise RuntimeError("deploy-pages: відмова")
                        nov = run / "_site"; nov.mkdir(); subprocess.run(["tar", "-xf", str(art / "github-pages/artifact.tar"), "-C", str(nov)], check=True)
                        if deploy == "chastkovo": (WWW / "ua/dodatky.json").write_bytes(b"{\"chastyna\": 1}")
                        elif deploy == "stara_storinka": b = (WWW / "index.html").read_bytes(); postavyty(nov); (WWW / "index.html").write_bytes(b)
                        else: postavyty(nov)
                    else: raise RuntimeError("невідома дія " + u)
                else:
                    out = run / "_out"; out.write_text("")
                    env = {"PATH": f"{T / 'bin'}:{os.path.dirname(sys.executable)}:/usr/bin:/bin", "HOME": str(run), "GITHUB_SHA": ksha, "GITHUB_RUN_ID": str(nomer[0]), "GITHUB_RUN_ATTEMPT": sproba, "GITHUB_REPOSITORY": "em/em", "GITHUB_STEP_SUMMARY": str(T / "stan/pidsumok.md"), "GITHUB_OUTPUT": str(out), "LANG": "C.UTF-8",
                           "EM_KAND": str(KAND), "EM_KOMIT_CHAS": "1766000000", **{k: pidst(v, ctx) for k, v in (W.get("env") or {}).items()}, **{k: pidst(v, ctx) for k, v in (st.get("env") or {}).items()}, "URL": URL, "TSIL": "em/em"}
                    r = subprocess.run(["bash", "-e", "-c", pidst(st["run"], ctx).replace("--sprob 20 --pauza 30", "--sprob 2 --pauza 0.2")], cwd=d, env=env, capture_output=True, text=True)
                    for l in out.read_text().splitlines(): k, v = l.split("=", 1); ctx[f"steps.{st.get('id')}.outputs.{k}"] = v
                    if r.returncode: raise RuntimeError(((r.stdout.strip().splitlines() or [""])[-1] + " " + (r.stderr.strip().splitlines() or [""])[-1]).strip() or f"код {r.returncode}")
            except Exception as e:
                stan[jn] = "СТОП"; zhurnal.append(f"{jn} / {nazva}: {str(e)[:230]}"); break
        if isinstance(j.get("environment"), dict):
            zap("deploy.json", cht("deploy.json") + [{"id": nomer[0], "sha": KSHA, "statuses": [{"state": "success" if stan[jn] == "ok" else "failure", "environment_url": pidst(j["environment"]["url"], ctx)}]}])
        for k, v in (j.get("outputs") or {}).items(): ctx[f"needs.{jn}.outputs.{k}"] = pidst(v, ctx) if stan[jn] == "ok" else ""
        if pislia_zavdannia: pislia_zavdannia(jn, run)
        shutil.rmtree(d, ignore_errors=True)
    for x in ("_art", "_site"): shutil.rmtree(run / x, ignore_errors=True)
    return stan, zhurnal


def postavyty(nov):
    for x in WWW.iterdir(): shutil.rmtree(x) if x.is_dir() else x.unlink()
    for x in nov.iterdir(): shutil.move(str(x), WWW / x.name)


def skydannia(rel=True):
    shutil.rmtree(T / "tmp0", ignore_errors=True); shutil.copytree(POCH, T / "tmp0"); postavyty(T / "tmp0")
    if rel: [shutil.rmtree(x) for x in (T / "releases").iterdir()]


import hashlib
def vidb(): return hashlib.sha256(b"".join(hashlib.sha256((WWW / f).read_bytes() if (WWW / f).exists() else b"-").digest() for f in ("ua/dani.json", "ua/perenapravlennia.json", "ua/dodatky.json", "vpvs/dajdzhest.json", "index.html"))).hexdigest()[:12]
def tegy(): return sorted(x.name for x in (T / "releases").iterdir())
rez = []
def zapys(n, opys, ok, st, zh): rez.append(ok); print(f"{'OK     ' if ok else 'ПОМИЛКА'} {n} {opys}: {st} {'| ' + zh[-1] if zh else ''}", flush=True)



def osnova(st): return {k: v for k, v in st.items() if k != "persha_baza"}
VSE = {"perevirka": "ok", "rozghortannia": "ok", "zberezhennia": "ok"}; NEP = {"perevirka": "СТОП", "rozghortannia": "пропущено", "zberezhennia": "пропущено"}
def t(n, opys, umova_, st, zh, fraza=""): zapys(n, opys, umova_ and (not fraza or (zh and fraza in zh[-1])), st, zh)
def riadok(**k):
    z = json.loads((ST / "pidsumok.md").read_text().split("```")[-2]); z["pidstava"] = "емулятор"; z.update(k); return z
def dodaty(z): ZM["VIDNOVLENNIA"] = "\n".join([x for x in ZM.get("VIDNOVLENNIA", "").split("\n") if x and json.loads(x)["tag"] != z["tag"]] + [json.dumps(z, ensure_ascii=False)])
def ostannii(typ): return sorted(x for x in tegy() if x.startswith(typ))[-1]
def zipsuvaty(): (WWW / "ua/dodatky.json").write_bytes(b'{"chuzhe": 1}')
v0 = vidb(); n = 0
def N():
    global n; n += 1; return n
P = cht("pages.json")
# --- ціль і база
s, z = zapusk(); t(N(), "Pages ще публікує з гілки — випуск зупинено", osnova(s) == NEP, s, z, "публікує з гілки")
s, z = zapusk("persha_baza", sha="main"); t(N(), "persha_baza з неповним SHA", s["persha_baza"] == "СТОП" and not tegy(), s, z)
zap("env.json", {"github-pages": OK_ENV, "persha-baza": {"protection_rules": []}}); s, z = zapusk("persha_baza", sha=MAIN); t(N(), "persha_baza без обов'язкового затвердження", s["persha_baza"] == "СТОП", s, z, "немає обов'язкового затвердження"); zap("env.json", {"github-pages": OK_ENV, "persha-baza": OK_ENV})
zap("deploy.json", LEG[:1] + [{**LEG[1], "sha": "0" * 40}]); s, z = zapusk("persha_baza", sha=MAIN); t(N(), "persha_baza: Pages опублікував іншу ревізію", s["persha_baza"] == "СТОП", s, z, "іншу ревізію"); zap("deploy.json", LEG[:1]); s, z = zapusk("persha_baza", sha=MAIN); t(N(), "persha_baza: успішного розгортання ще не було", s["persha_baza"] == "СТОП", s, z, "іншу ревізію"); zap("deploy.json", LEG)
b = (WWW / "index.html").read_bytes(); (WWW / "index.html").write_bytes(b + b" "); s, z = zapusk("persha_baza", sha=MAIN); t(N(), "persha_baza: JSON ті самі, сторінка інша", s["persha_baza"] == "СТОП", s, z, "index.html"); (WWW / "index.html").write_bytes(b)
s, z = zapusk("persha_baza", vidkhyleno=True, sha=MAIN); t(N(), "persha_baza: власник відхилив", not tegy(), s, z)
s, z = zapusk("persha_baza", sha=MAIN); t(N(), "persha_baza прийнято", s["persha_baza"] == "ok" and len(tegy()) == 1 and vidb() == v0, s, z); B0 = riadok(); b0 = B0["tag"]
s, z = zapusk("persha_baza", sha=MAIN); t(N(), "persha_baza вдруге — заборонено", s["persha_baza"] == "СТОП" and len(tegy()) == 1, s, z, "повторна ініціалізація")
zap("pages.json", {**P, "build_type": "workflow"})
s, z = zapusk(); t(N(), "база є, але власник не вніс її до реєстру", osnova(s) == NEP, s, z, "немає в реєстрі")
dodaty({**B0, "pasport": "0" * 64}); s, z = zapusk(); t(N(), "база: SHA паспорта в реєстрі інший", osnova(s) == NEP, s, z, "паспорт не той"); dodaty(B0)
# --- перший випуск
s, z = zapusk(); t(N(), "перший випуск без очікуваних чисел власника", osnova(s) == NEP, s, z, "очікувані числа")
kd = subprocess.run(["git", "-C", str(KAND), "show", f"{KSHA}:ua/dani.json"], capture_output=True, check=True).stdout; r_ = json.loads(kd)["rishennia"]
hh = hashlib.sha256(kd).hexdigest(); A_, L_ = len(r_), sum(x["o"] != "ВП ВС" or x.get("pt") == "по суті" for x in r_)
ZM["OCHIKUVANI"] = f"{hh}:{A_}:{L_ + 1}"; s, z = zapusk(); t(N(), "перший випуск: лічильник не той, що очікував власник", osnova(s) == NEP, s, z, "власник очікував"); ZM["OCHIKUVANI"] = f"{hh}:{A_}:{L_}"
s, z = zapusk(mizh=zipsuvaty); t(N(), "сайт змінився, поки чекали затвердження", s["rozghortannia"] == "СТОП", s, z, "живий сайт ≠ baza"); skydannia(False)
s, z = zapusk(vidkhyleno=True); t(N(), "власник відхилив випуск", vidb() == v0 and len(tegy()) == 1, s, z)
s, z = zapusk(deploy="vidmova"); t(N(), "відмова deploy-pages", s["rozghortannia"] == "СТОП" and vidb() == v0 and len(tegy()) == 1, s, z)
def pidm(jn, run):
    if jn == "perevirka":
        a = run / "_art/github-pages/artifact.tar"; d = run / "_x"; d.mkdir(); (d / "zaive.html").write_text("x"); subprocess.run(["tar", "-rf", str(a), "-C", str(d), "zaive.html"], check=True)
s, z = zapusk(pislia_zavdannia=pidm); t(N(), "пакет змінено між завданнями", s["rozghortannia"] == "СТОП" and vidb() == v0, s, z, "відрізняється від перевіреного")
s, z = zapusk(deploy="stara_storinka"); t(N(), "дані нові, а сторінка попередня — випуск не зараховано", s["rozghortannia"] == "СТОП" and len(tegy()) == 1, s, z, "index.html"); skydannia(False)
s, z = zapusk(); v1 = vidb(); t(N(), "перший випуск", osnova(s) == VSE and v1 != v0 and len(tegy()) == 2 and (WWW / ".nojekyll").exists(), s, z); V1 = riadok()
s, z = zapusk(podija="schedule"); t(N(), "плановий випуск від підтвердженої бази", osnova(s) == VSE and vidb() == v1, s, z); V2 = riadok()
# --- Release не збережено
(ST / "vidmova_release").write_text(""); s, z = zapusk(podija="schedule"); t(N(), "розгорнуто, а Release не збережено", s["rozghortannia"] == "ok" and s["zberezhennia"] == "СТОП", s, z); (ST / "vidmova_release").unlink()
s, z = zapusk(podija="schedule"); t(N(), "після цього планові випуски зупинено", osnova(s) == NEP, s, z, "Release немає")
d_ = cht("deploy.json"); pr = d_[-1] if d_[-1]["statuses"][0]["state"] == "success" else [x for x in d_ if x["statuses"][0]["state"] == "success"][-1]
src = T / "releases" / V2["tag"]; dst = T / "releases" / f"vypusk-{pr['id']}-2"; shutil.copytree(src, dst); m_ = json.loads((dst / ".meta").read_text()); m_.update(tag_name=dst.name, id=m_["id"] + 1); (dst / ".meta").write_text(json.dumps(m_))
s, z = zapusk(podija="schedule"); t(N(), "Release дописано спробою 2 того самого запуску — випуски знову йдуть", osnova(s) == VSE, s, z)
# --- відкат
s, z = zapusk("vidkat", tag="../x"); t(N(), "відкат: хибний тег", s["perevirka"] == "СТОП", s, z)
s, z = zapusk("vidkat", tag=V1["tag"]); t(N(), "відкат: випуску немає в реєстрі", s["perevirka"] == "СТОП", s, z, "немає в реєстрі")
dodaty({**V1, "status": "vidklykano"}); s, z = zapusk("vidkat", tag=V1["tag"]); t(N(), "відкат: випуск відкликано", s["perevirka"] == "СТОП", s, z, "відкликано"); dodaty(V1)
r = T / "releases" / V1["tag"]; zb = {x: (r / x).read_bytes() for x in ("sajt.tar.gz", "pasport.json")}; [shutil.copy(T / "releases" / b0 / x, r / x) for x in zb]
s, z = zapusk("vidkat", tag=V1["tag"]); t(N(), "відкат: архів і паспорт підмінено разом", s["perevirka"] == "СТОП", s, z, "паспорт не той"); [(r / x).write_bytes(y) for x, y in zb.items()]
(r / "sajt.tar.gz").write_bytes(zb["sajt.tar.gz"][:-200]); s, z = zapusk("vidkat", tag=V1["tag"]); t(N(), "відкат: архів пошкоджено", s["perevirka"] == "СТОП", s, z); (r / "sajt.tar.gz").write_bytes(zb["sajt.tar.gz"])
def nazva(tag, x):
    f = T / "releases" / tag / ".meta"; m = json.loads(f.read_text()); m["name"] = x; f.write_text(json.dumps(m))
def vidkl(): nazva(V1["tag"], "ВІДКЛИКАНО " + V1["tag"])
s, z = zapusk("vidkat", tag="vypusk-1-1"); t(N(), "відкат: вигаданий тег", s["perevirka"] == "СТОП", s, z, "немає в реєстрі")
s, z = zapusk("vidkat", tag=V1["tag"], mizh=vidkl); t(N(), "відкат: дозвіл відкликано, поки чекали затвердження", s["rozghortannia"] == "СТОП", s, z, "відкликано"); nazva(V1["tag"], V1["tag"])
s, z = zapusk(deploy="chastkovo"); zipsuvaty(); t(N(), "розгорнулося частково", s["rozghortannia"] == "СТОП" and s["zberezhennia"] == "пропущено", s, z)
s, z = zapusk(podija="schedule"); t(N(), "сайт несправний — плановий випуск зупинено", osnova(s) == NEP, s, z, "живий сайт")
s, z = zapusk("vidkat", tag=b0); t(N(), "відкат за несправного сайту — на прийняту базу", osnova(s) == VSE and vidb() == v0, s, z); vk = ostannii("vidkat"); t(N(), "запис відкату називає відновлену ревізію", riadok()["revizia"] == MAIN, s, z)
s, z = zapusk(podija="schedule"); t(N(), "після відкату плановий випуск не повертає дефект", osnova(s) == NEP and vidb() == v0, s, z, "останнім був відкат")
ZM["PISLIA_VIDKATU"] = vk; s, z = zapusk(); t(N(), "після звірки причини власником — новий випуск", osnova(s) == VSE and vidb() == v1, s, z)
x_ = riadok(status="vidklykano"); dodaty(x_); s, z = zapusk(podija="schedule"); t(N(), "чинну версію відкликано — плановий випуск зупинено", osnova(s) == NEP, s, z, "відкликано")
ZM["VIDNOVLENNIA"] += "\nне json"; s, z = zapusk(podija="schedule"); t(N(), "реєстр зіпсовано — зупинка", osnova(s) == NEP, s, z, "не JSON")
print(f"РАЗОМ: {sum(rez)} з {len(rez)}"); sys.exit(0 if all(rez) else 1)
