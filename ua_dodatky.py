#!/usr/bin/env python3
"""Доповнення до записів української вкладки ресурсу «Judex» → ua/dodatky.json.

Автор: В'ячеслав Плескач. Версія 1.8 (20.12.2026; аудит Judex, другий раунд, п. 4): команда osoby — результати
резолютивної частини за особами («суддя N» у межах акта; імен і ключів у файлі немає) для рішень ДП і переглядів ВРП
(особи перегляду — за нумерацією рішення ДП); резолютивна частина — після останнього «вирішила» (не «ухвалила»: ухвала
про виправлення описки, доклеєна до рішення); тимчасове відсторонення «на строк чотири місяці» / «строком на шість
місяців»; кваліфікація: речення із запереченням («не встановила ознак …») не дають пунктів, kvalifikatsiia_stadii —
пункти за стадіями. Версія 1.7 (08.12.2026): стягнення не визначається за словами «переведена шляхом відрядження» і за назвою суду після «застосувати до судді». Версія 1.6 (08.12.2026): якщо копії рішення на Диску немає (рішення додано з відкритих даних, а не з реєстру), текст береться з архіву текстів набору ВРП на data.gov.ua (16a4fb23, через vrp_vidkryti_dani.py; ~570 МБ, завантажується лише тоді, коли такий текст потрібен). Версія 1.5 (08.12.2026): ідентифікатор файла на Диску береться з Реєстр_рішень_ВРП.csv за id запису (у ua/dani.json посилань на Диск більше немає).

ua/dodatky.json — {id запису: {"stj": [...], "poz": [...], "rez": "..."}}; ua_dysc.py (--dodatky) додає ці поля до записів.
  stj — дисциплінарні стягнення з резолютивної частини рішень ДП і ВРП (скриптом, без моделі);
  poz — ключові позиції ВП ВС з індексу практики (жирні тези розділів 1–7 і таблиця розділу 10, з пунктами постанов);
  t   — повна назва рішення з його тексту, знеособлена (прізвище судді — першою літерою), замість обрізаної в реєстрі;
  dpn — для рішення ВРП: номер рішення ДП, яке переглядалося (перший у вступній частині тексту), — для ланцюжка;
  rez — короткий зміст рішення (пишуть заплановані завдання за Інструкцією резюме; цей скрипт поле лише зберігає);
  kv  — кваліфікація за ч. 1 ст. 106 Закону № 1402-VIII, за якою відкривалася дисциплінарна справа (з тексту рішення);
        kvd — звідки: «відкриття» (речення про відкриття справи) або «висновки» (якщо в тексті підстав відкриття не названо —
        пункти, які оцінював орган, без пунктів зі скарги й без переказу ст. 109); тексту немає — ua_dysc.py бере реєстр.

  python3 -I ua_dodatky.py stjahnennia --dani ua/dani.json --dodatky ua/dodatky.json [--teksty <тека кешу>] [--usi]
      тексти — файли рішень на Диску (поле dr запису; тека доступна за посиланням), перетворення — LibreOffice (soffice);
      без --usi опрацьовує лише записи ДП і ВРП без поля stj у dodatky (рішення ДП про відмову в притягненні — пропускає).
  python3 -I ua_dodatky.py kvalifikatsii --dani ua/dani.json --dodatky ua/dodatky.json [--teksty <тека кешу>] [--usi]
      кваліфікація (поле kv) для записів ДП і ВРП без kv (з --usi — для всіх); тексти — як для stjahnennia.
  python3 -I ua_dodatky.py nazvy --dani ua/dani.json --dodatky ua/dodatky.json   (назви з уже завантажених текстів)
  python3 -I ua_dodatky.py pozytsii --dani ua/dani.json --dodatky ua/dodatky.json --indeks <Індекс_практики_ВП_ВС.md>
  python3 -I ua_dodatky.py dajdzhest --zapysy /tmp/vpvs/zapysy.json --hub <клон сайту>
      записи дайджесту ВП ВС (завдання «Українська дисциплінарна практика і ВП ВС», PROMT.md) → <hub>/vpvs/dajdzhest.json
      (розділ «Нові постанови ВП ВС» на вкладці «Практика Верховного Суду») і, для справ 990SCGC, резюме в <hub>/ua/dodatky.json;
      запис: {doc_id, case, provadzhennia, date, oprylyudneno, grupa, vyd, sut, rezultat, rez, vidstup}
  python3 -I ua_dodatky.py tekst --dani ua/dani.json --id <id> [--teksty <тека>]   (текст рішення для резюме)
"""
import argparse, csv, glob, json, os, re, shutil, subprocess, sys, tempfile, types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NUM = {"один": 1, "одного": 1, "два": 2, "двох": 2, "три": 3, "трьох": 3, "чотири": 4, "чотирьох": 4,
       "п'ять": 5, "п’ять": 5, "п'яти": 5, "п’яти": 5, "шість": 6, "шести": 6}
VYRISH = re.compile(r"(?i)\b(?:в\s*и\s*р\s*і\s*ш\s*и\s*л\s*а|ухвалила)\s*:?")
STJ = re.compile(r"(?i)(?:стягнення|відповідальності)\s+(?:у|в)\s+(?:виді|вигляді)\s+(.{0,200})"
                 r"|застосувати до (?:неї|нього|судді)\s+(?!дисциплінарн\w+ стягнення)(.{0,200})")


def klas(s):
    s = s.lower()
    if "звільнен" in s: return "подання про звільнення"
    if "переведен" in s: return "подання про переведення до суду нижчого рівня"
    if "відсторонен" in s or "тимчасов" in s:
        m = (re.search(r"на\s+(?:строк\s+)?([\w'’]+)\s+місяц", s) or re.search(r"на\s+(?:строк\s+)?(\d)\s*\(?\w*\)?\s*місяц", s)
             or re.search(r"строком\s+на\s+([\w'’]+)\s+місяц", s))
        n = (int(m[1]) if m[1].isdigit() else NUM.get(m[1])) if m else None
        return f"тимчасове відсторонення ({n} міс.)" if n else "тимчасове відсторонення"
    if re.search(r"сувор\w*\s+доган", s): return "сувора догана"
    if "доган" in s: return "догана"
    if "попередженн" in s: return "попередження"
    return ""


def rezolutyvna(t):
    """Резолютивна частина: після останнього «вирішила» (рішення); «ухвалила» — лише якщо «вирішила» немає.
    До 20.12.2026 бралося останнє з обох слів, і там, де до тексту рішення доклеєно ухвалу про виправлення описки
    (1651/1дп/15-18, 3836/3дп/15-18), резолютивною ставала частина ухвали — стягнення не знаходилося."""
    t = re.sub(r"\s+", " ", t)
    ms = list(VYRISH.finditer(t))
    vyr = [m for m in ms if not re.match(r"(?i)ухвал", m[0])]
    ms = vyr or ms
    return t[ms[-1].end():] if ms else ""


