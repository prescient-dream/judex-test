#!/usr/bin/env python3
"""Українська дисциплінарна практика щодо суддів для вкладки ресурсу «Judex» → ua/dani.json.

Автор: В'ячеслав Плескач. Версія 1.13 (20.12.2026, аудит Judex, раунд 5): повтори id — до згортання за ключем
(--poperedni, реєстр постанов ВП ВС, ключі JSON у --dodatky і --poperedni; повтор номера в наборі 16a4fb23 — у звіт);
у доповнюваних рядках реєстру відмінні непорожні зв'язки з ДП (_dp) — конфлікт, що потребує рішення, а відмінні непорожні
назви — окрема позначка «назви відмінні — звірити джерела» (не вважаються помилкою без звірки); погодження skhvalyv —
лише у форматі «власник: погоджено ДД.ММ.РРРР [(…)]», інше непорожнє значення — зупинка (неоднозначне).
Версія 1.12 (20.12.2026, гілка audyt-2-p1; аудит Judex, раунд 3): повтори id реєстру — без
залежності від порядку рядків, суперечливі — лише за погодженим ua_dubli.csv (інакше зупинка до запису файлів); kv — лише
підтверджене відкриття (kvz, kvn, kvd, kvr окремо); rpd окремо від stjd; тип постанови ВП ВС — за текстом, перегляд ухвали
ВРП — процесуальна; pred_org (ВРЮ), predu; списки зв'язків відсортовано; meta.ostannii_akt і meta.prohalyny; вид «Про
внесення подання про звільнення судді» — притягнення за назвою.
Версія 1.11 (20.12.2026, гілка audyt-2-p1; аудит Judex, другий раунд, П1): реєстр виправлень 2
(perenapravyty / obiednaty / zminyty з очікуваним попереднім значенням bulo і погодженням skhvalyv; таблиця перенаправлень
ua/perenapravlennia.json поруч із --out; злиття дублів ВП ВС без втрати тем, результатів і позицій); стягнення ДП — спершу
текст (результати за особами osoby з ua_dodatky.py osoby), набір 305877d5 — лише коли в тексті стягнення немає, з позначкою
stjd «реєстр», розбіжності — у внутрішній звіт (--zvit); вид «змішане» замість «притягнення» для змішаних рішень; ВРП успадковує
стягнення лише за osoby або коли рішення ДП не змішане й має один вид; кваліфікація зі стадією (kvd); тип постанови ВП ВС (pt:
по суті, процесуальна, додаткова, кадрова) і предмет оскарження з позовних вимог (pred; інші номери — «згадано», zg; додаткова
постанова — dod); повтори id у реєстрі — у звіт (--suvoro — помилка); --data-zapusku для відтворюваної збірки; знеособлення —
і прізвища з дефісом після ініціалів («І.П. В.»), перевірка — і форма «І.Б. Прізвище».
Версія 1.10 (20.12.2026; відповідь на зовнішній аудит Judex 20.12.2026, знахідки 1–4, 6, 8, 11):
реєстр виправлень ua_vypravlennia.csv (вилучити хибний запис чи змінити поле — з підставою і джерелом; Реєстр_рішень_ВРП.csv
не правиться: його перебудовують з Диска); звірка записів ДП і ВРП з відкритими даними ВРП (04ccf0ad, 16a4fb23) — запис
без посилання hcj.gov.ua, номера якого в наборах за охоплений ними період немає чи який має там іншу дату, не публікується
(карантин, назва у виводі); стягнення рішень ДП — з офіційного набору 305877d5 (data.gov.ua, «Притягнення до дисциплінарної
відповідальності»), текст рішення — запасне джерело; змішані рішення («про притягнення судді А та відмову у притягненні
судді Б») — вид «притягнення» і позначка zm; вид і результат перераховуються, коли назву уточнено з тексту рішення.
Версія 1.9 (12.12.2026): поле «a» — дата додавання запису на вкладку (переноситься з --poperedni; новим записам — дата запуску), для порядку «Спершу останні додані». Версія 1.8 (08.12.2026): посилань на Google Диск у ua/dani.json немає; окремі думки — лише на hcj.gov.ua: звірені посилання з ua_okremi_dumky.csv, для інших записів — файли «…_od…» набору 16a4fb23; ua_dodatky.py бере ідентифікатори Диска з реєстру.

Джерела (лише загальнодоступні відомості):
  • Реєстр_рішень_ВРП.csv (цей репозиторій) — рішення Дисциплінарних палат по суті і рішення ВРП за скаргами на них;
    стовпці hcj, hcj_file — сторінка й файл акта на hcj.gov.ua (мають перевагу над переліками);
  • переліки актів ВРП 2017–2024 (data.gov.ua, набір 04ccf0ad) — повні назви й посилання на hcj.gov.ua;
  • рішення ВРП з 23.11.2023 (data.gov.ua, набір 16a4fb23) — повніші назви (для ланцюжків), а рішення по суті, яких
    немає в реєстрі (нові або пропущені), додаються з набору: назва, вид, результат за назвою, файл на hcj.gov.ua;
  • кваліфікація (kv) — пункти ч. 1 ст. 106, за якими відкривалася справа, з ua/dodatky.json (ua_dodatky.py kvalifikatsii);
    якщо їх там немає — колонка qual_106 реєстру (лише пункти, які є в ч. 1 ст. 106);
  • реєстр постанов ВП ВС (--vpvs, CSV) і, за наявності, тексти постанов з ЄДРСР (--vpvs-teksty, тека .txt від
    edrsr.py texts) — для ланцюжка «рішення ВРП → постанова ВП ВС»; для постанов без тексту в цьому запуску ланцюжок
    береться з попереднього файлу (--poperedni), тож у планованому запуску досить текстів нових постанов.
Правила: лише рішення по суті щодо суддів (без прокурорів); окремі думки — при основному рішенні; суддя — лише
перша літера прізвища (ініціали лишаються), імен скаржників немає; повні ПІБ з наборів (votingTitle) не беруться.
Перед записом скрипт перевіряє, що в даних немає жодного прізвища з назв файлів реєстру і жодного «Прізвище І.Б.».

  python3 -I ua_dysc.py --vpvs <Реєстр_постанов_ВП_ВС.csv> [--vpvs-teksty <тека>] [--poperedni ua/dani.json]
                        [--utochnennia ua/utochnennia.csv] [--dodatky ua/dodatky.json] [--bez-naboru] --out ua/dani.json
--dodatky — стягнення, позиції ВП ВС і короткий зміст (ua_dodatky.py; резюме — заплановані завдання); рішення ВРП
про залишення без змін успадковує стягнення рішення ДП.
"""
import argparse, collections, csv, hashlib, datetime as dt, glob, json, os, re, sys, types

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrp_vidkryti_dani as vod

HERE = os.path.dirname(os.path.abspath(__file__))
U, L = "А-ЯІЇЄҐ", "а-яіїєґ'’ʼ\\-"
LL = "а-яіїєґ'’ʼ"          # малі літери без дефіса — для прізвища після ініціалів («І.П. Вербицький-Коваль»)
# «Прізвище І.Б.», «Прізвище-Прізвище І. Б.», «Прізвище (Дівоче) І.Б.», «І.Б. Прізвище», «Прізвище Ім'я По-батькові»
SUR = rf"[{U}][{L}]+(?:-[{U}][{L}]+)?"
INI = rf"[{U}]\.\s?[{U}]\.?"
PATR = rf"[{U}][{L}]+(?:ович|евич|івн|ївн|овн|ич)[{L}]*"
ANY = re.compile(rf"(?<![{U}{L}])(?:(?P<s1>{SUR})\s+(?P<n1>[{U}][{L}]+)\s+(?P<p1>{PATR})"
                 rf"|(?P<s2>{SUR})\s+\((?P<m2>{SUR})\)\s+(?P<i2>{INI})"
                 rf"|(?P<s3>{SUR})\s+(?P<i3>{INI})"
                 rf"|(?P<i4>[{U}]\.\s?[{U}]\.)\s?(?P<s4>[{U}][{LL}]{{2,}}(?:-[{U}][{LL}]+)?)(?![{L}{U}]))")
NAME = re.compile(rf"(?<![{U}{L}])({SUR})\s+({INI})")          # для перевірки
NAME_PISLIA = re.compile(rf"(?<![{U}{L}])[{U}]\.\s?[{U}]\.\s?([{U}][{LL}]{{2,}}(?:-[{U}][{LL}]+)?)(?![{L}{U}])")   # «І.П. Прізвище»
FULL = re.compile(rf"(?<![{U}{L}])({SUR})\s+([{U}][{L}]+)\s+({PATR})")
MIS = {"січня": 1, "лютого": 2, "березня": 3, "квітня": 4, "травня": 5, "червня": 6, "липня": 7, "серпня": 8,
       "вересня": 9, "жовтня": 10, "листопада": 11, "грудня": 12}
TEMY = {"T01": "Незгода з рішенням, суддівська помилка, розсуд", "T02": "Строки, затягування, навантаження",
        "T03": "Повний текст рішення, ЄДРСР", "T04": "Етика, поведінка", "T05": "Відвід, неупередженість",
        "T06": "Права учасників, повідомлення", "T07": "Строк притягнення (давність)",
        "T08": "Мотивованість скарги, стандарт доказування", "T09": "Пропорційність стягнення",
        "T10": "Грубе порушення, істотні наслідки (п. 4)", "T11": "Запобіжні заходи, слідчий суддя",
        "T12": "Діти, сімейні спори", "T13": "Апарат суду, помічник, втрата матеріалів",
        "T14": "Мобілізація, відстрочка, виїзд"}
ORG = {"1дп": "Перша Дисциплінарна палата", "2дп": "Друга Дисциплінарна палата", "3дп": "Третя Дисциплінарна палата",
       "ВРП": "Вища рада правосуддя", "ВП ВС": "Велика Палата Верховного Суду"}
NUMRX = re.compile(r"(\d{1,5}/(?:[123]дп|0)/15-\d{2})")


HCJF = "https://hcj.gov.ua/sites/default/files/field/file/"
HCJ_OD = "https://hcj.gov.ua/sites/default/files/field/"

def iso(ddmmyyyy):
    s = (ddmmyyyy or "").strip()
    m = re.match(r"(\d{2})\.(\d{2})\.(\d{4})", s)
    return f"{m[3]}-{m[2]}-{m[1]}" if m else ""


def nnum(s):
    return re.sub(r"\s|№", "", str(s or "")).lower()


def anon(t):
    """Прізвище → перша літера з крапкою; ініціали лишаються («Мамедової Ю.Т.» → «М. Ю.Т.»); повне ім'я → ініціали."""
    def f(m):
        if m["s1"]:
            return f"{m['s1'][0]}. {m['n1'][0]}.{m['p1'][0]}."
        if m["s2"]:
            return f"{m['s2'][0]}. ({m['m2'][0]}.) {m['i2'].replace(' ', '')}"
        if m["s3"]:
            i = m["i3"].replace(" ", "")
            return f"{m['s3'][0]}. {i if i.endswith('.') else i + '.'}"
        return f"{m['i4'].replace(' ', '')} {m['s4'][0]}."
    return ANY.sub(f, t)


def sud_iz(title):
    """Назва суду з «судді … Прізвище І.Б.» (у родовому відмінку, як у назві рішення)."""
    m = re.search(rf"\bсудд(?:і|ів)\s+(.+?)\s+[{U}]\.\s(?:\([{U}]\.\)\s)?[{U}]\.", title)
    if not m:
        return ""
    s = re.sub(r"^(?:до\s+дисциплінарної\s+відповідальності\s+)", "", m[1]).strip(" ,")
    return s if len(s) < 160 and re.search(r"суд", s, re.I) else ""


# Короткий зміст підстав ч. 1 ст. 106 Закону «Про судоустрій і статус суддів» (чинна редакція; для фільтра і резюме)
KV = {"п. 1": "процесуальні порушення під час правосуддя",
      "п. 1 «а»": "відмова в доступі до правосуддя, істотне процесуальне порушення",
      "п. 1 «б»": "немотивованість судового рішення",
      "п. 1 «в»": "порушення гласності й відкритості процесу",
      "п. 1 «г»": "порушення рівності й змагальності сторін",
      "п. 1 «ґ»": "порушення права на захист, прав учасників процесу",
      "п. 1 «д»": "порушення правил відводу (самовідводу)",
      "п. 2": "затягування розгляду, несвоєчасне виготовлення рішення",
      "п. 3": "поведінка, що порочить звання судді",
      "п. 4": "грубе порушення закону з істотними наслідками",
      "п. 5": "розголошення таємниці",
      "п. 6": "неповідомлення про втручання в діяльність судді",
      "п. 7": "неповідомлення про конфлікт інтересів",
      "п. 8": "втручання у здійснення правосуддя іншими суддями",
      "п. 9": "неподання е-декларації",
      "п. 10": "неправдиві відомості в е-декларації",
      "п. 11": "використання статусу судді для вигоди",
      "п. 12": "недоброчесна поведінка, витрати понад доходи",
      "п. 13": "ненадання інформації на вимогу ВККС, ВРП",
      "п. 14": "непроходження навчання чи оцінювання",
      "п. 14-1": "непроходження початкової підготовки",
      "п. 15": "корупційне правопорушення",
      "п. 16": "неподання декларації родинних зв'язків",
      "п. 17": "недостовірні відомості в декларації родинних зв'язків",
      "п. 18": "неподання декларації доброчесності",
      "п. 19": "недостовірні твердження в декларації доброчесності"}