def stjahnennia(t):
    out = []
    rz = re.sub(r"\([^()]{0,300}відрядж[^()]{0,300}\)", "", rezolutyvna(t))     # «(переведена шляхом відрядження …)» — не стягнення
    for m in STJ.finditer(rz):
        txt = m[1] or m[2]
        if m[2]:
            v = re.search(r"стягнення\s+(?:у|в)\s+(?:виді|вигляді)\s+", m[2])
            if v:        # «застосувати до судді <суд, ПІБ> … стягнення у виді …» — класифікувати те, що після «у виді»
                txt = rz[m.start(2) + v.end():][:200]
        k = klas(txt)
        if k and k not in out:
            out.append(k)
    return out


# ---------- результати за особами (резолютивна частина) — аудит Judex 20.12.2026, другий раунд, п. 4 ----------
# Імена суддів у текстах рішень повні; назовні йде лише локальна позначка «суддя N» у межах одного акта
# (порядок першої згадки в резолютивній частині). Внутрішній ключ особи (основа прізвища + ініціали) не публікується.
_UP, _LO = "А-ЯІЇЄҐ", "а-яіїєґ'’"
# з раунду 5: «-славн…» — по батькові без «ів» у текстах рішень (1857/1дп/15-18, 296/1дп/15-19, 432/2дп/15-18, 3412/3дп/15-19)
_PATR = r"(?:ович|евич|йович|івн|ївн|овн|евн|ічн|инічн|славн)[а-яіїєґ]*"
_OSOBA_PIB = re.compile(rf"(?<![{_UP}{_LO}])([{_UP}][{_LO}]+(?:-[{_UP}][{_LO}]+)?)(?:\s+\([{_UP}][{_LO}]+(?:-[{_UP}][{_LO}]+)?\))?"
                        rf"\s+([{_UP}][{_LO}]+(?:-[{_UP}][{_LO}]+)?)\s+([{_UP}][{_LO}]+{_PATR})")     # ім'я через дефіс — з раунду 5
_OSOBA_INI = re.compile(rf"(?<![{_UP}{_LO}.])([{_UP}][{_LO}]{{2,}}(?:-[{_UP}][{_LO}]+)?)\s+([{_UP}])\.\s?([{_UP}])\.(?!\s?[{_UP}][{_LO}])")


class _Zbih:
    def __init__(self, m):
        self.m = m
    def __getitem__(self, k):
        return self.m[k]
    def start(self):
        return self.m.start()


class OSOBA:
    """Ім'я судді в резолютивній частині: «Прізвище Ім'я По батькові» (зокрема «Прізвище (Дівоче) Ім'я По батькові»)
    або «Прізвище І.Б.» (з 20.12.2026, раунд 3: 1418/3дп/15-17, 2432/1дп/15-18 раніше давали порожній результат)."""
    @staticmethod
    def finditer(t):
        zb = [_Zbih(m) for m in _OSOBA_PIB.finditer(t)]
        zajn = [(m.m.start(), m.m.end()) for m in zb]
        zb += [_Zbih(m) for m in _OSOBA_INI.finditer(t) if not any(a <= m.start() < b for a, b in zajn)]
        return sorted(zb, key=lambda m: m.start())

    @staticmethod
    def search(t):
        z = OSOBA.finditer(t)
        return z[0] if z else None
REC_RZ = re.compile(r"(?<=[.;])\s+(?=[А-ЯІЇЄҐ])|;\s+(?=(?:[Пп]ритягнути|[Вв]ідмовити|[Зз]астосувати|[Дд]исциплінарне\s+провадження)\b)")
_NEG_PRYT = re.compile(r"відмов\w*\s+(?:у|в)\s+притягненн\w*", re.I)


_ZAKIN = re.compile(r"(?:ового|евого|ові|еві|ого|ому|ою|ею|ом|ем|ям|ій|ої|ий|им|ім|а|я|у|ю|і|ї|и|е|о|ь|й)$")


def _osnova(prizv):
    """Основа прізвища без відмінкового закінчення: «Петренко», «Петренка», «Петренком» → «петренк»;
    «Іванова», «Іванової» → «іванов». Подвійне прізвище — кожна частина окремо."""
    return "-".join(_ZAKIN.sub("", c) or c for c in prizv.lower().replace("’", "").replace("'", "").split("-"))


def _kliuch(prizv, imia, pob):
    """Внутрішній ключ особи: основа прізвища (без відмінкового закінчення) + ініціали. Не публікується.
    До 20.12.2026 (раунд 3 аудиту) — перші 4 літери прізвища: «Петренко І.П.» і «Петриченко І.П.» зливалися в одну особу."""
    return (_osnova(prizv), imia[0], pob[0])


def _blyzki(k1, k2):
    """Можливо та сама особа або легко сплутати: ті самі ініціали і спільний початок основи ≥ 4 літер."""
    if k1[1:] != k2[1:] or k1 == k2:
        return False
    n = 0
    for a, b in zip(k1[0], k2[0]):
        if a != b:
            break
        n += 1
    return n >= 4


def _doplaty(seg):
    m = re.search(r"позбавленням\s+права\s+на\s+отримання\s+доплат[^.;]{0,80}?протягом\s+([\w'’]+)\s+(?:\(?\d*\)?\s*)?місяц", seg, re.I)
    if not m:
        return "на строк відсторонення" if re.search(r"позбавленням\s+права\s+на\s+отримання\s+доплат", seg, re.I) else ""
    n = int(m[1]) if m[1].isdigit() else NUM.get(m[1].lower())
    return f"{n} міс." if n else "так"


def _stj_seg(seg):
    """Вид стягнення в сегменті «… у виді …» (з уточненням строку відсторонення і доплат)."""
    v = re.search(r"(?:у|в)\s+(?:виді|вигляді)\s+(.{0,220})", seg, re.I)
    if not v:
        v = re.search(r"(подання\s+про\s+(?:звільнення|тимчасове|переведення).{0,160})", seg, re.I)
    if not v:      # «застосувати до неї тимчасове, строком на два місяці, відсторонення …» (без «у виді»; раунд 3)
        v = re.search(r"застосувати\s+до\s+(?:нього|неї|них|судд\w*)\s+(.{0,250})", seg, re.I)
        if v and not klas(v[1]):
            v = None
    if not v:
        return "", ""
    return klas(v[1]), _doplaty(v[1])