def sud_naz(g):
    """Назва суду з родового відмінка в називний («Печерського районного суду міста Києва» → «Печерський районний суд міста Києва»)."""
    w = g.split()
    if not w:
        return ""
    out, done = [], False
    for x in w:
        if not done:
            lo = x.lower()
            if lo in ("суду",):
                x = x[:-1]; done = True
            elif lo.endswith("ього"):
                x = x[:-4] + "ій"
            elif lo.endswith("ого"):
                x = x[:-3] + "ий"
        out.append(x)
    n = " ".join(out)
    return n[:1].upper() + n[1:]


def sud_rod(n):
    """Назва суду з називного в родовий («Печерський районний суд міста Києва» → «Печерського районного суду міста Києва»)."""
    out, done = [], False
    for x in n.split():
        if not done:
            lo = x.lower()
            if lo == "суд":
                x = x + "у"; done = True
            elif lo.endswith("ій"):
                x = x[:-2] + "ього"
            elif lo.endswith("ий"):
                x = x[:-2] + "ого"
        out.append(x)
    return " ".join(out)


def rezultat(r):
    """Один стандартний результат для фільтра (за органом)."""
    o, v, rz = r["o"], r.get("v", ""), " ".join(r.get("rz") or [])
    if o in ("1дп", "2дп", "3дп"):
        return {"притягнення": "притягнуто до відповідальності", "відмова у притягненні": "відмовлено у притягненні",
                "змішане": "змішане: частину суддів притягнуто, щодо інших відмовлено"}.get(v) \
            or ("притягнуто до відповідальності" if "притягнуто" in rz else "відмовлено у притягненні" if "відмовлено" in rz else "інше")
    if o == "ВРП":
        return {"залишено без змін": "рішення ДП залишено без змін", "скасовано": "рішення ДП скасовано",
                "скасовано частково": "рішення ДП скасовано частково", "змінено": "рішення ДП змінено"}.get(v, "інше")
    dv, org = r.get("dv", ""), r.get("pred_org") or "ВРП"     # орган оскарженого акта: ВРП або ВРЮ (до 2017 року)
    return {"без змін": f"рішення {org} залишено без змін", "скасовано": f"рішення {org} скасовано",
            "скасовано частково": f"рішення {org} скасовано частково", "ухвалу без змін": "ухвалу залишено без змін",
            "ухвалу скасовано": "ухвалу скасовано"}.get(dv, "інше")


def vyd(org, title):
    t = title.lower()
    if org == "ВРП":
        if "залишення без змін" in t: return "залишено без змін"
        if "частков" in t: return "скасовано частково"
        if "скасуванн" in t: return "скасовано"
        if "змін" in t: return "змінено"
        return "інше"
    # змішане рішення («Про притягнення судді А … та відмову у притягненні судді Б») — окреме значення «змішане»
    # (з 1.11; у 1.10 — «притягнення», до 1.10 — відмова, бо «відмову» перевірялася першою; аудит Judex, другий раунд, § 1.1)
    pr, vid = "притягнен" in bez_vidmovy(t), bool(re.search(r"відмов\w*\s+(?:у|в)\s+притягнен", t))
    if pr and vid: return "змішане"
    if pr: return "притягнення"
    if "відмов" in t: return "відмова у притягненні"
    # «Про внесення подання про звільнення судді …» — рішення ДП, яким застосовано стягнення п. 6 ч. 1 ст. 109 Закону
    # «Про судоустрій і статус суддів» (у 2017 р. ДП вносила подання як дисциплінарне стягнення; напр. 1132/1дп/15-17,
    # ВРП 4234/0/15-17 змінювала це рішення як рішення «Про притягнення…»). Правило — за назвою акта, не за стягненням
    # (раунд 3, А.1); назви ВРП «Про звільнення судді … на підставі подання» сюди не потрапляють (org == "ВРП" вище).
    if re.match(r"\s*про\s+внесення\s+подання\s+про\s+звільнення\s+судд", t): return "притягнення"
    return "інше"


def bez_vidmovy(t):
    """Назва без зворотів «відмову у (в) притягненні» — що лишилося «притягнення», те й є притягненням."""
    return re.sub(r"відмов\w*\s+(?:у|в)\s+притягненн\w*", " ", t.lower())


def zmishane(org, title):
    """Рішення ДП і про притягнення одних суддів, і про відмову щодо інших."""
    t = (title or "").lower()
    return org in ("1дп", "2дп", "3дп") and "відмов" in t and "притягнен" in bez_vidmovy(t)


VYPR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ua_vypravlennia.csv")
VYPR_SPYSKY = ("stj", "kv", "rz", "tm")          # поля-списки: значення через «|»
VYPR_ZABORONENI = ("id", "o", "n")
VYPR_DII = ("perenapravyty", "obiednaty", "zminyty")
# з 1.13 (раунд 5): допустимий формат погодження власника; порожнє — не погоджено; інше — неоднозначне (зупинка)
R_POHODZHENO = re.compile(r"^власник: погоджено (\d{2})\.(\d{2})\.(\d{4})(?: \([^()]+\))?$")


def pohodzhennia(v, dzherelo=""):
    """skhvalyv → True (погоджено) / False (порожньо). Будь-яке інше значення («ні», «так», «+», пробіли з текстом,
    дата без «власник: погоджено») — зупинка: погодження має бути однозначним і перевірним."""
    v = (v or "").strip()
    if not v:
        return False
    m = R_POHODZHENO.match(v)
    if m:
        try:
            dt.date(int(m[3]), int(m[2]), int(m[1]))
            return True
        except ValueError:
            pass
    sys.exit(f"{dzherelo}: неоднозначне погодження «{v[:60]}» — допустимо лише «власник: погоджено ДД.ММ.РРРР [(примітка)]» "
             "або порожньо (не погоджено)")


def json_bez_povtoriv(path):
    """JSON-файл, у якому повтор ключа об'єкта — помилка (звичайний json.load мовчки лишає останній)."""
    def hook(pary):
        c = collections.Counter(k for k, _ in pary)
        pv = [k for k, n in c.items() if n > 1]
        if pv:
            raise ValueError(f"повтор ключа {pv[:5]}")
        return dict(pary)
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f, object_pairs_hook=hook)
    except ValueError as e:
        sys.exit(f"{os.path.basename(path)}: {e} — файли не записано")


def znach_khesh(v):
    """Відбиток значення поля для стовпця bulo: «sha256:» + 16 знаків SHA-256 від JSON (ключі впорядковано)."""
    import hashlib
    return "sha256:" + hashlib.sha256(json.dumps(v, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def bulo_zbihaietsia(bulo, v):
    """Чи збігається поточне значення поля з очікуваним попереднім (bulo): «∅» — поля немає чи воно порожнє;
    «sha256:…» — відбиток; інакше — текст (для списків — значення через «|»)."""
    if bulo == "∅":
        return v in (None, "", [])
    if bulo.startswith("sha256:"):
        return znach_khesh(v) == bulo
    if isinstance(v, list):
        return [x.strip() for x in bulo.split("|") if x.strip()] == v
    return (v if v is not None else "") == bulo


def vypravlennia(p=VYPR, nepohodzheni=False):
    """Реєстр виправлень (версія 2, з 20.12.2026; аудит Judex, другий раунд, § 2) → (perenapr, zminy, propushcheno).
    Стовпці: id;dia;pole;bulo;znachennia;do_id;pidstava;dzherelo;data;skhvalyv.
      perenapravyty — запис id не публікується; стара адреса веде на do_id (таблиця перенаправлень із поясненням);
      obiednaty     — те саме, і поля запису id (tm, rz, poz) зливаються з do_id без втрати значень;
      zminyty       — поле pole: bulo (очікуване попереднє значення чи відбиток) → znachennia; «∅» — видалити поле.
    Підстава й джерело обов'язкові. Рядок без skhvalyv (хто погодив) не застосовується, якщо не задано nepohodzheni —
    тоді він застосовується з позначкою «не погоджено» у звіті (тестова гілка)."""
    perenapr, zm, prop = {}, [], []
    if not p or not os.path.exists(p):
        return perenapr, zm, prop
    with open(p, encoding="utf-8-sig") as f:
        riadky = list(csv.DictReader(f, delimiter=";"))
    for k, x in enumerate(riadky, 2):
        x = {a: (b or "").strip() for a, b in x.items() if a}
        i, dia = x.get("id", ""), x.get("dia", "")
        if not i:
            continue
        if not x.get("pidstava") or not x.get("dzherelo"):
            sys.exit(f"{os.path.basename(p)}, рядок {k}: немає підстави чи джерела для {i}")
        if dia not in VYPR_DII:
            sys.exit(f"{os.path.basename(p)}, рядок {k}: невідома дія «{dia}» для {i}")
        pohodzheno = pohodzhennia(x.get("skhvalyv"), f"{os.path.basename(p)}, рядок {k}")
        if not pohodzheno and not nepohodzheni:
            prop.append((i, dia, "не погоджено"))
            continue
        if dia in ("perenapravyty", "obiednaty"):
            if not x.get("do_id"):
                sys.exit(f"{os.path.basename(p)}, рядок {k}: для «{dia}» потрібен do_id")
            perenapr[i] = {"do": x["do_id"], "dia": dia, "prychyna": x["pidstava"], "dzherelo": x["dzherelo"],
                           "data": x.get("data", ""), "pohodzheno": pohodzheno}
        else:
            pole = x.get("pole", "")
            if not pole or pole in VYPR_ZABORONENI:
                sys.exit(f"{os.path.basename(p)}, рядок {k}: заборонене чи порожнє поле для {i}")
            if not x.get("bulo"):
                sys.exit(f"{os.path.basename(p)}, рядок {k}: для «zminyty» потрібне очікуване попереднє значення (bulo)")
            z = x.get("znachennia", "")
            if z == "∅":
                z = None
            elif pole in VYPR_SPYSKY:
                z = [q.strip() for q in z.split("|") if q.strip()]
            elif z.startswith(("{", "[")):
                z = json.loads(z)
            zm.append({"id": i, "pole": pole, "bulo": x["bulo"], "z": z, "prychyna": x["pidstava"], "pohodzheno": pohodzheno})
    return perenapr, zm, prop


PROSYV = re.compile(r"(?:просив|просила|просили|просить|просять|просило)\w*[\s:][^№]{0,400}?№\s*(\d{1,5}/0/15-\d{2})(.{0,220})", re.I)


def normalizuvaty_nomery(s):
    """Номери актів ВРП у тексті постанови (з 1.13, раунд 5 аудиту Judex): кирилична «о»/«О» замість нуля — лише в
    середньому сегменті «N/о/15-РР»; пропущений дефіс «N/0/15РР» → «N/0/15-РР»; пробіли навколо «/» і «-». → (текст, к-сть)."""
    n0 = [0]

    def f(m):
        n0[0] += 1
        return f"{m[1]}/0/15-{m[2]}"
    s = re.sub(r"(?<![\d/])(\d{1,5})\s*/\s*[оО0]\s*/\s*15\s*-?\s*(\d{2})(?!\d)",
               lambda m: f(m) if m[0] != f"{m[1]}/0/15-{m[2]}" else m[0], s)
    return s, n0[0]


R_ZA_DATAMY = re.compile(r"рішення\s+Вищої\s+ради\s+правосуддя\s+від\s+(\d{1,2})\s+([а-яі]+)\s+(\d{4})\s*(?:року|р\.)?,?\s+"
                         r"ухвалене\s+за\s+результатами\s+розгляду\s+скарги\s+на\s+рішення\s+її\s+(Першої|Другої|Третьої)\s+"
                         r"Дисциплінарної\s+палати\s+від\s+(\d{1,2})\s+([а-яі]+)\s+(\d{4})", re.I)
PALATA = {"перш": "1дп", "друг": "2дп", "трет": "3дп"}


def daty_vrp_dp(head):
    """Постанова без номера акта: (дата рішення ВРП, палата, дата рішення ДП) з фрази «рішення Вищої ради правосуддя від …,
    ухвалене за результатами розгляду скарги на рішення її … Дисциплінарної палати від …»; інакше None."""
    m = R_ZA_DATAMY.search(head)
    if not m or m[2].lower() not in MIS or m[6].lower() not in MIS:
        return None
    return (f"{m[3]}-{MIS[m[2].lower()]:02d}-{int(m[1]):02d}", PALATA[m[4].lower()[:4]],
            f"{m[7]}-{MIS[m[6].lower()]:02d}-{int(m[5]):02d}")


def kandydaty_za_datamy(daty, rec, head=""):
    """Кандидати ВРП за датою рішення ВРП, палатою й датою рішення ДП (зв'язок dp запису ВРП або назва ВРП з датою ДП);
    кілька — звуження за судом (основа назви суду ВРП у тексті постанови). → список id."""
    dv, pal, dd = daty
    dpd = {r["id"] for r in rec.values() if r["o"] == pal and r.get("d") == dd}
    y, mo, dn = dd.split("-")
    mis_r = next(k for k, v in MIS.items() if v == int(mo))
    fraza = re.compile(rf"від\s+0?{int(dn)}\s+{mis_r}\s+{y}", re.I)
    kand = [r["id"] for r in rec.values() if r["o"] == "ВРП" and r.get("d") == dv
            and (r.get("dp") in dpd or (pal[0] in "123" and ("Перш" if pal == "1дп" else "Друг" if pal == "2дп" else "Трет") in (r.get("_full") or "")
                                         and fraza.search(r.get("_full") or "")))]
    if len(kand) > 1 and head:
        za_sudom = [i for i in kand if (s := (rec[i].get("s") or "").split()) and len(s[0]) > 5 and s[0][:-3] in head]
        if len(za_sudom) == 1:
            return za_sudom
    return sorted(kand)


def dodaty_vp(v, rid):
    """Зв'язок рішення ВРП із постановою ВП ВС (з 1.13): друга постанова щодо того самого рішення ВРП не перезаписує першу —
    vp стає списком (tabs.js і tekst.py приймають і рядок, і список)."""
    stare = v.get("vp")
    if not stare or stare == rid:
        v["vp"] = rid
    else:
        v["vp"] = sorted(set((stare if isinstance(stare, list) else [stare]) + [rid]))


def predmet_oskarzhennia(head):
    """Номер акта ВРП, який оскаржено (з позовних вимог: «просив визнати протиправним … рішення … № N/0/15-РР»); інакше ""."""
    m = PROSYV.search(head)
    return m[1] if m else ""


def rezolutyvna_vs(txt):
    """Резолютивна частина постанови чи ухвали ВС: текст після останнього «постановила» / «ухвалила»."""
    t = re.sub(r"\s+", " ", txt or "")
    m = list(re.finditer(r"(?i)п\s*о\s*с\s*т\s*а\s*н\s*о\s*в\s*и\s*л\s*а|у\s*х\s*в\s*а\s*л\s*и\s*л\s*а", t))
    return t[m[-1].end():m[-1].end() + 1500].lower() if m else ""


def rezolutyvna_vs_oryhinal(txt):
    """Резолютивна частина з регістром і нумерацією як у тексті (до 3000 знаків після останнього «постановила»)."""
    t = re.sub(r"\s+", " ", txt or "")
    m = list(re.finditer(r"(?i)п\s*о\s*с\s*т\s*а\s*н\s*о\s*в\s*и\s*л\s*а|у\s*х\s*в\s*а\s*л\s*и\s*л\s*а", t))
    return t[m[-1].end():m[-1].end() + 3000] if m else ""


def pr_typ(r, txt=""):
    """Тип постанови ВП ВС для вкладки (аудит Judex, другий раунд, рішення № 4/9) → (тип, звідки):
    «по суті» — дисциплінарне рішення ВРП переглянуто по суті; «процесуальна» — повернення, відмова у відкритті,
    перегляд ухвали; «додаткова» — додаткова постанова (судові витрати); «кадрова» — звільнення, подання, призначення.
    Основна кількість на вкладці — лише «по суті»; решта — окремим фільтром, запис і адреса зберігаються."""
    t0, rz, dv = (r.get("t") or "").lower(), " ".join(r.get("rz") or []).lower(), r.get("dv") or ""
    if txt:
        rez = rezolutyvna_vs(txt)
        if re.search(r"додатков\w*\s+(?:судов\w*\s+рішенн|постанов)", rez):
            return "додаткова", "текст"
        head = re.sub(r"\s+", " ", txt[:20000])
        m = PROSYV.search(head)
        if m and re.search(r"звільненн|призначенн|поданн", m[2], re.I) and not re.search(r"дисциплінарн", m[2], re.I):
            return "кадрова", "текст"
        if re.search(r"відмовити у відкритті|повернути|залишити без розгляду|закрити провадження", rez[:600]) \
                or re.search(r"ухвал\w* касаційного|ухвал\w*\s+(?:вищої\s+ради\s+правосуддя|врп)\b", rez[:600]):   # перегляд ухвали ВРП (раунд 3)
            return "процесуальна", "текст"
        return "по суті", "текст"
    if "додатков" in rz:
        return "додаткова", "реєстр"
    # тема реєстру «Звільнення…» не означає кадрового спору: це й подання про звільнення як дисциплінарне стягнення
    # (11-233сап18 — перегляд дисциплінарного рішення ВРП; раунд 3) — «кадрова» лише за текстом
    if t0.startswith(("повернення", "відмова у відкритті")) or "повернено" in rz or "відмовлено у відкритті" in rz \
            or "ухвал" in rz or dv.startswith("ухвалу"):
        return "процесуальна", "реєстр"
    return "по суті", "реєстр"


def kvaliv(r, x):
    """Кваліфікація за стадіями (з 20.12.2026, раунд 3 аудиту, Б) — окремі поля від витягу до сайту:
    kv  — підстава відкриття, підтверджена текстом (лише вона йде у фільтр «підстава відкриття»);
    kvz — пункти, згадані в мотивуванні (не означає «встановлено», потребує звірки);
    kvnv — пункти, за якими у відкритті справи відмовлено; kvnr — пункти, щодо яких після розгляду ознак не встановлено;
    kvnn — заперечення без визначеної стадії (з раунду 5 замість єдиного kvn; старі kvs без "etap" — усе в kvnn);
    пункт може бути і в kv, і в kvnr (відкрито, а після розгляду ознак не встановлено);
    kvr — пункти з реєстру, стадія невідома (тексту не опрацьовано). kvd — звідки kv: «відкриття» або порожньо."""
    sfx = lambda xs: [p + " ч. 1 ст. 106" for p in xs or [] if p in KV]
    r["kvnv"], r["kvnr"], r["kvnn"] = [], [], []
    if x.get("kvs"):
        st = x["kvs"]
        r["kv"], r["kvz"] = sfx(st.get("vidkryttia")), sfx(st.get("zgadano"))
        etap = st.get("etap") or {}
        for pnkt in st.get("vidkhyleno") or []:
            pole = {"відмова у відкритті": "kvnv", "після розгляду": "kvnr"}.get(etap.get(pnkt), "kvnn")
            r[pole] += sfx([pnkt])
    elif x.get("kvd") == "відкриття":
        r["kv"], r["kvz"] = sfx(x["kv"]), []
    else:                            # старий запис: пункти з висновків органу без розбору заперечень
        r["kv"], r["kvz"] = [], sfx(x["kv"])
    r.pop("kvr", None); r.pop("kvn", None)
    r["kvd"] = "відкриття" if r["kv"] else ""
    for k in ("kvz", "kvnv", "kvnr", "kvnn"):
        if not r[k]:
            r.pop(k)


def prohalyny(nabir, nabir_do):
    """Відомі прогалини джерел: ua_prohalyny.csv (дата;opys;dzherelo) + автоматично — набір 16a4fb23 закінчується днем
    nabir_do (рішення пізніших днів ще не надійшли)."""
    out = []
    p = os.path.join(HERE, "ua_prohalyny.csv")
    if os.path.exists(p):
        out = [{k: (v or "").strip() for k, v in x.items() if k} for x in csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";")]
    if nabir_do:
        out.append({"data": f"після {nabir_do}", "opys": "рішення ДП і ВРП пізніших днів у відкритих даних ВРП ще не оприлюднено",
                    "dzherelo": "data.gov.ua 16a4fb23"})
    return out


def pidpys_riadka(x):
    """Підпис рядка реєстру (не залежить від його місця у файлі): SHA-256 від значущих стовпців, 12 знаків."""
    import hashlib
    k = "|".join((x.get(c) or "").strip() for c in ("org", "number", "date", "about", "result", "qual_106", "title", "hcj"))
    return hashlib.sha256(k.encode("utf-8")).hexdigest()[:12]


def dubli_tablytsia(p):
    out = {}
    if p and os.path.exists(p):
        for x in csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"):
            x = {k: (v or "").strip() for k, v in x.items() if k}
            if x.get("id"):
                if not x.get("pidpys") or not x.get("pidstava") or not x.get("dzherelo"):
                    sys.exit(f"{os.path.basename(p)}: для {x['id']} потрібні pidpys, pidstava і dzherelo")
                if x["id"] in out:
                    sys.exit(f"{os.path.basename(p)}: повтор id {x['id']} у таблиці рішень")
                x["skhvalyv"] = "так" if pohodzhennia(x.get("skhvalyv"), f"{os.path.basename(p)}, {x['id']}") else ""
                out[x["id"]] = x
    return out


def zapysaty_dubli(teka, dubli_id):
    os.makedirs(teka, exist_ok=True)
    with open(os.path.join(teka, "dubli_id.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["id", "riadkiv", "stan", "vybrano", "kandydaty", "riznytsia", "pidstava", "nazvy_rizni", "dp_rizni"])
        for x in sorted(dubli_id, key=lambda x: x["id"]):
            w.writerow([x["id"], x["riadkiv"], x["stan"], x["vybrano"], x.get("kandydaty", ""), x["riznytsia"], x["pidstava"],
                        x.get("nazvy_rizni", ""), x.get("dp_rizni", "")])


def rozviazaty_dubli(kandydaty, rishennia_dubliv, nepohodzheni=False, avtomatychno=False):
    """Повтори id реєстру (з 1.13 — окрема функція для тестів) → (rec, dubli_id, nerozviazani). Однаковий зміст —
    злиття тем; доповнення (у кожному з полів d, rz, kv, hcj, hcjf, _dp значення однакові або в одному з рядків порожні) —
    той самий акт, відмінні непорожні назви позначаються окремо; інакше — лише за таблицею рішень ua_dubli.csv (погоджено)
    або, у тестовому запуску, за детермінованим правилом."""
    rec, dubli_id = {}, []
    nerozviazani = []
    for i, kk in kandydaty.items():
        rule = rishennia_dubliv.get(i)
        if rule and (rule.get("kandydaty") or rule.get("skhvalyv")):
            expected = sorted((rule.get("kandydaty") or "").split())
            actual = sorted(q["_pidpys"] for q in kk)
            if not expected or expected != actual or rule.get("pidpys") not in actual:
                nerozviazani.append(i)
                dubli_id.append({"id": i, "riadkiv": len(kk), "stan": "склад кандидатів змінився або не заданий",
                                 "vybrano": "", "kandydaty": " ".join(actual), "riznytsia": "потрібна повторна звірка",
                                 "pidstava": "", "nazvy_rizni": "", "dp_rizni": ""})
                continue
        if len(kk) == 1:
            rec[i] = kk[0]
            continue
        kk = sorted(kk, key=lambda r: r["_pidpys"])
        odnakovi = len({(r["d"], r["_full"], tuple(r["rz"]), tuple(r["kv"]), r.get("_dp"), r.get("hcj"), r.get("hcjf")) for r in kk}) == 1
        if odnakovi:
            r = dict(kk[0]); r["tm"] = list(dict.fromkeys(t for q in kk for t in q["tm"]))
            rec[i] = r
            dubli_id.append({"id": i, "riadkiv": len(kk), "stan": "однаковий зміст — злито", "vybrano": r["_pidpys"],
                             "riznytsia": "", "pidstava": "", "nazvy_rizni": "", "dp_rizni": ""})
            continue
        # доповнювані рядки: у кожному з полів d, rz, kv, hcj значення однакові або в одному з рядків порожні (копія акта
        # в іншій теці без дати чи результату) — той самий акт; основа — рядок з датою (посиланням), порожні поля — з інших
        # з 1.13 (раунд 5): відмінні непорожні зв'язки з ДП (_dp) — не доповнення, а конфлікт (потрібне рішення)
        dop = all(len({str(q.get(pole)) for q in kk if q.get(pole)}) <= 1 for pole in ("d", "rz", "kv", "hcj", "hcjf", "_dp"))
        nazvy_rizni = len({q["_full"] for q in kk if q.get("_full")}) > 1
        if dop:
            r = dict(sorted(kk, key=lambda q: (not q.get("d"), not q.get("hcj"), q["_pidpys"]))[0])
            for q in kk:
                for pole in ("d", "rz", "kv", "hcj", "hcjf", "s", "_dp"):
                    if not r.get(pole) and q.get(pole):
                        r[pole] = q[pole]
            r["tm"] = list(dict.fromkeys(t for q in kk for t in q["tm"]))
            rec[i] = r
            dubli_id.append({"id": i, "riadkiv": len(kk),
                             "stan": "доповнення — той самий акт, суперечливих значень немає"
                                     + ("; назви відмінні — звірити джерела" if nazvy_rizni else ""),
                             "vybrano": r["_pidpys"], "kandydaty": " ".join(q["_pidpys"] for q in kk),
                             "nazvy_rizni": 1 if nazvy_rizni else "",
                             "dp_rizni": "",
                             "riznytsia": "; ".join(f"{pole}: " + " | ".join(str(q.get(pole) or "∅") for q in kk)
                                                    for pole in ("d", "rz", "kv", "hcj", "_dp") if len({str(q.get(pole)) for q in kk}) > 1)
                                          + ("; назва: " + " | ".join(hashlib.sha256(q["_full"].encode()).hexdigest()[:8] for q in kk)
                                             if nazvy_rizni else ""),
                             "pidstava": "основа — рядок з датою; порожні поля доповнено з іншого рядка; теми об'єднано"})
            continue
        riznytsia = "; ".join(f"{pole}: " + " | ".join(str(q.get(pole) or "∅") for q in kk)
                              for pole in ("d", "rz", "kv", "hcj", "_dp") if len({str(q.get(pole)) for q in kk}) > 1)
        riznytsia += ("; назва: " + " | ".join(hashlib.sha256(q["_full"].encode()).hexdigest()[:8] for q in kk)
                      if len({q["_full"] for q in kk}) > 1 else "")
        rozv = rishennia_dubliv.get(i)
        if rozv and any(q["_pidpys"] == rozv["pidpys"] for q in kk):
            r = next(q for q in kk if q["_pidpys"] == rozv["pidpys"])
            stan = "за таблицею рішень" + ("" if rozv["skhvalyv"] else " (не погоджено)")
            if not rozv["skhvalyv"] and not nepohodzheni:
                if avtomatychno:
                    r = sorted(kk, key=lambda q: (not q.get("hcj"), not q.get("d"), q["_pidpys"]))[0]
                    stan = "автоматично (тестовий запуск; рішення в таблиці не погоджено)"
                else:
                    nerozviazani.append(i); stan = "рішення в таблиці не погоджено"
        elif avtomatychno:
            r = sorted(kk, key=lambda q: (not q.get("hcj"), not q.get("d"), q["_pidpys"]))[0]
            stan = "автоматично (тестовий запуск)"
        else:
            r = None; stan = "не розв'язано"
            nerozviazani.append(i)
        if r:
            rec[i] = r
        dubli_id.append({"id": i, "riadkiv": len(kk), "stan": stan, "vybrano": r["_pidpys"] if r else "",
                         "kandydaty": " ".join(q["_pidpys"] for q in kk), "riznytsia": riznytsia,
                         "nazvy_rizni": 1 if nazvy_rizni else "",
                         "dp_rizni": 1 if len({q.get("_dp") for q in kk if q.get("_dp")}) > 1 else "",
                         "pidstava": (rozv or {}).get("pidstava", "")})
    return rec, dubli_id, nerozviazani


def zvirka_z_naboramy(rec, ofits, mezhi):
    """Записи ДП і ВРП без посилання на hcj.gov.ua, які не підтверджуються відкритими даними ВРП → {id: причина}.
    ofits — {номер (nnum): {дати ISO}} з переліків 04ccf0ad і набору 16a4fb23; mezhi — [(з, по)] періоди, які вони охоплюють.
    Запис із датою поза цими періодами не перевіряється (набір ще не оновився); запис із посиланням hcj — теж (прогалини наборів)."""
    out = {}
    for i, r in rec.items():
        if r["o"] not in ("1дп", "2дп", "3дп", "ВРП") or r.get("hcj") or r.get("hcjf"):
            continue
        d = r.get("d") or ""
        if d and not any(a <= d <= b for a, b in mezhi):
            continue
        dd = ofits.get(nnum(r["n"]))
        if not dd:
            out[i] = "номера немає у відкритих даних ВРП"
        elif d not in dd:
            out[i] = "у відкритих даних ВРП цей номер має іншу дату (" + ", ".join(sorted(x for x in dd if x)) + ")"
    return out


def stiahnennia_naboru(onovyty=False):
    """Набір 305877d5 → ({номер рішення ДП (nnum): [(дата ISO, вид)]}, дата оновлення ресурсу); недоступний — (None, "").
    Вид — у словнику вкладки (ua_dodatky.klas): «попередження», «догана», «сувора догана», «подання про звільнення»…"""
    import ua_dodatky as ud
    try:
        path, r = vod.resource("prytiahnennia", "JSON", onovyty)
        d = json.load(open(path, encoding="utf-8-sig"))
    except (Exception, SystemExit) as e:
        print(f"! набір стягнень 305877d5 недоступний ({type(e).__name__}) — стягнення лише з текстів рішень")
        return None, ""
    out = {}
    for x in d:
        n = nnum(vod.pole(x, "Номер рішення"))
        k = ud.klas(vod.pole(x, "Вид дисциплінарного стягнення"))
        if n and k:
            out.setdefault(n, []).append((iso(vod.pole(x, "Дата прийняття рішення")), k))
    return out, (r.get("last_modified") or "")[:10]


def merit(org, title):
    """Рішення по суті щодо судді (а не процесуальне чи щодо прокурора) — за назвою з набору 16a4fb23."""
    t = title.lower()
    if "прокурор" in t:
        return False
    if org == "ВРП":
        return bool(re.match(r"про (залишення без змін|скасування|зміну|часткове скасування)[^.]{0,40}рішення[^.]{0,80}"
                             r"дисциплінарної палати", t))
    return bool(re.match(r"про (притягнення|відмову (у|в) притягнен)", t))


REZ = {"притягнення": "притягнуто до відповідальності", "відмова у притягненні": "відмовлено у притягненні",
       "змішане": "притягнуто частину суддів; щодо інших відмовлено у притягненні",
       "залишено без змін": "рішення ДП залишено без змін", "скасовано": "рішення ДП скасовано",
       "скасовано частково": "рішення ДП скасовано частково", "змінено": "рішення ДП змінено"}


def kval(q):
    """Пункти ч. 1 ст. 106 з реєстру; пункти, яких у статті немає (пункт іншого акта, помилка розбору), відкидаються."""
    out = []
    for p in [x.strip() for x in (q or "").split(";") if x.strip()]:
        if p in KV:
            out.append(p + " ч. 1 ст. 106")
        else:
            KV_POZA.add(p)
    return out


KV_POZA = set()


def vp_z_lanc(t0, dzh):
    """Назва постанови ВП ВС з предмета реєстру і назви рішення ДП (ВРП) за ланцюжком:
    «Відмову у притягненні» + «Про відмову у притягненні … судді Х суду Ф. А.Б. …» → «Відмова у притягненні судді Х суду Ф. А.Б. до дисциплінарної відповідальності»."""
    pr = re.sub(r"\s+", " ", t0 or "").strip().lower()
    t = dzh.get("t", "")
    if not t or t.endswith("…"):
        return ""
    m = re.search(r"\b(судд(?:і|ю|ів)\s.+?)(?=\s+до\s+дисциплінарної\s+відповідальності|\s+з\s+посади|,?\s+у\s+зв[’']язку|,?\s+на\s+підставі|$)", t)
    if not m:
        return ""
    sud = re.sub(r"^суддю", "судді", m[1])
    sud = re.split(r",?\s+(?:та|і)\s+(?:припинення|закриття)\b|,\s*(?:відмову|відмова|закриття|притягнення|припинення)\b", sud)[0].rstrip(" ,")
    sud = re.sub(r"(судд(?:і|ів)\s+)(?!до\s|з\s|у\s|в\s)([а-яіїєґ])", lambda q: q[1] + q[2].upper(), sud)
    if re.search(r",\s*відряджен\w+\s", sud) and not sud.endswith(")"):
        sud += ","                       # відокремлений зворот «, відрядженої до … суду,» закривається комою
    if not pr or pr.startswith("притягнення"):
        if re.search(r"\bпро\s+відмову\s+у\s+притягненні", t, re.I) and not pr:
            return f"Відмова у притягненні {sud} до дисциплінарної відповідальності"
        return f"Притягнення {sud} до дисциплінарної відповідальності"
    if pr.startswith(("відмову у притягненні", "відмова у притягненні")):
        return f"Відмова у притягненні {sud} до дисциплінарної відповідальності"
    if pr.startswith(("звільнення", "переведення", "тимчасове відсторонення")):
        return f"{t0.strip()[:1].upper()}{t0.strip()[1:]} {sud}"
    return ""


def judex_origin(vypravlennia, dubli, test=False):
    import hashlib
    def digest(path):
        with open(path, "rb") as stream:
            return hashlib.sha256(stream.read()).hexdigest()
    return {"mode": "test" if test else "production",
            "vypravlennia": digest(vypravlennia), "dubli": digest(dubli)}


def zviryty_dp(rec):
    """Дві адресні відповідності за реєстром ВРП. Зміна входів потребує звірки."""
    for vid, date, url, raw, did, dd, du in (
        ("ВРП:1127/0/15-19", "2019-04-11", "10725", "3658/3дп/15-18", "1дп:3658/1дп/15-18", "2018-11-30", "155"),
        ("ВРП:3437/0/15-18", "2018-11-08", "19598", "2356/2дп/15-17", "2дп:2356/2дп/15-18", "2018-07-23", "125"),
    ):
        v = rec.get(vid)
        if not v:
            continue
        d = rec.get(did, {})
        base = "https://hcj.gov.ua/doc/doc/"
        num = did.split(":")[1]
        if (v.get("d") != date or v.get("hcj") != base + url or v.get("_dp") not in (raw, num)
                or d.get("d") != dd or d.get("hcj") != base + du or d.get("n") != num
                or any(x.get("o") != "ВРП" and x is not d and nnum(x["n"]) in (nnum(raw), nnum(num))
                       for x in rec.values())):
            sys.exit(f"{vid}: повторно звірити предмет перегляду ДП")
        if v["_dp"] == raw:
            v["dpn_source"] = raw
            v["_dp"] = num


def testovyi_vypusk(a):
    """Прапорці тесту та позначки у вхідних реєстрах поширюються на обидва файли."""
    if a.nepohodzheni or a.dubli_avtomatychno:
        return True
    for path in (a.vypravlennia, a.dubli):
        if path and os.path.isfile(path):
            with open(path, encoding="utf-8-sig", newline="") as src:
                if any("синтетичн" in (r.get("skhvalyv") or "").casefold()
                       for r in csv.DictReader(src, delimiter=";")):
                    return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reiestr", default=os.path.join(HERE, "Реєстр_рішень_ВРП.csv"))
    ap.add_argument("--vpvs", required=True, help="Реєстр_постанов_ВП_ВС.csv")
    ap.add_argument("--vpvs-teksty", default="", help="тека з текстами постанов (edrsr.py texts), для ланцюжків")
    ap.add_argument("--utochnennia", default="", help="CSV: id;pole;znachennia — ручні уточнення")
    ap.add_argument("--poperedni", default="", help="попередній ua/dani.json: ланцюжки ВРП → ВП ВС для постанов без тексту")
    ap.add_argument("--dodatky", default="", help="ua/dodatky.json: stj, poz, rez за id запису")
    ap.add_argument("--bez-naboru", action="store_true", help="не додавати рішень, яких немає в реєстрі, з набору 16a4fb23")
    ap.add_argument("--out", required=True)
    ap.add_argument("--onovyty", action="store_true", help="наново завантажити набори data.gov.ua")
    ap.add_argument("--vypravlennia", default=VYPR, help="реєстр виправлень (типово ua_vypravlennia.csv поруч зі скриптом)")
    ap.add_argument("--bez-stiahnen-naboru", action="store_true", help="не брати стягнення з набору 305877d5")
    ap.add_argument("--nepohodzheni", action="store_true",
                    help="застосувати й рядки реєстру виправлень без skhvalyv (лише тестова гілка; у звіті — «не погоджено»)")
    ap.add_argument("--data-zapusku", default="", help="дата запуску РРРР-ММ-ДД (поле «a» і meta.onovleno); типово — сьогодні. "
                    "Для відтворюваної збірки: дві збірки з тими самими вхідними даними й датою дають той самий файл")
    ap.add_argument("--zvit", default="", help="тека внутрішніх звітів (конфлікти стягнень, злиття, дублікати id); "
                    "не публікується — не задавати теку сайту")
    ap.add_argument("--dubli", default=os.path.join(HERE, "ua_dubli.csv"), help="таблиця рішень щодо повторів id у реєстрі")
    ap.add_argument("--dubli-avtomatychno", action="store_true",
                    help="лише тестовий запуск: нерозв'язаний повтор id — за детермінованим правилом, а не помилка")
    a = ap.parse_args()
    initial_origin = judex_origin(a.vypravlennia, a.dubli)
    test_only = testovyi_vypusk(a)
    na = types.SimpleNamespace(onovyty=a.onovyty)

    reg = list(csv.DictReader(open(a.reiestr, encoding="utf-8-sig")))
    perenapr, zminy, vypr_prop = vypravlennia(a.vypravlennia, a.nepohodzheni)
    vyl = perenapr                  # записи, що не публікуються (перенаправлення чи злиття) — {id: {do, dia, prychyna, …}}
    vyl_zastosovano = []
    obied = {}                      # записи для злиття (dia obiednaty): id → запис, зливається з do після доповнень
    dubli_id = []                   # повтори id у реєстрі: (id, той самий зміст?)
    data_zapusku = a.data_zapusku or dt.date.today().isoformat()
    # повні назви й посилання: переліки 2017–2024 і набір рішень з 23.11.2023
    xl = {}
    for x in vod.xlsx_lists(na, single=False):
        d = x.get("date")
        d = d.strftime("%Y-%m-%d") if hasattr(d, "strftime") else str(d or "")[:10]
        xl[(nnum(x.get("number")), d)] = x
    js = {}
    nabir = vod.load_json(na)
    nabir_do = max((x["day"] for x in nabir), default="")      # останній день голосувань у наборі 16a4fb23
    for x in nabir:
        k = (nnum(x["decisionNum"]), x["day"])
        if len(x.get("title") or "") > len((js.get(k) or {}).get("title") or ""):
            js[k] = x
    js_num = {}                                                 # той самий набір за номером — файли texts (день буває порожнім)
    for x in nabir:
        js_num.setdefault(nnum(x["decisionNum"]), []).append(x)

    def hcj_faily(n, d, od):
        """Файли акта на hcj.gov.ua з набору 16a4fb23: дата — з назви файла («2764_23.09.2024.docx»)."""
        out = []
        for x in js_num.get(n, []):
            for f in x.get("texts") or []:
                if ("_od" in f) != od or f in out:
                    continue
                m = re.match(r"\d+_(\d{2}\.\d{2}\.\d{4})", f)
                if (m and iso(m[1]) == d) or (not d and not m and len(js_num[n]) == 1):
                    out.append(f)
        return out

    surnames = set()      # прізвища з назв файлів — для перевірки знеособлення
    for x in reg:
        m = re.match(r"\d+_\d{2}\.\d{2}\.\d{4}_(?:od_)?(.+?)(?:\.\w+)?$", x.get("title") or "")
        if m:
            for w in re.findall(rf"[{U}][{L}]{{3,}}", m[1]):
                if w not in ("Про", "Рішення", "Окрема", "Думка", "Залишення", "Скасування", "Зміна"):
                    surnames.add(w)

    rec, dumky, skip = {}, [], {"прокурори": 0, "без органу": 0}
    kandydaty = {}
    for x in reg:
        f = (x.get("folder") or "").lower()
        if "прокурор" in f:
            skip["прокурори"] += 1
            continue
        if "окремі думки" in f:
            dumky.append(x)
            continue
        org = x["org"] if x["org"] in ("1дп", "2дп", "3дп", "ВРП") else ""
        if not org:        # орган не зазначено — за номером рішення
            m = re.search(r"/([123]дп|0)/", x.get("number") or "")
            org = ("ВРП" if m[1] == "0" else m[1]) if m else ""
        if not org:
            skip["без органу"] += 1
            continue
        d = iso(x["date"])
        n = nnum(x["number"])
        xx, jj = xl.get((n, d)) or {}, js.get((n, d)) or {}
        titles = [x.get("about") or "", str(xx.get("title") or ""), jj.get("title") or ""]
        full = max(titles, key=len).strip()
        cut = full and not re.search(rf"(відповідальності|провадження|справи|рішення|нього|неї|них|суду|\)|[{U}]\.\s?[{U}]\.)\s*\.?$", full)
        title = anon(re.sub(r"\s+", " ", full)) + ("…" if cut else "")
        title = re.sub(r",?\s*скаржни\w*\b.*$", "", title)          # імен скаржників у назві не буває
        if title.startswith("Про засідання"):           # назва з порядку денного — замінюємо описом рішення
            sj = re.search(rf"суддя ([{U}]\. [{U}]\.[{U}]\.)", title)
            kh = f"судді {sj[1]} " if sj else "судді "
            title = (f"Про притягнення {kh}до дисциплінарної відповідальності" if "притягнуто" in (x.get("result") or "")
                     else f"Рішення щодо {kh.strip()}")
        if not full:
            title = f"Рішення: {ORG[org]}, № {x['number']}"
        r = {
            "id": f"{org}:{x['number']}", "o": org, "d": d, "n": x["number"], "t": title,
            "s": sud_naz(sud_iz(anon(full))) if org != "ВРП" else "",
            "v": vyd(org, full), "rz": list(dict.fromkeys(re.sub(r"^ВРП:\s*", "", p.strip()) for p in (x.get("result") or "").split(";") if p.strip())),
            "kv": kval(x.get("qual_106")), "tm": (x.get("topics") or "").split(),
            # посилання на hcj.gov.ua: стовпці реєстру (hcj, hcj_file), інакше — переліки 2017–2024
            "hcj": x.get("hcj") or str(xx.get("url") or ""),
            "hcjf": x.get("hcj_file") or str(xx.get("link") or ""),
            "od": [], "_full": full,
        }
        if org == "ВРП":
            m = NUMRX.search(" ".join(titles))
            r["_dp"] = m[1] if m and "дп" in m[1] else ""
            r["s"] = sud_naz(sud_iz(anon(full)))
        r["zm"] = 1 if zmishane(org, full) else ""
        if r["id"] in vyl:         # реєстр виправлень: хибний запис (палата чи номер не ті) — не публікується
            vyl_zastosovano.append(r["id"])
            continue
        r["_pidpys"] = pidpys_riadka(x)
        kandydaty.setdefault(r["id"], []).append(r)
    # повтори id у реєстрі (з 20.12.2026, раунд 3 аудиту): вибір не залежить від порядку рядків. Однаковий зміст —
    # злиття тем; різний — лише за таблицею рішень ua_dubli.csv (id;pidpys;pidstava;dzherelo;skhvalyv) або, у тестовому
    # запуску з --dubli-avtomatychno, за детермінованим правилом (є посилання hcj → є дата → менший підпис).
    # Нерозв'язаний конфлікт — помилка до запису будь-якого файла.
    rec_d, dubli_id_d, nerozviazani = rozviazaty_dubli(kandydaty, dubli_tablytsia(a.dubli), a.nepohodzheni, a.dubli_avtomatychno)
    rec.update(rec_d); dubli_id.extend(dubli_id_d)
    if nerozviazani:
        if a.zvit:
            zapysaty_dubli(a.zvit, dubli_id)
        sys.exit(f"повтор id у реєстрі з різним змістом без погодженого рішення: {nerozviazani} — файли не записано "
                 f"(рішення — у ua_dubli.csv; для тестового запуску --dubli-avtomatychno)")
    # рішення по суті з набору 16a4fb23, яких немає в реєстрі (нові після останнього поповнення або пропущені)
    z_naboru = 0
    z_naboru_nomery, povtory_naboru = {}, []
    if not a.bez_naboru:
        v_reiestri = {nnum(r["n"]) for r in rec.values()} | {nnum(x["number"]) for x in reg}
        for x in nabir:
            t0 = re.sub(r"\s+", " ", x.get("title") or "").strip()
            org = (x.get("org") or "").lower() if x.get("org") != "ВРП" else "ВРП"
            n = nnum(x["decisionNum"])
            if org not in ORG or org == "ВП ВС" or not merit(org, t0):
                continue
            if n in v_reiestri:
                if n in z_naboru_nomery and z_naboru_nomery[n] != x["day"]:    # з 1.13: другий акт з тим самим номером у наборі
                    povtory_naboru.append(f"{x['decisionNum']}: {z_naboru_nomery[n]} | {x['day']}")
                continue
            if f"/{'0' if org == 'ВРП' else org}/" not in x["decisionNum"]:     # номер суперечить органу — помилка набору
                skip["номер не відповідає органу"] = skip.get("номер не відповідає органу", 0) + 1
                continue
            v_reiestri.add(n)
            z_naboru_nomery[n] = x["day"]
            fl = [f for f in (x.get("texts") or []) if "_od" not in f]
            r = {"id": f"{org}:{x['decisionNum']}", "o": org, "d": x["day"], "n": x["decisionNum"],
                 "t": anon(t0), "s": sud_naz(sud_iz(anon(t0))), "v": vyd(org, t0), "rz": [REZ.get(vyd(org, t0), "")] if REZ.get(vyd(org, t0)) else [],
                 "kv": [], "tm": [], "hcj": "", "hcjf": HCJF + fl[0] if fl else "",
                 "od": [], "_full": t0, "zm": 1 if zmishane(org, t0) else ""}
            if org == "ВРП":
                m = NUMRX.search(t0)
                r["_dp"] = m[1] if m and "дп" in m[1] else ""
            if r["id"] in vyl:
                vyl_zastosovano.append(r["id"])
                continue
            rec[r["id"]] = r
            z_naboru += 1

    # звірка з відкритими даними ВРП: запис без посилання hcj.gov.ua, якого набори не підтверджують, — у карантин
    ofits, xl_d, js_d = {}, [], []
    for (n, d) in xl:
        ofits.setdefault(n, set()).add(d)
        if d:
            xl_d.append(d)
    for x in nabir:
        ofits.setdefault(nnum(x["decisionNum"]), set()).add(x["day"])
        if x["day"]:
            js_d.append(x["day"])
    mezhi = [(min(m), max(m)) for m in (xl_d, js_d) if m]
    karantyn = zvirka_z_naboramy(rec, ofits, mezhi)
    for i in karantyn:
        del rec[i]

    # окремі думки — до основного рішення (за номером)
    by_num = {}
    for r in rec.values():
        by_num.setdefault(nnum(r["n"]), []).append(r)
    od_lost = 0
    for x in dumky:
        cand = by_num.get(nnum(x["number"])) or []
        m = re.match(r"\d+_(\d{2}\.\d{2}\.\d{4})_", x.get("title") or "")
        if m and len(cand) > 1:
            cand = [c for c in cand if c["d"] == iso(m[1])] or cand
        if cand and x.get("id"):
            cand[0]["od"].append(f"https://drive.google.com/file/d/{x['id']}/view")
        else:
            od_lost += 1
    # окремі думки на сайті — лише файли набору на hcj.gov.ua (попередній крок лише перевіряє, що думку прив’язано)
    # ua_okremi_dumky.csv — посилання, звірені зі сторінками рішень на hcj.gov.ua (порожнє od — думки на сторінці немає);
    # для інших записів — файли «…_od…» з набору 16a4fb23 (окремі думки лежать у …/files/field/, а не …/field/file/)
    zvireni = {}
    p_od = os.path.join(HERE, "ua_okremi_dumky.csv")
    if os.path.exists(p_od):
        for x in csv.DictReader(open(p_od, encoding="utf-8-sig"), delimiter=";"):
            zvireni[x["id"]] = (x.get("od") or "").split()
    od_hcj = 0
    for r in rec.values():
        if r["id"] in zvireni:
            r["od"] = zvireni[r["id"]]
        else:
            r["od"] = [HCJ_OD + x for x in hcj_faily(nnum(r["n"]), r["d"], od=True)]
        od_hcj += bool(r["od"])

    zviryty_dp(rec)
    # ланцюжки ДП → ВРП
    dp_by_num = {nnum(r["n"]): r for r in rec.values() if r["o"] != "ВРП"}
    chains_dp = 0
    for r in rec.values():
        if r["o"] == "ВРП" and r.get("_dp"):
            dp = dp_by_num.get(nnum(r["_dp"]))
            r["dp"] = dp["id"] if dp else ""
            r["dpn"] = r["_dp"]
            if dp:
                dp.setdefault("vrp", []).append(r["id"])
                chains_dp += 1

    # постанови ВП ВС
    vp = list(csv.DictReader(open(a.vpvs, encoding="utf-8-sig")))
    # з 1.13: повтор id постанови в реєстрі ВП ВС — до згортання в rec (інакше rec[id] мовчки лишав би останній рядок)
    pv = [i for i, n in collections.Counter(f"ВП ВС:{x['case']}:{iso(x['date'])}" for x in vp).items() if n > 1]
    if pv:
        sys.exit(f"реєстр постанов ВП ВС: повтор id {pv[:10]} — файли не записано")
    teksty = {}
    if a.vpvs_teksty:
        for p in glob.glob(os.path.join(a.vpvs_teksty, "*.txt")):
            m = re.search(r"(\d{6,})", os.path.basename(p))
            if m:
                teksty[m[1]] = open(p, encoding="utf-8", errors="ignore").read()
    prev = {}
    if a.poperedni and os.path.exists(a.poperedni):
        previous = json_bez_povtoriv(a.poperedni)
        pm = previous.get("meta") or {}
        test_only = test_only or "judex_test_only" in pm or (
            "judex_origin" in pm and (not isinstance(pm["judex_origin"], dict)
                                     or pm["judex_origin"].get("mode") != "production"))
        prev_l = previous.get("rishennia", [])
        pv = [i for i, n in collections.Counter(r.get("id") for r in prev_l).items() if n > 1 or not i]
        if pv:      # з 1.13: повтор id у попередньому файлі — до згортання за ключем (інакше лишився б останній)
            sys.exit(f"--poperedni: повтор id чи запис без id {pv[:10]} — файли не записано")
        prev = {r["id"]: r for r in prev_l}
    z_poperednogo = 0
    vrp_by_num = {nnum(r["n"]): r for r in rec.values() if r["o"] == "ВРП"}
    dp_any = {nnum(r["n"]): r for r in rec.values() if r["o"] != "ВРП"}
    chains_vp = 0
    normalizovano, pred_rozbizhnosti, za_datamy, neodnoznachni = [], [], [], []
    for x in vp:
        d = iso(x["date"])
        r = {"id": f"ВП ВС:{x['case']}:{d}", "o": "ВП ВС", "d": d, "n": x["case"], "pr": x.get("provadzhennia") or "",
             "t": anon(re.sub(r"\s+", " ", (x.get("subject") or "").strip())),
             "v": "постанова", "rz": [p.strip() for p in (x.get("result") or "").split(";") if p.strip()],
             "dv": x.get("dolia_vrp") or "", "tm": (x.get("topics") or "").split(), "kv": [],
             "edrsr": f"https://reyestr.court.gov.ua/Review/{x['edrsr']}" if x.get("edrsr") else "", "od": []}
        r["t"] = r["t"][:1].upper() + r["t"][1:]
        txt = teksty.get(x.get("edrsr") or "", "")
        r["pt"], r["ptd"] = pr_typ(r, txt)
        if r["id"] in vyl:         # реєстр виправлень: дубль постанови (номер провадження як окрема справа тощо)
            vyl_zastosovano.append(r["id"])
            if vyl[r["id"]]["dia"] == "obiednaty":
                obied[r["id"]] = r       # поля зіллються з основним записом після доповнень
            continue
        if txt:
            head, n_norm = normalizuvaty_nomery(re.sub(r"\s+", " ", txt[:20000]))
            rezol, n_norm2 = normalizuvaty_nomery(rezolutyvna_vs_oryhinal(txt))
            if n_norm or n_norm2:
                normalizovano.append((r["id"], f"нормалізовано номерів: {n_norm + n_norm2}"))
            nums = [m[1] for m in re.finditer(r"№\s*(\d{1,5}/0/15-\d{2})", head)]
            pred = predmet_oskarzhennia(head)
            # з 1.13: предмета в позовних вимогах немає — перший номер акта ВРП у резолютивній частині (11-121сап18)
            nums_rez = [m[1] for m in re.finditer(r"№\s*(\d{1,5}/0/15-\d{2})", rezol)]
            if not pred and nums_rez and vrp_by_num.get(nnum(nums_rez[0])):
                pred = nums_rez[0]
                if nnum(pred) not in {nnum(n) for n in nums}:
                    nums.append(pred)
            elif pred and nums_rez and nnum(nums_rez[0]) != nnum(pred):
                pred_rozbizhnosti.append((r["id"], f"позовні вимоги {pred} | резолютивна частина {nums_rez[0]}"))
                # номера з позовних вимог серед рішень вкладки немає, а з резолютивної частини — є: предмет — за
                # резолютивною частиною суду (990SCGC/8/26: «178/0/15-26» лише в позовних вимогах, усюди інде — 179/0/15-26)
                if not vrp_by_num.get(nnum(pred)) and vrp_by_num.get(nnum(nums_rez[0])):
                    pred = nums_rez[0]; r["predd"] = "резолютивна частина"
                    if nnum(pred) not in {nnum(n) for n in nums}:
                        nums.append(pred)
            if not pred and not any(vrp_by_num.get(nnum(n)) for n in nums):
                daty = daty_vrp_dp(head)
                if daty:             # з 1.13: номера немає — кандидат за датами ВРП і ДП, палатою й судом
                    kand = kandydaty_za_datamy(daty, rec, head)
                    if len(kand) == 1:
                        pred = rec[kand[0]]["n"]; nums = [pred]; r["predd"] = "за датами"
                        za_datamy.append((r["id"], f"→ {kand[0]} (ВРП {daty[0]}, {daty[1]} {daty[2]})"))
                    else:
                        neodnoznachni.append((r["id"], f"ВРП {daty[0]}, {daty[1]} {daty[2]} — кандидатів {len(kand)} {kand[:5]}"))
            if pred:                 # предмет оскарження названо — переглядається лише він, решта номерів лише згадуються
                r["pred"] = pred
                zg = [v["id"] for n in dict.fromkeys(nums) if nnum(n) != nnum(pred) and (v := vrp_by_num.get(nnum(n)))]
                if zg:
                    r["zg"] = zg
                nums = [pred]
            for n in nums:
                v = vrp_by_num.get(nnum(n))
                if v:
                    r["vrp"] = v["id"]; dodaty_vp(v, r["id"]); chains_vp += 1
                    break
            else:
                dps = [m[1] for m in re.finditer(r"№\s*(\d{1,5}/[123]дп/15-\d{2})", head)]
                for n in dps:
                    v = dp_any.get(nnum(n))
                    if v and pred:       # предмет оскарження — не рішення ДП (кадровий акт тощо): ДП лише згадано
                        r.setdefault("zg", []).append(v["id"]); break
                    if v:
                        r["dpx"] = v["id"]; v.setdefault("vpx", []).append(r["id"]); break
        elif prev.get(r["id"]):      # тексту в цьому запуску немає — ланцюжок із попереднього файлу
            old = prev[r["id"]]
            if old.get("pt") and r["ptd"] != "текст":
                r["pt"], r["ptd"] = old["pt"], old.get("ptd") or "попередній файл"
            for k in ("predd", "pred", "zg"):     # з 1.13: і походження предмета (порядок ключів — як у запуску з текстами)
                if old.get(k):
                    r[k] = old[k]
            if old.get("vrp") in rec:
                r["vrp"] = old["vrp"]; dodaty_vp(rec[old["vrp"]], r["id"]); chains_vp += 1; z_poperednogo += 1
            elif old.get("dpx") in rec:
                r["dpx"] = old["dpx"]; rec[old["dpx"]].setdefault("vpx", []).append(r["id"]); z_poperednogo += 1
        rec[r["id"]] = r

    # тип постанови за реєстром «кадрова» (тема «Звільнення…») — лише якщо постанову не пов'язано з рішенням ВРП чи ДП
    # вкладки: рішення ВРП вкладки — дисциплінарні, тож «Звільнення» там — подання про звільнення як дисциплінарне стягнення
    for r in rec.values():
        if r["o"] == "ВП ВС" and r.get("pt") == "кадрова" and r.get("ptd") != "текст" and (r.get("vrp") or r.get("dpx")):
            r["pt"] = "по суті"

    # ручні уточнення
    if a.utochnennia and os.path.exists(a.utochnennia):
        for u in csv.DictReader(open(a.utochnennia, encoding="utf-8-sig"), delimiter=";"):
            if u["id"] in rec:
                rec[u["id"]][u["pole"]] = u["znachennia"]

    # доповнення: стягнення, позиції ВП ВС, короткий зміст
    v_z_nazvy = 0
    dod_all = json_bez_povtoriv(a.dodatky) if a.dodatky and os.path.exists(a.dodatky) else {}
    if dod_all:
        for i, x in dod_all.items():
            if i in obied and x.get("poz"):          # позиції запису, що зливається, — до злиття
                obied[i]["poz"] = x["poz"]
            if i in rec:
                for k in ("stj", "poz", "rez"):
                    if x.get(k):
                        rec[i][k] = x[k]
                if rec[i]["o"] != "ВП ВС" and (x.get("kvs") or x.get("kv")):
                    kvaliv(rec[i], x)
                if x.get("dpn") and rec[i]["o"] == "ВРП" and not rec[i].get("dp"):     # ДП з тексту рішення ВРП
                    dpr = next((q for q in rec.values() if q["o"] in ("1дп", "2дп", "3дп") and nnum(q["n"]) == nnum(x["dpn"])), None)
                    if dpr:
                        rec[i]["dp"] = dpr["id"]; rec[i]["dpn"] = x["dpn"]
                        dpr.setdefault("vrp", [])
                        if i not in dpr["vrp"]:
                            dpr["vrp"].append(i)
                if x.get("t") and rec[i]["o"] != "ВП ВС":       # повна назва з тексту рішення (знеособлена)
                    rec[i]["t"] = x["t"]
                    sd = sud_naz(sud_iz(x["t"]))
                    if sd:
                        rec[i]["s"] = sd
                    nv = vyd(rec[i]["o"], x["t"])          # вид — за уточненою назвою (ВРП:2494/0/15-24 лишався «інше»)
                    if nv != "інше" and nv != rec[i].get("v"):
                        rec[i]["v"] = nv
                        v_z_nazvy += 1
                    rec[i]["zm"] = 1 if zmishane(rec[i]["o"], x["t"]) else ""

    # стягнення рішень ДП (з 1.11; аудит Judex, другий раунд, § 1.1): спершу текст рішення — результати за особами
    # (osoby з ua_dodatky.py osoby), потім стягнення з тексту (stj), і лише якщо в тексті стягнення немає — набір 305877d5
    # з позначкою stjd «реєстр». Набір не замінює текстового значення: розбіжність — у внутрішній звіт konflikty_stj.csv.
    stj_nab, stj_nab_data = (None, "") if a.bez_stiahnen_naboru else stiahnennia_naboru(a.onovyty)
    stj_z = {"osoby": 0, "tekst": 0, "reiestr": 0, "vyd_z_osib": 0, "insha_data": 0}
    konflikty = []
    for r in rec.values():
        if r["o"] not in ("1дп", "2дп", "3дп"):
            continue
        zz = stj_nab.get(nnum(r["n"])) if stj_nab else None
        if zz and r.get("d") and all(d and d != r["d"] for d, _ in zz):
            stj_z["insha_data"] += 1
            zz = None
        ofs = list(dict.fromkeys(k for _, k in zz)) if zz else []
        os_ = (dod_all.get(r["id"]) or {}).get("osoby")
        if os_:
            r["osoby"] = os_
            vydy = list(dict.fromkeys(x["stj"] for x in os_ if x.get("stj")))
            if vydy:
                r["stj"] = vydy
            pr = any(x.get("diia") == "притягнення" for x in os_)
            vd = any(x.get("diia") == "відмова у притягненні" for x in os_)
            nv = "змішане" if pr and vd else "притягнення" if pr else "відмова у притягненні" if vd else r.get("v")
            if nv != r.get("v"):
                r["v"] = nv; stj_z["vyd_z_osib"] += 1
            r["zm"] = 1 if nv == "змішане" else ""
            stj_z["osoby"] += 1
        if r.get("stj"):
            r["stjd"] = "текст"; stj_z["tekst"] += 0 if os_ else 1
            if ofs and set(ofs) != set(r["stj"]):
                konflikty.append((r["id"], "|".join(r["stj"]), "|".join(ofs), "вид різниться"))
        elif ofs:
            r["stj"], r["stjd"] = ofs, "реєстр"; stj_z["reiestr"] += 1
            if r.get("v") == "відмова у притягненні":
                konflikty.append((r["id"], "", "|".join(ofs), "стягнення лише в реєстрі, у назві — відмова"))
        if r.get("v") == "змішане":
            r["zm"] = 1
        if r.get("v") == "інше":       # вид за знеособленою назвою з тексту (у 1.10 — «притягнення» за набором; аудит, § 1.1)
            nv = vyd(r["o"], r.get("t") or "")
            if nv != "інше":
                r["v"] = nv; stj_z["vyd_z_osib"] += 1
    # ВРП: стягнення — лише за результатами перегляду щодо кожної особи (osoby); без них — успадкування лише тоді,
    # коли рішення ДП не змішане й має один вид стягнення (тоді неважливо, чию скаргу розглянуто)
    vrp_stj = {"osoby": 0, "uspadkovano": 0, "potreba_osib": []}
    for r in rec.values():
        if r["o"] != "ВРП":
            continue
        dp = rec.get(r.get("dp") or "") or {}
        os_ = (dod_all.get(r["id"]) or {}).get("osoby")
        if os_:
            r["osoby"] = os_
            dpo = {x["o"]: x for x in dp.get("osoby") or []}
            # з 20.12.2026 (раунд 3): джерело результату перегляду (rpd — текст рішення ВРП) і джерело виду стягнення
            # (stjd — текст рішення ДП для «без змін», текст рішення ВРП для «змінено») — окремі ознаки
            vydy, dzh = [], set()
            for x in os_:
                if x.get("diia") == "без змін" and dpo.get(x["o"], {}).get("stj"):
                    vydy.append(dpo[x["o"]]["stj"]); dzh.add("ДП")
                elif x.get("diia") == "змінено" and x.get("stj"):
                    vydy.append(x["stj"]); dzh.add("ВРП")
            r["rpd"] = "текст рішення ВРП"
            if vydy:
                r["stj"] = list(dict.fromkeys(vydy))
                r["stjd"] = {frozenset({"ДП"}): "текст рішення ДП", frozenset({"ВРП"}): "текст рішення ВРП"}.get(frozenset(dzh), "тексти рішень ДП і ВРП")
            else:
                r.pop("stj", None); r.pop("stjd", None)
            vrp_stj["osoby"] += 1
        elif not r.get("stj") and r.get("v") == "залишено без змін" and dp.get("stj"):
            if len(dp["stj"]) == 1 and not dp.get("zm"):
                r["stj"], r["stjd"] = list(dp["stj"]), "успадковано"; vrp_stj["uspadkovano"] += 1
                r["rpd"] = "назва рішення ВРП"
            else:
                vrp_stj["potreba_osib"].append(r["id"])
        elif r.get("stj"):
            r["stjd"] = "текст"
            r["rpd"] = "назва рішення ВРП"
        else:
            r["rpd"] = "назва рішення ВРП"

    # ВРП без назви в тексті, назва обрізана — складаємо з рішення ДП за ланцюжком
    ROD = {"1дп": "Першої", "2дп": "Другої", "3дп": "Третьої"}
    DIIA = {"залишено без змін": "Про залишення без змін", "скасовано": "Про скасування",
            "скасовано частково": "Про часткове скасування", "zm": ""}
    MIS_R = {v: k for k, v in MIS.items()}
    tit_dp = 0
    for r in rec.values():
        dp = rec.get(r.get("dp") or "")
        if r["o"] != "ВРП" or not r["t"].endswith("…") or not dp or not dp.get("t", "").startswith("Про "):
            continue
        dia = {"змінено": "Про зміну"}.get(r.get("v"), DIIA.get(r.get("v"), ""))
        if not dia or dp["t"].endswith("…"):
            continue
        y, m_, dd = dp["d"].split("-")
        r["t"] = (f"{dia} рішення {ROD[dp['o']]} Дисциплінарної палати Вищої ради правосуддя від {int(dd)} {MIS_R[int(m_)]} {y} року "
                  f"№ {dp['n']} п{dp['t'][1:]}")
        tit_dp += 1

    # кваліфікація лише з реєстру (тексту не опрацьовано) — kvr, стадія невідома; у фільтр підстави відкриття не йде
    for r in rec.values():
        if r["o"] != "ВП ВС" and "kvd" not in r:
            if r.get("kv"):
                r["kvr"] = r["kv"]
            r["kv"] = []
    # дубль, якого вже немає в джерелі (реєстр постанов виправлено), але який є в попередньому файлі сайту, — зливається
    # з попередньої копії, щоб його позиції й теми не загубилися, а стара адреса вела на ціль (раунд 3)
    for i, v in vyl.items():
        if v["dia"] == "obiednaty" and i not in obied and i in prev:
            obied[i] = dict(prev[i]); vyl_zastosovano.append(i)
        # реєстр виправлень: злиття дублів (dia obiednaty) — теми, результати й позиції без втрат; різниця полів — у звіт
    zlyttia = []
    for i, d0 in sorted(obied.items()):
        t = rec.get(vyl[i]["do"])
        if not t:
            zlyttia.append((i, vyl[i]["do"], "ціль відсутня", "")); continue
        rizn = []
        for k in ("tm", "rz"):
            nov = [v for v in d0.get(k) or [] if v not in (t.get(k) or [])]
            if nov:
                t[k] = (t.get(k) or []) + nov
                rizn.append(f"{k}+{'|'.join(nov)}")
        if d0.get("poz"):
            vzhe = {json.dumps(q, ensure_ascii=False, sort_keys=True) for q in t.get("poz") or []}
            nov = [q for q in d0["poz"] if json.dumps(q, ensure_ascii=False, sort_keys=True) not in vzhe]
            if nov:
                t["poz"] = (t.get("poz") or []) + nov
                rizn.append(f"poz+{len(nov)}")
        for k in ("pr", "vrp", "dv", "edrsr"):
            if d0.get(k) and not t.get(k):
                t[k] = d0[k]; rizn.append(f"{k}:додано")
            elif d0.get(k) and t.get(k) != d0[k]:
                rizn.append(f"{k}:різне")
        zlyttia.append((i, t["id"], "злито", "; ".join(rizn)))
    # посилання інших записів на перенаправлені — на ціль
    for r in rec.values():
        for k in ("dp", "vp", "dpx", "vrp", "vpx", "zg"):
            v = r.get(k)
            if isinstance(v, list):
                r[k] = list(dict.fromkeys(vyl[j]["do"] if j in vyl else j for j in v))
            elif v in vyl:
                r[k] = vyl[v]["do"]

    # предмет оскарження (pred): орган — ВРЮ для актів до 2017 року (номер «…/0/15-16» і раніше), посилання на сам акт —
    # з переліків актів ВРП 2017–2024 (раунд 3, Г)
    for r in rec.values():
        if r["o"] == "ВП ВС" and r.get("pred"):
            m = re.search(r"/15-(\d{2})$", r["pred"])
            r["pred_org"] = "ВРЮ" if m and int(m[1]) <= 16 else "ВРП"
            u = next((str(x.get("url") or "") for (n, d), x in xl.items() if n == nnum(r["pred"]) and x.get("url")), "")
            if u:
                r["predu"] = u

    # реєстр виправлень: зміна поля (після доповнень — остаточне значення) лише якщо поточне значення — очікуване (bulo)
    zmineno, nezbih, zminy_zviazkiv = [], [], set()
    for z in zminy:
        if z["id"] not in rec:
            continue
        r = rec[z["id"]]
        if r.get(z["pole"]) == z["z"] or (z["z"] is None and r.get(z["pole"]) in (None, "", [])):
            continue                 # уже так (наприклад, з тексту) — нічого не змінюється
        if not bulo_zbihaietsia(z["bulo"], r.get(z["pole"])):
            nezbih.append(f"{z['id']}.{z['pole']}: очікувалося «{z['bulo']}», є «{r.get(z['pole'])}»")
            continue
        stare = r.get(z["pole"])
        if z["z"] is None:
            r.pop(z["pole"], None)
        else:
            r[z["pole"]] = z["z"]
        # з 1.13 (раунд 5): зворотні зв'язки — без завислих посилань (додаткова постанова 11-386сап18 від 18.10.2018 лишала
        # vp у ВРП:795/0/15-18 після зміни vrp → ∅)
        zvor = {"vrp": "vp", "dpx": "vpx"}.get(z["pole"]) if r["o"] == "ВП ВС" else None
        if zvor:
            for stara in ([stare] if isinstance(stare, str) else stare or []):
                v = rec.get(stara)
                if v and v.get(zvor):
                    zz = [x for x in ([v[zvor]] if isinstance(v[zvor], str) else v[zvor]) if x != r["id"]]
                    if zz:
                        v[zvor] = zz[0] if len(zz) == 1 and zvor == "vp" else zz
                    else:
                        v.pop(zvor)
            if z["z"] and rec.get(z["z"]):
                dodaty_vp(rec[z["z"]], r["id"]) if zvor == "vp" else rec[z["z"]].setdefault("vpx", []).append(r["id"])
        zmineno.append(f"{z['id']}.{z['pole']}" + ("" if z["pohodzheno"] else " (не погоджено)"))
        if z["pole"] in ("vrp", "vp", "dp", "dpx", "vpx", "dod"):
            zminy_zviazkiv.add(z["id"])

    for r in rec.values():
        r["rs"] = rezultat(r)

    # назви постанов ВП ВС: суд і область з великої літери, «особа_1» → суддя з рішення ВРП чи ДП за ланцюжком
    sudy_rod = set()
    sp0 = os.path.join(HERE, "Суди_ЄДР.csv")
    if os.path.exists(sp0):
        for x in csv.DictReader(open(sp0, encoding="utf-8-sig"), delimiter=";"):
            nz = x["назва"].strip()
            if nz and not any(w.isupper() and len(w) > 3 for w in nz.split()):   # назви великими літерами — пропустити
                sudy_rod.add(sud_rod(nz))
    for r in rec.values():
        if r["o"] != "ВП ВС" and r.get("t"):
            g = sud_iz(r["t"])
            if g:
                sudy_rod.add(g[:1].upper() + g[1:])
    sudy_rod = sorted(sudy_rod, key=len, reverse=True)
    vp_tit = 0
    for r in rec.values():
        if r["o"] != "ВП ВС":
            continue
        t0 = r.get("t", "")
        dzh = rec.get(r.get("vrp") or "") or rec.get(r.get("dpx") or "")
        if dzh and dzh.get("dp") and rec.get(dzh["dp"]):
            dzh = rec[dzh["dp"]]           # у рішенні ДП суддя названий напевно
        t0 = t0.replace("`", "’").replace("'", "’")
        # у реєстрі предмет інколи малими літерами: «… м. львова радченка в. є. до …» → «… Р. В.Є. до …» (крім «в.о.»)
        t0 = re.sub(r"(?<![\w’-])([а-яіїєґ][а-яіїєґ’-]{2,})\s+([а-яіїєґ])\.\s?([а-яіїєґ])\.(?![\w])",
                    lambda m: m[0] if (m[2] + m[3]) == "во" else f"{m[1][0].upper()}. {m[2].upper()}.{m[3].upper()}.", t0)
        t0 = re.sub(r"(районного|міського|міськрайонного|окружного|апеляційного)(суду)", r"\1 \2", t0)
        t0 = re.sub(r"(суду)(?=[а-яіїєґ])", r"\1 ", t0)
        t0 = re.sub(r"(ської|цької|зької|ької)(області)", r"\1 \2", t0)
        t0 = re.sub(r"\bдо(дисциплінарної)", r"до \1", t0)
        t0 = re.sub(r"\bсудді(?!в\b|вськ)(?=[а-яіїєґ])", "судді ", t0)
        t0 = re.sub(r"(маріуполя|києва|одеси|харкова|львова|дніпра)(?=[а-яіїєґ])", r"\1 ", t0)
        for g in sudy_rod:                  # усі згадки судів, від найдовших назв
            g = g.replace("'", "’")
            if g.lower() in t0.lower() and g not in t0:
                t0 = re.sub(r"(?<![\w’-])" + re.escape(g), g.replace("\\", "\\\\"), t0, flags=re.I)
        # що лишилося малими: суд після «судді», область, місто
        t0 = re.sub(r"(судд(?:і|ів)\s+)(?!до\s|з\s|у\s|в\s)([а-яіїєґ])", lambda m: m[1] + m[2].upper(), t0)
        t0 = re.sub(r"\b([а-яіїєґ][а-яіїєґ’-]+(?:ської|цької|зької|ької))(\s+області)", lambda m: m[1][:1].upper() + m[1][1:] + m[2], t0)
        t0 = re.sub(r"(міста\s+)([а-яіїєґ])", lambda m: m[1] + m[2].upper(), t0)
        if dzh and len(re.findall(r"особа_\d+", t0, re.I)) == 1:
            m = re.search(rf"\bсудд(?:і|ю)\s+.+?\s([{U}]\.\s(?:\([{U}]\.\)\s)?[{U}]\.[{U}]\.)", dzh["t"])
            if m:
                t0 = re.sub(r"особа_\d+", m[1], t0, flags=re.I)
        t0 = re.sub(rf"\bсудді(?=[{U}])", "судді ", t0)
        t0 = re.sub(rf"(області|суду)(?=[{U}])", r"\1 ", t0)
        t0 = re.sub(r"(особа_\d+)(?=[а-яіїєґ])", r"\1 ", t0)
        t0 = re.sub(rf"([а-яіїєґ])([{U}]\.)", r"\1 \2", t0)
        t0 = re.sub(r"(\bм\.\s+)([а-яіїєґ])", lambda m: m[1] + m[2].upper(), t0)
        t0 = re.sub(r"\s*\bособа_\d+(?:,\s*особа_\d+)*", "", t0, flags=re.I)
        t0 = re.sub(r"\b(?:його|її|їх),\s+(?=судд)", "", t0)            # «Притягнення його, судді …» → «Притягнення судді …»
        t0 = re.sub(r"\s+,", ",", t0)
        t0 = re.sub(rf"([{U}]\.[{U}]\.),\s+(до\s+дисциплінарної)", r"\1 \2", t0)   # суддю не встановлено за ланцюжком — без позначки
        if dzh and not re.search(r"\bсуд(?:у|ів)\b", t0):     # у реєстрі лише предмет («Відмову у притягненні») — суддя й суд з ланцюжка
            t1 = vp_z_lanc(t0, dzh)
            if t1:
                t0 = t1
        if t0 and t0 != r.get("t"):
            r["t"] = t0; vp_tit += 1
        if not r.get("s") and dzh and dzh.get("s"):
            r["s"] = dzh["s"]

    # додаткова постанова (судові витрати тощо) — зв'язок «додаткова до» з основною постановою того самого провадження
    osn = {}
    for r in rec.values():
        if r["o"] == "ВП ВС" and r.get("pt") != "додаткова":
            for k in {r.get("pr"), r.get("n")} - {None, ""}:
                osn.setdefault(k, []).append(r["id"])
    for r in rec.values():
        if r["o"] == "ВП ВС" and r.get("pt") == "додаткова":
            cand = list(dict.fromkeys(j for k in (r.get("pr"), r.get("n")) if k for j in osn.get(k, []) if j != r["id"]))
            if len(cand) == 1:
                r["dod"] = cand[0]

    # повна історія справи: усі пов'язані рішення (ДП → ВРП → ВП ВС → ВРП повторно → …)
    par = {}
    def kor(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    for r in rec.values():
        for k in ("dp", "vp", "dpx", "vrp", "vpx", "dod"):
            v = r.get(k)
            for j in (v if isinstance(v, list) else [v] if v else []):
                if j in rec:
                    par[kor(r["id"])] = kor(j)
    # зв'язок, змінений у цьому запуску (текст постанови чи реєстр виправлень), з попереднього файлу не відновлюється
    zminy_zviazkiv |= {i for i, r in rec.items() if i in prev and r["o"] == "ВП ВС"
                       and any((prev[i].get(k) or "") != (r.get(k) or "") for k in ("vrp", "dpx"))}
    for r in prev.values():          # зв'язки, встановлені раніше (з текстів, яких у цьому запуску немає)
        ids = list(dict.fromkeys((vyl[i]["do"] if i in vyl else i) for i in r.get("lan") or []))
        ids = [i for i in ids if i in rec and i not in zminy_zviazkiv]     # зв'язок, виправлений у реєстрі, не відновлюється
        for i in ids[1:]:
            par[kor(i)] = kor(ids[0])
    grupy = {}
    for i in rec:
        grupy.setdefault(kor(i), []).append(i)
    povt = 0
    for ids in grupy.values():
        if len(ids) < 2:
            continue
        ids.sort(key=lambda i: (rec[i].get("d", ""), {"1дп": 0, "2дп": 0, "3дп": 0, "ВРП": 1, "ВП ВС": 2}[rec[i]["o"]]))
        skas = [rec[i]["d"] for i in ids if rec[i]["o"] == "ВП ВС" and str(rec[i].get("dv", "")).startswith(("скасовано", "ухвалу скасовано"))]
        p = any(rec[i]["o"] == "ВРП" and rec[i].get("d", "") > min(skas) for i in ids) if skas else False
        povt += p
        for i in ids:
            rec[i]["lan"] = ids
            if p:
                rec[i]["povt"] = 1

    # дата додавання на вкладку (поле «a», з 12.12.2026; для порядку «Спершу останні додані»): береться з попереднього
    # файлу; запис, якого в попередньому файлі не було, отримує сьогоднішню дату; записи, що були на вкладці до 12.12.2026, — без поля
    if prev:
        sohodni = data_zapusku
        for r in rec.values():
            p = prev.get(r["id"])
            if p is None:
                r["a"] = sohodni
            elif p.get("a"):
                r["a"] = p["a"]

    # списки зв'язків — у порядку, що не залежить від порядку рядків реєстру (раунд 3: vrp у 18 рішеннях ДП)
    for r in rec.values():
        for k in ("vrp", "vpx", "zg"):
            if isinstance(r.get(k), list):
                r[k] = sorted(dict.fromkeys(r[k]), key=lambda j: ((rec.get(j) or {}).get("d") or "", j))
    out = []
    for r in sorted(rec.values(), key=lambda r: (r["d"], r["id"]), reverse=True):
        for k in [k for k in r if k.startswith("_")]:
            del r[k]
        for k in [k for k, v in r.items() if v in ("", [], None)]:
            del r[k]
        out.append(r)

    # перевірка знеособлення: жодного «Прізвище І.Б.» і жодного прізвища з назв файлів
    blob = json.dumps(out, ensure_ascii=False)
    sp = os.path.join(HERE, "Суди_ЄДР.csv")
    sudy = " ".join(r["назва"] for r in csv.DictReader(open(sp, encoding="utf-8-sig"), delimiter=";")) if os.path.exists(sp) else ""
    sudw = set(re.findall(rf"[{L}{U}]+", sudy.lower()))       # слова з назв судів і населених пунктів
    # уже знеособлені «Л. О.А.», «Г. (К.) І.В.», «Т.О. П.» прибираємо, решту «Слово І.Б.» вважаємо прізвищем
    rest = re.sub(rf"(?<![{U}{L}])[{U}]\. (?:\([{U}]\.\) )?[{U}]\.[{U}]\.|[{U}]\.[{U}]\. [{U}]\.(?![{L}])", "▪", blob)
    hits = [m[0] for m in NAME.finditer(rest) if m[1].lower() not in sudw] + [m[0] for m in FULL.finditer(rest)] \
        + [m[0] for m in NAME_PISLIA.finditer(rest) if m[1].lower() not in sudw]
    for r in out:      # прізвище з ініціалами малими літерами («радченка в. є.») у назвах
        for m in re.finditer(r"(?<![\w’-])([а-яіїєґ][а-яіїєґ’-]{2,})\s+([а-яіїєґ])\.\s?([а-яіїєґ])\.(?![\w])", r.get("t", "")):
            if (m[2] + m[3]) != "во":
                hits.append(m[0])
    sur_hits = sorted(s for s in surnames if s.lower() not in sudw and re.search(rf"(?<![{U}{L}]){re.escape(s)}(?![{L}])", blob))
    # пояснення перенаправлень теж ідуть на сайт (ua/perenapravlennia.json) — перевіряються так само (раунд 3)
    blob_p = json.dumps({i: v["prychyna"] for i, v in vyl.items()}, ensure_ascii=False)
    rest_p = re.sub(rf"(?<![{U}{L}])[{U}]\. (?:\([{U}]\.\) )?[{U}]\.[{U}]\.|[{U}]\.[{U}]\. [{U}]\.(?![{L}])", "▪", blob_p)
    hits_p = [m[0] for rx in (NAME, NAME_PISLIA) for m in rx.finditer(rest_p) if m[1].lower() not in sudw] + \
        [m[0] for m in FULL.finditer(rest_p)]
    if hits or sur_hits or hits_p:
        # діагностика — id, поле й тип збігу, без самого фрагмента (раунд 3 аудиту)
        diag = []
        for r in out:
            for k, v in r.items():
                tv = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
                rv = re.sub(rf"(?<![{U}{L}])[{U}]\. (?:\([{U}]\.\) )?[{U}]\.[{U}]\.|[{U}]\.[{U}]\. [{U}]\.(?![{L}])", "▪", tv)
                for typ, ok in (("Прізвище І.Б.", any(m[1].lower() not in sudw for m in NAME.finditer(rv))),
                                ("І.Б. Прізвище", any(m[1].lower() not in sudw for m in NAME_PISLIA.finditer(rv))),
                                ("повне ПІБ", bool(FULL.search(rv))),
                                ("прізвище з назви файла", any(re.search(rf"(?<![{U}{L}]){re.escape(x)}(?![{L}])", tv) for x in sur_hits))):
                    if ok:
                        diag.append(f"{r['id']} {k}: {typ}")
        diag += [f"перенаправлення {i}: ім'я в поясненні" for i in vyl if any(h in vyl[i]["prychyna"] for h in hits_p)]
        sys.exit(f"Знеособлення не пройшло перевірку ({len(diag) or len(hits) + len(sur_hits)}): " + "; ".join(diag[:15]))

    meta = {"onovleno": data_zapusku, "temy": TEMY, "orhany": ORG, "kvalifikatsii": KV,
            "kilkist": {o: sum(1 for r in out if r["o"] == o) for o in ORG},
            "dzherela": "Реєстр рішень ВРП; переліки актів ВРП 2017–2024 і рішення ВРП з 23.11.2023 (data.gov.ua); "
                        "стягнення — набір «Притягнення до дисциплінарної відповідальності» (data.gov.ua); реєстр постанов ВП ВС; ЄДРСР",
            "nabir": nabir_do,
            # Д4 (раунд 3): дата останнього акта кожного органу і відомі прогалини джерел — окремо від дати перевірки
            "ostannii_akt": {o: max((r["d"] for r in out if r["o"] == o and r.get("d")), default="") for o in ORG},
            "prohalyny": prohalyny(nabir, nabir_do)}
    stamp = {"judex_test_only": True} if test_only else {}
    if judex_origin(a.vypravlennia, a.dubli) != initial_origin:
        sys.exit("Реєстри погоджень змінилися під час збірки")
    stamp["judex_origin"] = dict(initial_origin, mode="test" if test_only else "production")
    meta.update(stamp)
    if stj_nab_data:
        meta["nabir_stiahnen"] = stj_nab_data
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"meta": meta, "rishennia": out}, f, ensure_ascii=False, separators=(",", ":"))
    # таблиця перенаправлень (окремо від активних карток): стара адреса → чинний запис і пояснення
    per = {i: {"do": v["do"], "dia": v["dia"], "prychyna": v["prychyna"], "data": v["data"], "pohodzheno": v["pohodzheno"],
               **({} if v["do"] in rec else {"tsil": "відсутня"})}
           for i, v in sorted(vyl.items())}
    with open(os.path.join(os.path.dirname(os.path.abspath(a.out)), "perenapravlennia.json"), "w", encoding="utf-8") as f:
        json.dump({"meta": {"onovleno": data_zapusku, **stamp}, "perenapravlennia": per}, f, ensure_ascii=False, indent=1, sort_keys=True)
    if a.zvit:
        os.makedirs(a.zvit, exist_ok=True)
        with open(os.path.join(a.zvit, "konflikty_stj.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";"); w.writerow(["id", "stj_tekst", "stj_reiestr", "vyd"]); w.writerows(sorted(konflikty))
        with open(os.path.join(a.zvit, "zlyttia.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";"); w.writerow(["id", "do", "stan", "riznytsia"]); w.writerows(zlyttia)
        zapysaty_dubli(a.zvit, dubli_id)
    nevzhyti = sorted(set(vyl) - set(vyl_zastosovano))
    print(f"реєстр виправлень 2: перенаправлено {len(per)} (злито {sum(1 for z in zlyttia if z[2] == 'злито')}), "
          f"змінено {zmineno}; не збіглося попереднє значення (зміну не застосовано): {nezbih}; "
          f"не погоджено й не застосовано: {vypr_prop}; повторів id у реєстрі: {len(dubli_id)} "
          f"({dict(collections.Counter(x['stan'] for x in dubli_id))})")
    print(f"стягнення ДП: за особами з тексту {stj_z['osoby']}, з тексту {stj_z['tekst']}, лише з набору 305877d5 (stjd «реєстр») "
          f"{stj_z['reiestr']}, вид за особами змінено {stj_z['vyd_z_osib']}, номер набору з іншою датою {stj_z['insha_data']}; "
          f"розбіжностей тексту й набору: {len(konflikty)}; ВРП: за особами {vrp_stj['osoby']}, успадковано {vrp_stj['uspadkovano']}, "
          f"потребують результатів за особами {len(vrp_stj['potreba_osib'])}; "
          f"види ДП: {dict(sorted(collections.Counter(r.get('v') for r in out if r['o'] in ('1дп', '2дп', '3дп')).items()))}; "
          f"постанови ВП ВС за типом: {dict(sorted(collections.Counter(r.get('pt') for r in out if r['o'] == 'ВП ВС').items()))}")
    print((f"записів для перенаправлення вже немає: {nevzhyti}; " if nevzhyti else "")
          + f"змішаних рішень ДП: {sum(1 for r in out if r.get('zm'))}; вид за уточненою назвою: {v_z_nazvy}; "
          + (f"набір стягнень 305877d5 оновлено {stj_nab_data}" if stj_nab else "стягнення з набору 305877d5 не взято"))
    print(f"постанови ВП ВС: номер акта нормалізовано (кирилична «о», пропущений дефіс) {len(normalizovano)} {normalizovano[:10]}; "
          f"зв'язок за датами ВРП і ДП {len(za_datamy)} {za_datamy[:10]}; неоднозначні (ручна звірка) {len(neodnoznachni)} {neodnoznachni[:10]}; "
          f"предмет у позовних вимогах і в резолютивній частині різний {len(pred_rozbizhnosti)} {pred_rozbizhnosti[:10]}")
    if a.zvit:
        os.makedirs(a.zvit, exist_ok=True)
        with open(os.path.join(a.zvit, "zviazky_vpvs.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, delimiter=";"); w.writerow(["id", "stan", "opys"])
            w.writerows([(i, s, o) for s, xs in (("за датами", za_datamy), ("неоднозначно", neodnoznachni), ("розбіжність предмета", pred_rozbizhnosti),
                                       ("номер нормалізовано", normalizovano)) for i, o in xs])
    if povtory_naboru:
        print(f"повтор номера акта в наборі 16a4fb23 з іншою датою (узято перший, решту не додано): {povtory_naboru}")
    print(f"карантин (немає у відкритих даних ВРП і посилання hcj.gov.ua): {len(karantyn)}"
          + "".join(f"; {i} — {p}" for i, p in sorted(karantyn.items())))
    print(f"записів: {len(out)} {meta['kilkist']}; пропущено: {skip}; окремих думок без основного рішення: {od_lost}; окремі думки з hcj.gov.ua: {od_hcj} рішень; "
          f"ланцюжки ДП→ВРП: {chains_dp}; ВРП→ВП ВС: {chains_vp}; ланцюжків ВП ВС з попереднього файлу: {z_poperednogo}; "
          f"з посиланням hcj.gov.ua: {sum(1 for r in out if r.get('hcj') or r.get('hcjf'))}; додано з набору 16a4fb23: {z_naboru}; "
          f"назв ВП ВС уточнено: {vp_tit}; справ із повторним розглядом після скасування ВП ВС: {povt}; назв ВРП, складених за рішенням ДП: {tit_dp}; обрізаних назв: {sum(1 for r in out if r.get('t', '').endswith('…'))}")
    if KV_POZA:
        print(f"! у реєстрі є пункти, яких немає в ч. 1 ст. 106 (відкинуто): {sorted(KV_POZA)}")


if __name__ == "__main__":
    main()