DII = (  # (дія, шаблон) — порядок важливий: відмова й закриття перевіряються раніше за «притягнути»
    ("відмова у притягненні", re.compile(r"відмов\w*\s+(?:у|в)\s+притягненн\w*|(?:у|в)\s+притягненн\w*\b.{0,200}?\bвідмовити\b|^\s*(?:\d+[.)]\s*)?відмовити\b", re.I | re.S)),
    ("справу закрито", re.compile(r"\bзакрити\s+(?:дисциплінарн\w*\s+)?(?:справ\w*|провадженн\w*)|(?:дисциплінарн\w*\s+)?(?:справ\w*|провадженн\w*)\s+(?:стосовно|щодо)\b.{0,250}?\bзакрити\b|\bприпинити\s+(?:дисциплінарн\w*\s+)?провадженн\w*|провадженн\w*\s+(?:у\s+справі\s+)?припинити", re.I)),
    ("притягнення", re.compile(r"\bпритягнути\b|^\s*(?:\d+[.)]\s*)?застосувати\b.{0,400}стягненн", re.I | re.S)),
)
# межа дій у реченні: «…, а …», «…; …», «… та/і відмовити|закрити|притягнути …», «…, а у притягненні … відмовити»
MEZHA_DII = re.compile(r",\s+а\s+|;\s+(?!до\s+судд)|\s+(?:та|і)\s+(?=(?:відмовити|закрити|припинити|притягнути|у\s+притягненні|в\s+притягненні)\b)", re.I)


ROL = re.compile(r"\b(судд\w*|застосувати\s+до|адвокат\w*|скаржни\w*|представник\w*|прокурор\w*|особ[іиуа]\b|особою|заявник\w*|"
                 r"скарг\w*|громадян\w*|позивач\w*)", re.I)


def _suddi(cl):
    """Особи частини, які є суддями: найближче попереднє слово ролі — «суддя/судді/суддів…», а не «адвокат», «скаргою»,
    «в особі», «представник» тощо (раунд 3: у 917/2дп/15-19 імена адвокатів-скаржників ставали суддями)."""
    out = []
    for m in OSOBA.finditer(cl):
        rol = [q for q in ROL.finditer(cl[:m.start()])]
        if rol and re.match(r"судд|застосувати", rol[-1][1].lower()):
            out.append(m)
    return out


def _dii(cl):
    return [d for d, rx in DII if rx.search(cl)]


def rezultaty_osib(t):
    """Результати резолютивної частини рішення ДП за особами:
    [{"k": ключ, "diia": "притягнення"|"відмова у притягненні"|"справу закрито"|"", "stj": вид, "doplaty": "…",
      "prypyneno": bool, "neodn": bool}].
    З 20.12.2026 (раунд 3 аудиту): речення ділиться на частини за діями («Притягнути A …, а у притягненні B відмовити»,
    «…, а щодо B закрити справу», «… та відмовити у притягненні B»), і особи частини отримують дію саме цієї частини
    (частина без власної дії — дію попередньої частини того самого речення). «Закрити дисциплінарну справу» — окрема дія.
    Стягнення: у частині «… у виді X» — її особам; якщо в частині притягнення виду немає, а в реченні рівно один вид — його.
    neodn — особа з тими самими ініціалами і схожою основою прізвища, що й інша в акті (можливе злиття чи розщеплення) —
    потребує ручної перевірки. Порядок — перша згадка. Порожній список — резолютивної частини чи осіб не знайдено."""
    rz = re.sub(r"\([^()]{0,300}відрядж[^()]{0,300}\)", "", rezolutyvna(t))
    rz = re.split(r"(?i)Рішення\s+(?:\S+\s+){0,4}?може\s+бути\s+оскаржен|Головуючий\s+на\s+засіданні", rz)[0]
    os_, por = {}, []

    def osoba(m):
        k = _kliuch(m[1], m[2], m[3])
        if k not in os_:
            os_[k] = {"k": k, "diia": "", "stj": "", "doplaty": "", "prypyneno": False, "neodn": False}
            por.append(k)
        return os_[k]

    def daty(o, diia):
        if diia == "справу закрито":
            o["prypyneno"] = True
            o["diia"] = o["diia"] or "справу закрито"
        elif diia == "відмова у притягненні":
            o["diia"] = "відмова у притягненні" if o["diia"] in ("", "справу закрито") else o["diia"]
        elif diia == "притягнення":
            o["diia"] = "притягнення"

    for rech in REC_RZ.split(rz):
        if not _suddi(rech):
            continue
        stj_rech = {v for v in (_stj_seg(q)[0] for q in re.split(r";\s*(?=до\s+судд)", rech)) if v}
        chastyny, poch = [], 0
        for m in MEZHA_DII.finditer(rech):
            chastyny.append(rech[poch:m.start()]); poch = m.end()
        chastyny.append(rech[poch:])
        poperedni = []
        for cl in chastyny:
            dii = _dii(cl) or poperedni
            poperedni = dii
            osoby_c = _suddi(cl)
            if not osoby_c or not dii:
                continue
            if "притягнення" in dii and len(dii) == 1:
                segs = re.split(r";\s*(?=до\s+судд)", cl)
                rozpod = len(segs) > 1 or re.search(r"стягнення\s*:\s*до\s+судд", cl, re.I)
                if rozpod:      # «… стягнення: до суддів A, B – у виді X; до судді C – у виді Y»
                    golov = re.split(r"(?i)стягнення\s*:", cl)[0]
                    for m in _suddi(golov):
                        daty(osoba(m), "притягнення")
                    for q in re.split(r";\s*(?=до\s+судд)", re.split(r"(?i)стягнення\s*:", cl, maxsplit=1)[-1]):
                        stj, dop = _stj_seg(q)
                        for m in _suddi(q) or OSOBA.finditer(q):
                            o = osoba(m); daty(o, "притягнення")
                            if stj and not o["stj"]:
                                o["stj"], o["doplaty"] = stj, dop
                    continue
                stj, dop = _stj_seg(cl)
                if not stj and len(stj_rech) == 1:
                    stj, dop = _stj_seg(rech)
                for m in osoby_c:
                    o = osoba(m); daty(o, "притягнення")
                    if stj and not o["stj"]:
                        o["stj"], o["doplaty"] = stj, dop
                continue
            for m in osoby_c:
                o = osoba(m)
                for d in dii:
                    if d != "притягнення":
                        daty(o, d)
    ks = [k for k in por if os_[k]["diia"] or os_[k]["prypyneno"]]
    for a in ks:
        for b in ks:
            if _blyzki(a, b):
                os_[a]["neodn"] = True
    return [os_[k] for k in ks]


def rezultaty_perehliadu(t):
    """Результати рішення ВРП за скаргою на рішення ДП — за особами, яких стосується резолютивна частина:
    [{"k": ключ, "diia": "без змін"|"змінено"|"скасовано", "stj": новий вид (для «змінено»), "doplaty": …}].
    «залишити без змін рішення … про притягнення суддів A, B … та відмову … C» — «без змін» для всіх названих;
    «змінити рішення … (у частині) … X» + «застосувати до судді X … у виді …» — X «змінено» з новим стягненням;
    «… у частині притягнення … X скасувати» / «скасувати рішення … у частині … X» / «Відмовити у притягненні X» — X «скасовано»."""
    rz = re.split(r"(?i)Рішення\s+(?:\S+\s+){0,4}?може\s+бути\s+оскаржен|Голова\s+Вищої\s+ради|Заступник\s+Голови|Головуючий",
                  rezolutyvna(t))[0]
    os_, por = {}, []

    def osoba(m):
        k = _kliuch(m[1], m[2], m[3])
        if k not in os_:
            os_[k] = {"k": k, "diia": "", "stj": "", "doplaty": ""}
            por.append(k)
        return os_[k]

    rech_ = [q for q in re.split(r"(?<=[.;])\s+(?=(?:\d\)\s*)?[А-ЯІЇЄҐа-яіїєґ])", rz) if q.strip()]
    for rech in rech_:
        low = rech.lower()
        osoby_r = list(OSOBA.finditer(rech))
        if not osoby_r:
            continue
        if re.search(r"залишити\s+без\s+змін", low):
            for m in osoby_r:
                o = osoba(m); o["diia"] = o["diia"] or "без змін"
        elif re.search(r"\bскасувати\b", low) or _NEG_PRYT.search(low) or re.search(r"закрити\s+дисциплінарн", low):
            for m in osoby_r:
                o = osoba(m); o["diia"] = "скасовано"; o["stj"] = ""
        elif re.search(r"\bзмінити\b", low):
            for m in osoby_r:
                o = osoba(m); o["diia"] = "змінено"
        if re.search(r"застосувати\b", low) and "стягнен" in low:
            stj, dop = _stj_seg(rech)
            for m in osoby_r:
                o = osoba(m)
                if o["diia"] in ("", "змінено"):
                    o["diia"] = "змінено"; o["stj"], o["doplaty"] = stj, dop
    return [os_[k] for k in por if os_[k]["diia"]]


def poznachky_perehliadu(t_vrp, t_dp):
    """Особи рішення ВРП з позначками «суддя N» за нумерацією рішення ДП (тексти обох рішень; ключі — лише в пам’яті)."""
    dp = rezultaty_osib(t_dp)
    nomer = {o["k"]: n for n, o in enumerate(dp, 1)}
    out = []
    for o in rezultaty_perehliadu(t_vrp):
        x = {"o": f"суддя {nomer[o['k']]}" if o["k"] in nomer else "суддя (не знайдено в рішенні ДП)", "diia": o["diia"]}
        if o.get("stj"):
            x["stj"] = o["stj"]
        if o.get("doplaty"):
            x["doplaty"] = o["doplaty"]
        out.append(x)
    return out


def osoby_publ(rez):
    """Публічна форма: локальні позначки «суддя 1…N» в межах акта, без ключів і без імен."""
    out = []
    for n, o in enumerate(rez, 1):
        x = {"o": f"суддя {n}", "diia": o["diia"] or "провадження припинено"}
        if o.get("neodn"):
            x["perevirka"] = "можливий збіг осіб — звірити вручну"
        if o.get("stj"):
            x["stj"] = o["stj"]
        if o.get("doplaty"):
            x["doplaty"] = o["doplaty"]
        out.append(x)
    return out


def nazva(t):
    """Назва рішення («Про …») з шапки тексту, знеособлена; порожньо, якщо в шапці назви немає."""
    import ua_dysc
    lines = t[:4000].replace("\xa0", " ").splitlines()
    for i, l in enumerate(lines):
        if re.match(r"\s*Про\s", l):
            out = [l.strip()]
            for x in lines[i + 1:]:
                if not x.strip() or re.match(r"\s*(?:Перша|Друга|Третя|Вища|Велика)\s", x):
                    break
                out.append(x.strip())
            n = re.sub(r"\s+", " ", " ".join(out)).strip().rstrip(".")
            return ua_dysc.anon(n) if len(n) > 25 else ""
        if re.match(r"\s*(?:Вища рада правосуддя|(?:Перша|Друга|Третя) Дисциплінарна палата)[, ]", l):
            break           # почалася вступна частина — назви в шапці немає
    return ""


def dp_nomer(r, t):
    """Для рішення ВРП — номер рішення Дисциплінарної палати, яке переглядалося (перший у вступній частині)."""
    if r["o"] != "ВРП":
        return ""
    m = re.search(r"№\s*(\d{1,5}/[123]дп/15-\d{2})", t[:5000].replace("\xa0", " "))
    return m[1] if m else ""


def pozytsii(md):
    """{номер справи чи провадження (малими): [теза (пункти), …]}."""
    out, sec = {}, 0
    for line in md.splitlines():
        h = re.match(r"^## (\d+)\.", line)
        if h:
            sec = int(h[1]); continue
        m = re.match(r"^\d+\.\s+\*\*(.+?)\*\*\s*(.*)", line)
        if m and 1 <= sec <= 9:
            teza, rest = m[1].strip().rstrip("."), m[2]
            c = re.search(r"№\s*(990SCGC/\d+/\d+|11-\d+сап\d+)(?:\s*\((11-\d+сап\d+)\))?[^:;]*?(пп?\.\s*[\d,\s–-]+(?:і\s*\d+)?)?", rest)
            if c:
                p = (c[3] or "").strip().rstrip(",")
                if len(teza.split()) < 4 and not p:      # заголовок групи («Міжнародні стандарти»), а не теза
                    continue
                for k in {c[1], c[2]} - {None}:
                    out.setdefault(k.lower(), []).append(teza + (f" ({p})" if p else ""))
        t = re.match(r"^\|\s*\d\d\.\d\d\.\d{4}\s*\|\s*(990SCGC/\d+/\d+)\s*\((11-\d+сап\d+)\)\s*\|[^|]*\|[^|]*\|[^|]*\|\s*([^|]+?)\s*\|", line)
        if t and sec == 10:
            for k in (t[1], t[2]):
                out.setdefault(k.lower(), []).append(t[3])
    return out


def load(p, default):
    return json.load(open(p, encoding="utf-8")) if p and os.path.exists(p) else default


def save(p, d):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(d.items())), f, ensure_ascii=False, indent=0, separators=(",", ":"))
        f.write("\n")


_DR = None


def drive_id(r):
    """Ідентифікатор файла рішення на Диску — з Реєстр_рішень_ВРП.csv (id запису = «орган:номер», як в ua_dysc.py)."""
    global _DR
    if _DR is None:
        _DR = {}
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Реєстр_рішень_ВРП.csv")
        for x in csv.DictReader(open(p, encoding="utf-8-sig")) if os.path.exists(p) else []:
            f = (x.get("folder") or "").lower()
            if "прокурор" in f or "окремі думки" in f or not x.get("id"):
                continue
            org = x["org"] if x.get("org") in ("1дп", "2дп", "3дп", "ВРП") else ""
            if not org:
                m = re.search(r"/([123]дп|0)/", x.get("number") or "")
                org = ("ВРП" if m[1] == "0" else m[1]) if m else ""
            if org:
                _DR.setdefault(f"{org}:{x['number']}", x["id"])
    m = re.search(r"/d/([^/]+)/", r.get("dr") or "")
    return m[1] if m else _DR.get(r.get("id"), "")


_NB = None


def nabir_fail(r):
    """Назва файла рішення в архіві текстів набору ВРП 16a4fb23 (data.gov.ua) за номером і датою запису."""
    global _NB
    if _NB is None:
        import vrp_vidkryti_dani as vod
        _NB = {}
        for x in vod.load_json(types.SimpleNamespace(onovyty=False)):
            for f in x.get("texts") or []:
                if "_od" not in f:
                    _NB.setdefault(re.sub(r"\s", "", x["decisionNum"]).lower(), []).append(f)
    d = r.get("d") or ""
    kand = list(dict.fromkeys(_NB.get(re.sub(r"\s", "", r.get("n") or "").lower(), [])))
    for f in kand:
        m = re.match(r"\d+_(\d{2})\.(\d{2})\.(\d{4})", f)
        if m and f"{m[3]}-{m[2]}-{m[1]}" == d:
            return f
    return kand[0] if len(kand) == 1 and not d else ""


def tekst_naboru(r, cache):
    """Текст рішення з архіву текстів набору ВРП на data.gov.ua (кеш: <cache>/nabir_<файл>.txt)."""
    f = nabir_fail(r)
    if not f:
        return ""
    tp = os.path.join(cache, "nabir_" + f + ".txt")
    if os.path.exists(tp):
        return open(tp, encoding="utf-8", errors="ignore").read()
    import vrp_vidkryti_dani as vod
    fp = vod.file_path(vod.texts_dir(types.SimpleNamespace(onovyty=False)), f)
    t = vod.to_text(fp) if fp else ""
    if len(t.strip()) < 500:
        return ""
    os.makedirs(cache, exist_ok=True)
    open(tp, "w", encoding="utf-8").write(t)
    return t


def tekst(r, cache):
    """Текст рішення: копія на Диску (кеш: <cache>/<drive id>.txt), інакше — архів текстів набору ВРП на data.gov.ua."""
    t = tekst_dysk(r, cache)
    return t if t else tekst_naboru(r, cache)


def tekst_dysk(r, cache):
    fid = drive_id(r)
    if not fid:
        return ""
    tp = os.path.join(cache, fid + ".txt")
    if os.path.exists(tp):
        return open(tp, encoding="utf-8", errors="ignore").read()
    if not shutil.which("soffice"):
        sys.exit("Немає LibreOffice (soffice) — перетворити файли рішень на текст неможливо.")
    with tempfile.TemporaryDirectory() as td:
        raw = os.path.join(td, "f")
        r1 = subprocess.run(["curl", "-sS", "-L", "-m", "120", "--retry", "2", "-o", raw,
                             f"https://drive.google.com/uc?export=download&id={fid}"], capture_output=True)
        if r1.returncode or not os.path.exists(raw) or os.path.getsize(raw) < 1000:
            return ""
        head = open(raw, "rb").read(8)
        ext = "rtf" if head.startswith(b"{\\rtf") else "doc" if head.startswith(b"\xd0\xcf\x11\xe0") else "docx"
        src = os.path.join(td, f"{fid}.{ext}")
        os.rename(raw, src)
        subprocess.run(["soffice", f"-env:UserInstallation=file://{td}/prof", "--headless", "--convert-to",
                        "txt:Text (encoded):UTF8", "--outdir", td, src], capture_output=True, timeout=300)
        out = os.path.join(td, f"{fid}.txt")
        if not os.path.exists(out):
            return ""
        os.makedirs(cache, exist_ok=True)
        shutil.copy(out, tp)
        return open(tp, encoding="utf-8", errors="ignore").read()


def cmd_stjahnennia(a):
    recs = load(a.dani, {}).get("rishennia", [])
    dod = load(a.dodatky, {})
    nove, bez, bez_tekstu = 0, [], []
    for r in recs:
        if r["o"] == "ВП ВС" or (not a.usi and "stj" in dod.get(r["id"], {})):
            continue
        if r["o"] != "ВРП" and r.get("v") == "відмова у притягненні" and not a.usi:
            continue        # стягнення немає; мішані рішення щодо кількох суддів — лише з --usi
        t = tekst(r, a.teksty)
        if not t:
            bez_tekstu.append(r["id"]); continue
        s = stjahnennia(t)
        dod.setdefault(r["id"], {})["stj"] = s
        nz = nazva(t)
        if nz:
            dod[r["id"]]["t"] = nz
        dn = dp_nomer(r, t)
        if dn:
            dod[r["id"]]["dpn"] = dn
        nove += 1
        if not s and r.get("v") == "притягнення":
            bez.append(r["id"])
    save(a.dodatky, dod)
    print(f"стягнення: опрацьовано {nove}; рішень про притягнення без стягнення в резолютивній частині: {len(bez)} {bez[:10]}; "
          f"без тексту (немає файлу на Диску): {len(bez_tekstu)} {bez_tekstu[:10]}")


# ---------- кваліфікація: пункти ч. 1 ст. 106, за якими відкривалася справа ----------
KV_POR = ["п. 1 «а»", "п. 1 «б»", "п. 1 «в»", "п. 1 «г»", "п. 1 «ґ»", "п. 1 «д»", "п. 1"] + [f"п. {i}" for i in range(2, 15)] \
         + ["п. 14-1"] + [f"п. {i}" for i in range(15, 20)]
KV_ZAK = (r"статт\w*\s+106\s+(?:(?:чинного\s+)?Закону\s+України\s+«Про судоустрій|Закону\s+№\s*1402|"
          r"Закону\s+України\s+від\s+2\s+червня\s+2016|Закону\s+«Про судоустрій|(?:цього|вказаного|зазначеного|названого|того\s+ж)\s+Закону)")
KV_VIDKR = re.compile(r"відкри\w*\s+(?:\S+\s+){0,3}?дисциплінарн\w+\s+справ|дисциплінарн\w+\s+справ\w*\s+(?:\S+\s+){0,8}?відкрит", re.I)
KV_CHUZH = re.compile(r"скаржни|на\s+(?:думку|переконання)\s+(?:скарж|автор|заявник|ОСОБ|адвокат|представник)|стверджу|"
                      r"у\s+скарзі|у\s+дисциплінарній\s+скарзі|просить|просив|просила|апелянт|стягнен", re.I)
KV_REC = re.compile(r"(?<=[.;])\s+(?=[А-ЯІЄЇҐ0-9])")
# Речення про пункти, які орган НЕ встановив («не встановила ознак проступку, передбаченого пунктом 3 …»), — не кваліфікація
# (аудит Judex 20.12.2026, другий раунд, § 1.3: до 1.8 функція повертала п. 3 і для заперечення).
KV_NEG = re.compile(r"\bне\s+(?:встанови\w*|встановлен\w*|вбача\w*|підтвердж\w*|доведен\w*|доведе\w*|містить|містять|"
                    r"знайшл\w*|виявил\w*|відкри\w*)|\bвідсутн\w*\s+(?:\S+\s+){0,5}?(?:ознак|підстав|склад)|"
                    r"\bнемає\s+(?:\S+\s+){0,3}?(?:ознак|підстав)|\bвідмов\w*\s+(?:у|в)\s+відкритт|"
                    r"\bне\s+можуть\s+бути\s+кваліфікован|\bне\s+є\s+дисциплінарним", re.I)


KV_CLAUSE = re.compile(r",\s+(?:але|проте|однак|втім|натомість|а)\s+|;\s+|\s+водночас\s+|\.\s+")


# з 20.12.2026 (раунд 5): стадія заперечення — відмова відкрити справу чи відсутність ознак після розгляду
KV_VIDMOVA_VIDKR = re.compile(r"відмов\w*\s+(?:у|в)\s+відкритт|\bне\s+відкри\w*|\bне\s+вбача\w*\s+(?:\S+\s+){0,3}?підстав\w*\s+для\s+відкритт",
                              re.I)
KV_ROZHLIAD = re.compile(r"за\s+результатами\s+(?:розгляду|дослідження)|розглянувши|дослідивши|під\s+час\s+розгляду|"
                         r"у\s+ході\s+розгляду|відмов\w*\s+(?:у|в)\s+притягненн|закри\w*\s+(?:дисциплінарн\w+\s+)?(?:справ|провадж)", re.I)
ETAPY = ("відмова у відкритті", "після розгляду", "невизначено")
# заперечення в чужих позиціях (судді, скаржника, представника) — не висновок органу, а згадка (з раунду 5: після вилучення
# n -= vidkr такі речення стали б «відхиленням» пункту відкриття; напр. «суддя вважає, що в її діях відсутній склад …»)
KV_POZYTSIIA = re.compile(r"(?:\bсудд[яі]|скаржни\w*|заявни\w*|представни\w*|адвокат\w*)\s+(?:\S+\s+){0,6}?"
                          r"(?:вважа\w*|зазнача\w*|зазначи\w*|стверджу\w*|заперечу\w*|наголошу\w*|наголоси\w*|посила\w*|"
                          r"указу\w*|вказу\w*|просить|просив|просила|не\s+погоджу\w*)|на\s+думку\s+(?:судді|скаржни\w*|"
                          r"представни\w*)|у\s+(?:своїх\s+|письмових\s+)?(?:поясненнях|відзиві|запереченнях|скарзі)\b|"
                          r"на\s+(?:його|її|їхню)\s+думку|за\s+твердженням", re.I)


def _stadii(t):
    t = _bez_duzhok(re.sub(r"\s+", " ", t).replace('"', "«").replace("“", "«").replace("”", "»").replace("„", "«"))
    kv, dz = kvalifikatsiia(t)
    vidkr = set(kv) if dz == "відкриття" else set()
    z, n, etap = set(), set(), {}

    def ne(c, s, se_vidkr):
        """Заперечення частини c: пункти → n з етапом. Пункти відкриття з того самого речення, де справу відкрито, не
        дублюються як заперечення (одне речення «відкрила за п. 1, відмовивши у відкритті за п. 4» — п. 1 лише відкриття)."""
        if se_vidkr:
            s = s - vidkr
        if KV_POZYTSIIA.search(c) or KV_POZYTSIIA.search(se):
            z.update(s)              # позиція учасника — лише згадка
            return
        m = re.search(r"охоплю\w*|поглина\w*|утворю\w*\s+склад", c, re.I)
        if m:                        # «… не вбачає підстав для п. 1 «а», оскільки порушення охоплюються пунктом 4» —
            khvist = set()           # пункт, яким дії кваліфіковано, не заперечується
            _kv_z(c[m.start():], khvist) if re.search(KV_ZAK, c[m.start():], re.I) else _punkty(c[m.start():], khvist)
            s = s - khvist
            z.update(khvist)
        if KV_VIDMOVA_VIDKR.search(c):
            e = ETAPY[0]
        elif vidkr or KV_ROZHLIAD.search(c):
            e = ETAPY[1]
        else:
            e = ETAPY[2]
        for x in s:
            etap[x] = e if etap.get(x, e) == e else ETAPY[2]      # суперечливі стадії одного пункту — невизначено
        n.update(s)

    for se in KV_REC.split(t):
        if not re.search(KV_ZAK, se, re.I) or KV_CHUZH.search(se):
            continue
        se_vidkr = any(not re.search(r"відмов\w*\s+(?:у|в)\s*$|\bне\s*$", se[max(0, m.start() - 25):m.start()])
                       for m in KV_VIDKR.finditer(se))     # у реченні є відкриття без заперечення
        if se_vidkr and not KV_NEG.search(se) and vidkr:
            continue                 # речення про відкриття — уже враховане у vidkryttia
        chastyny = [c for c in KV_CLAUSE.split(se) if c.strip()]
        if len(chastyny) == 1:
            s = set(); _kv_z(se, s)
            ne(se, s, se_vidkr) if KV_NEG.search(se) else z.update(s)
            continue
        for c in chastyny:          # частини одного речення: закон названо в одній із них — стосується всіх
            dodaty = set()
            if re.search(KV_ZAK, c, re.I):
                _kv_z(c, dodaty)
            elif not re.search(r"статт\w*\s+(?!106\b)\d+", c):
                _punkty(c, dodaty)
            ne(c, dodaty, se_vidkr) if KV_NEG.search(c) else z.update(dodaty)
    z -= vidkr | n
    # з раунду 5: n -= vidkr прибрано — відкриття і пізніше відхилення того самого пункту зберігаються обидва
    if any(x.startswith("п. 1 «") for x in z):
        z.discard("п. 1")
    por = lambda xs: [x for x in KV_POR if x in xs]
    return por(vidkr), por(z), por(n), {x: etap[x] for x in por(n)}


def kvalifikatsiia_stadii(t):
    """Пункти ч. 1 ст. 106 за стадіями: {"vidkryttia": [...], "zgadano": [...], "vidkhyleno": [...]}.
    vidkryttia — лише з речень про відкриття справи без заперечення («не відкрила», «відмовила у відкритті» — не відкриття);
    vidkhyleno — пункти в частині речення із запереченням («не встановила ознак …», «про відсутність у діях судді ознак …»);
    zgadano — інші пункти в мотивуванні (не означає «встановлено»). Речення ділиться на частини («…, але …», «…; …»),
    тож різні пункти з протилежними висновками в одному реченні потрапляють у різні групи. З 20.12.2026 (раунд 3):
    пункт відкриття не дублюється серед згаданих; речення про відкриття в мотивуванні не перелічується вдруге.
    З раунду 5: пункт може бути водночас у vidkryttia і vidkhyleno (відкрито, а після розгляду ознак не встановлено);
    стадію заперечення дає kvalifikatsiia_stadii_povna."""
    v, z, n, _ = _stadii(t)
    return {"vidkryttia": v, "zgadano": z, "vidkhyleno": n}


def kvalifikatsiia_stadii_povna(t):
    """Як kvalifikatsiia_stadii + "etap": {пункт: «відмова у відкритті» | «після розгляду» | «невизначено»} для кожного
    пункту з vidkhyleno (з 20.12.2026, раунд 5). «Після розгляду» — якщо справу за текстом відкрито або частина речення
    говорить про розгляд (дослідивши, за результатами розгляду, відмовила у притягненні, закрила справу); «відмова у
    відкритті» — «відмовила у відкритті», «не відкрила»; інакше — невизначено (показується як є, без здогадів)."""
    v, z, n, e = _stadii(t)
    return {"vidkryttia": v, "zgadano": z, "vidkhyleno": n, "etap": e}


def _bez_duzhok(s):
    p = None
    while p != s:
        p = s; s = re.sub(r"\([^()]*\)", "", s)
    return s


def _punkty(cl, s):
    pp = r"підпункт\w*\s+((?:«[а-яґ]»(?:\s*,\s*|\s+(?:та|і|й)\s+)?)+)\s*пункту\s+1\b"
    for m in re.finditer(pp, cl, re.I):
        for c in re.findall(r"«([а-яґ])»", m[1]):
            s.add(f"п. 1 «{c}»")
    cl = re.sub(pp, "", cl, flags=re.I)
    for m in re.finditer(r"(?<![Пп]ід)[Пп]ункт\w*\s+(\d+(?:-1)?(?:\s*(?:,|та|і|й|[–—-])\s*\d+(?:-1)?)*)", cl):
        for a, b in re.findall(r"(\d+(?:-1)?)\s*(?:[–—-]\s*(\d+))?", m[1]):
            s.update(f"п. {i}" for i in range(int(a), int(b) + 1)) if b and "-" not in a else s.add("п. " + a)


def _kv_z(seg, s):
    for q in re.finditer(r"((?:під)?пункт\w*\s[^.]*?)частин\w*\s+першої\s+" + KV_ZAK, seg, re.I):
        _punkty(q[1], s)


def kvalifikatsiia(t):
    """(пункти, джерело): спершу — з речень про відкриття справи; якщо там пунктів немає — з висновків органу."""
    t = _bez_duzhok(re.sub(r"\s+", " ", t).replace('"', "«").replace("“", "«").replace("”", "»").replace("„", "«"))
    s = set()
    for m in KV_VIDKR.finditer(t):
        if re.search(r"відмов\w*\s+(?:у|в)\s*$|\bне\s*$", t[max(0, m.start() - 25):m.start()]):
            continue                 # «відмовила у відкритті», «не відкрила» — не відкриття (раунд 3)
        rest = t[m.end():m.end() + 1500]
        end = re.search(r"(?<=[.;])\s+(?=[А-ЯІЄЇҐ0-9])|відмов|залиш\w+ без розгляду|поверн\w+ скарг", rest)
        seg = rest[:end.start()] if end else rest
        if not re.search(KV_ZAK, seg):        # пункти перед «відкрито» в тому самому реченні
            pre = KV_REC.split(t[max(0, m.start() - 700):m.start()])[-1]
            if not re.search(r"скаржни|на\s+думку|вважа|стверджу", pre, re.I):
                seg = pre + " " + seg
        _kv_z(seg, s)
    dz = "відкриття"
    if not s:
        dz = "висновки"
        for se in KV_REC.split(t):
            if re.search(KV_ZAK, se, re.I) and not KV_CHUZH.search(se) and not KV_NEG.search(se):
                _kv_z(se, s)
    if any(x.startswith("п. 1 «") for x in s):
        s.discard("п. 1")
    out = [x for x in KV_POR if x in s]
    return (out, dz) if out else ([], "")


def cmd_kvalifikatsii(a):
    recs = load(a.dani, {}).get("rishennia", [])
    dod = load(a.dodatky, {})
    st, bez_tekstu, porozh = {"відкриття": 0, "висновки": 0}, [], []
    for r in recs:
        if r["o"] == "ВП ВС" or (not a.usi and "kv" in dod.get(r["id"], {})):
            continue
        t = getattr(a, "read_text", tekst)(r, a.teksty)
        if not t:
            bez_tekstu.append(r["id"]); continue
        kv, dz = kvalifikatsiia(t)
        d = dod.setdefault(r["id"], {})
        d["kvs"] = kvalifikatsiia_stadii_povna(t)  # стадії (раунд 3, Б) і етап заперечення (раунд 5)
        d["kv"] = kv
        if dz:
            d["kvd"] = dz; st[dz] += 1
        else:
            d.pop("kvd", None); porozh.append(r["id"])
    save(a.dodatky, dod)
    print(f"кваліфікація: з речень про відкриття справи {st['відкриття']}, з висновків органу {st['висновки']}; "
          f"пунктів у тексті не знайдено (лишається реєстр): {len(porozh)}; без тексту (немає файлу на Диску): {len(bez_tekstu)} {bez_tekstu[:10]}")


def cmd_osoby(a):
    """Результати за особами (поле osoby) для рішень ДП і переглядів ВРП; --id — лише ці записи (через кому),
    інакше — записи, яким osoby ще не визначено. Імен у dodatky.json немає — лише «суддя N»."""
    recs = {r["id"]: r for r in load(a.dani, {}).get("rishennia", [])}
    dod = load(a.dodatky, {})
    ids = [i.strip() for i in (a.id or "").split(",") if i.strip()] or \
          [i for i, r in recs.items() if r["o"] != "ВП ВС" and "osoby" not in dod.get(i, {})]
    st = {"ДП": 0, "ВРП": 0, "без тексту": [], "без осіб": []}
    for i in ids:
        r = recs.get(i)
        if not r or r["o"] == "ВП ВС":
            continue
        t = getattr(a, "read_text", tekst)(r, a.teksty)
        if not t:
            st["без тексту"].append(i); continue
        if r["o"] == "ВРП":
            dp = recs.get(r.get("dp") or "")
            td = getattr(a, "read_text", tekst)(dp, a.teksty) if dp else ""
            os_ = poznachky_perehliadu(t, td) if td else []
        else:
            os_ = osoby_publ(rezultaty_osib(t))
        if not os_:
            st["без осіб"].append(i); continue
        d = dod.setdefault(i, {})
        d["osoby"] = os_
        st["ВРП" if r["o"] == "ВРП" else "ДП"] += 1
    save(a.dodatky, dod)
    print(f"osoby: ДП {st['ДП']}, ВРП {st['ВРП']}; без тексту {len(st['без тексту'])} {st['без тексту'][:10]}; "
          f"осіб у резолютивній частині не знайдено {len(st['без осіб'])} {st['без осіб'][:10]}")


def cmd_nazvy(a):
    recs = load(a.dani, {}).get("rishennia", [])
    dod = load(a.dodatky, {})
    n = 0
    for r in recs:
        fid = drive_id(r)
        p = os.path.join(a.teksty, fid + ".txt") if fid else ""
        if r["o"] == "ВП ВС" or not p or not os.path.exists(p):
            continue
        t = open(p, encoding="utf-8", errors="ignore").read()
        nz = nazva(t)
        if nz:
            dod.setdefault(r["id"], {})["t"] = nz; n += 1
        dn = dp_nomer(r, t)
        if dn:
            dod.setdefault(r["id"], {})["dpn"] = dn
    save(a.dodatky, dod)
    print(f"назви з текстів: {n}")


def cmd_pozytsii(a):
    recs = load(a.dani, {}).get("rishennia", [])
    dod = load(a.dodatky, {})
    P = pozytsii(open(a.indeks, encoding="utf-8").read())
    n = 0
    for r in recs:
        if r["o"] != "ВП ВС":
            continue
        ps = []
        for k in (r.get("n", "").lower(), (r.get("pr") or "").lower()):
            for p in P.get(k, []):
                if p not in ps:
                    ps.append(p)
        if ps:
            dod.setdefault(r["id"], {})["poz"] = ps; n += 1
        elif "poz" in dod.get(r["id"], {}):
            del dod[r["id"]]["poz"]
    save(a.dodatky, {k: v for k, v in dod.items() if v})
    print(f"позиції ВП ВС: {n} постанов із позиціями з індексу")


YUR = {"scgc": "статус суддів (дисциплінарні справи)", "adm": "адміністративна", "civ": "цивільна", "gosp": "господарська",
       "krym": "кримінальна", "inshe": "інша"}


def iso_d(s):
    m = re.match(r"(\d{2})\.(\d{2})\.(\d{4})", s or "")
    return f"{m[3]}-{m[2]}-{m[1]}" if m else (s or "")[:10]


def cmd_dajdzhest(a):
    zap = load(a.zapysy, [])
    if not isinstance(zap, list):
        sys.exit("zapysy.json: очікується список записів")
    dp = os.path.join(a.hub, "vpvs", "dajdzhest.json")
    dj = load(dp, {"meta": {}, "p": []})
    by = {x["i"]: x for x in dj.get("p", [])}
    dod_p = os.path.join(a.hub, "ua", "dodatky.json")
    dod = load(dod_p, {})
    novi, ua_rez, propusk = 0, 0, []
    for z in zap:
        if not z.get("doc_id") or not z.get("rez") or z.get("vyd") == "окрема думка":
            propusk.append(z.get("doc_id", "?")); continue
        case = re.sub(r"(?i)990s[cс]g[cс]", "990SCGC", z.get("case", "")).strip()
        d = iso_d(z.get("date", ""))
        rec = {"i": "dg" + str(z["doc_id"]), "dg": 1, "r": 6, "s": "Велика Палата", "y": YUR.get(z.get("grupa"), z.get("grupa", "")),
               "t": "", "h": [], "rb": [], "c": "містить відступ" if z.get("vidstup") else "чинна", "d": d, "ms": case,
               "n": z.get("sut", "").strip(), "x": z["rez"].strip(), "rz": z.get("rezultat", "").strip(),
               "op": iso_d(z.get("oprylyudneno", "")), "vr": z.get("vyd", ""),
               "ds": [[case, d, z.get("provadzhennia", ""), "постанова", str(z["doc_id"])]]}
        if rec["i"] not in by:
            novi += 1
        by[rec["i"]] = rec
        if z.get("grupa") == "scgc" and z.get("vyd") == "повна постанова":
            uid = f"ВП ВС:{case}:{d}"
            if not dod.get(uid, {}).get("rez"):
                dod.setdefault(uid, {})["rez"] = z["rez"].strip(); ua_rez += 1
    dj["p"] = sorted(by.values(), key=lambda x: (x["d"], x["i"]), reverse=True)
    dj["meta"] = {"onovleno": __import__("datetime").date.today().isoformat(), "kilkist": len(dj["p"]),
                  "dzherelo": "дайджест нових постанов Великої Палати ВС за ЄДРСР; короткий зміст — автоматизований"}
    os.makedirs(os.path.dirname(dp), exist_ok=True)
    with open(dp, "w", encoding="utf-8") as f:
        json.dump(dj, f, ensure_ascii=False, separators=(",", ":"))
    if ua_rez:
        save(dod_p, dod)
    print(f"дайджест ВП ВС: нових записів {novi}, усього {len(dj['p'])}; резюме для української вкладки: {ua_rez}; "
          f"пропущено (без резюме чи окрема думка): {len(propusk)}")


def cmd_tekst(a):
    r = next((x for x in load(a.dani, {}).get("rishennia", []) if x["id"] == a.id), None)
    if not r:
        sys.exit(f"Запису {a.id} немає")
    t = tekst(r, a.teksty)
    print(t if t else "! тексту немає (немає файлу на Диску)")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    pd = sp.add_parser("dajdzhest")
    pd.add_argument("--zapysy", required=True)
    pd.add_argument("--hub", required=True)
    for n in ("stjahnennia", "kvalifikatsii", "nazvy", "pozytsii", "tekst", "osoby"):
        p = sp.add_parser(n)
        p.add_argument("--dani", required=True)
        p.add_argument("--teksty", default=os.path.expanduser("~/.cache/ua_teksty"))
        if n != "tekst":
            p.add_argument("--dodatky", required=True)
    sp.choices["stjahnennia"].add_argument("--usi", action="store_true")
    sp.choices["kvalifikatsii"].add_argument("--usi", action="store_true")
    sp.choices["pozytsii"].add_argument("--indeks", required=True)
    sp.choices["tekst"].add_argument("--id", required=True)
    sp.choices["osoby"].add_argument("--id", default="", help="id записів через кому; без нього — усі ДП і ВРП без osoby")
    a = ap.parse_args()
    {"stjahnennia": cmd_stjahnennia, "kvalifikatsii": cmd_kvalifikatsii, "nazvy": cmd_nazvy, "pozytsii": cmd_pozytsii, "tekst": cmd_tekst,
     "dajdzhest": cmd_dajdzhest, "osoby": cmd_osoby}[a.cmd](a)


if __name__ == "__main__":
    main()
