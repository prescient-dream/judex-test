#!/usr/bin/env python3
"""Відкриті дані Вищої ради правосуддя на data.gov.ua: попередні скарги скаржника чи щодо судді, склад
Дисциплінарної палати на дату, звірка «Реєстру_рішень_ВРП.csv», пошук у текстах актів, одноосібні акти;
автоматизований розподіл матеріалів, проєкти порядків денних, стягнення, відсторонення, звільнення, втручання.

Автор: В'ячеслав Плескач. Версія 2.2 (18.12.2026): кеш ~/.cache/vrp_od — незавершені завантаження процесів, яких уже немає (`<файл>.part.<pid>` після тайм-ауту картки справи), видаляються перед новим завантаженням і перед побудовою індексу розподілу; перед завантаженням перевіряється вільне місце (розмір ресурсу × 1,1), а помилка curl — зрозуміле повідомлення з вільним місцем замість traceback; у файлі замка — хто його тримає, той, хто чекає, щохвилини пише, скільки чекає і скільки завантажено, і після VRP_ZAMOK_KHV хвилин (типово 40) зупиняється з поясненням (раніше паралельні картки, що чекали набору розподілу 1,8 ГБ, висіли без повідомлень, а перервані завантаження лишали гігабайти в кеші й заповнили диск 18.12.2026). Версія 2.1 (13.12.2026): `rozpodil --novishi` — спершу найновіші надходження; `stiahnennia` з ПІБ наприкінці друкує рядок «⚠ …», якщо щодо судді
є записи про притягнення, звільнення чи відсторонення (картка справи kartka.py 1.4 виносить його в «Що перевірити насамперед»).
Версія 2.0 (13.12.2026): команди `rozpodil` (набір 83d567d1 — розподіл матеріалів між
членами ВРП та інспекторами; JSON 1,7 ГБ стискається в компактний індекс у кеші без повних звітів, звіт — `--zvit`),
`poriadok` (9234110d — проєкти порядків денних ВРП і палат за роками) і `stiahnennia` (305877d5 притягнення,
9328aad3 звільнення, 0bf18f2b відсторонення, a1eaafbc повідомлення про втручання); `stan` показує й ці набори;
вибір ресурсу не залежить від запису формату («JSON» і «.json»). Для індексу розподілу потрібен пакет ijson (bash get.sh).
Версія 1.5 (13.12.2026): `suddia --sud` порівнює назву суду за основами слів, без відмінка: у голосуваннях суд записано в родовому («Київського окружного адміністративного суду»), і пошук за
назвою в називному давав 0 (картка справи, крок «суддя-ВРП»); допускається одна пропущена літера в основі (описки на
кшталт «оружного»); голосування з довгим переліком суддів (понад 260 знаків) більше не втрачають поле судді. Версія 1.4 (06.12.2026): архів текстів розпаковується через bezpechne_rozpakuvannia.py —
перевірка шляхів і символічних посилань, ліміти 20 ГБ і 500 000 файлів, коефіцієнт стиснення, вільне місце
(зовнішній аудит, № 22). Версія 1.3 (01.12.2026): кеш ~/.cache/vrp_od безпечний для одночасних запусків — завантаження, розпаковування й запис метаданих ідуть під файловим замком (fcntl.flock, <ресурс>.lock), після замка наявність файла перевіряється ще раз, тимчасові файли мають унікальні назви (.part.<pid>); раніше паралельні картки справи падали з FileNotFoundError на os.replace(….part). Версія 1.2 (01.12.2026): пакети не встановлюються самим скриптом — за відсутності пакета скрипт зупиняється й називає команду встановлення (залежності — явним кроком: bash get.sh). Версія 1.1 (27.11.2026): `zvirka` звіряє також «номер без суфікса + дата», тож описки в номерах
(1175/0/15-19 замість 15-18) не дають хибних пропусків. 1.0 (27.11.2026) — перша версія.

Набори (розпорядник — ВРП; дзеркала на сайті ДСА немає):
  rishennia — https://data.gov.ua/dataset/16a4fb23-e65d-4a4a-956d-32f5f2d14dd4
      «Рішення ВРП, в тому числі її органів (з фіксацією поіменного голосування)»: JSON (~45 МБ) і архів текстів
      (~530 МБ; розширення .zip, насправді 7z; ~7 500 файлів DOCX/DOC/RTF/PDF, окремі думки — «_od»).
      Охоплення — з 23.11.2023; оновлюється приблизно раз на 1–2 місяці (на 27.11.2026 — до 22.09.2026).
      ОДИН ЗАПИС JSON = ОДНЕ ГОЛОСУВАННЯ, а не документ: ухвала палати про відмову чи повернення має по голосуванню
      на кожну скаргу (до 80+), у votingTitle — скаржник, суддя і суд. Документ = номер + дата.
  akty — https://data.gov.ua/dataset/04ccf0ad-c7e5-4e13-99f5-1b08498d1255
      «Акти ВРП»: переліки XLSX колегіальних актів 2017–27.11.2024 (номер, дата, назва, посилання на hcj.gov.ua),
      одноосібних актів 2019–2026 (з 2025 р. — ухвали дисциплінарних інспекторів, хоч стовпець зветься «Член ВРП»),
      тексти лише за 2017 – січень 2021 р. (тут не використовуються), окремі думки 2016–2023.
  rozpodil — https://data.gov.ua/dataset/83d567d1-4111-468a-b6cb-d3ac4d0f0ec2
      розподіл матеріалів (скарг, висновків інспекторів тощо) між членами ВРП та дисциплінарними інспекторами:
      надходження з 2017 р., оновлення щомісяця. ОДИН ЗАПИС = ОДИН РОЗПОДІЛ: той самий номер буває розподілено кілька
      разів (зміна доповідача, розподіл висновку). Середня частина номера — порядковий номер скарги особи з тим самим
      основним номером: «К-2972/0/7-24» і «К-2972/6/7-24» — різні скарги. Це розподіл, а не результат.
  poriadok — https://data.gov.ua/dataset/9234110d-de5e-40fa-86a2-33879d803671
      проєкти порядків денних ВРП і палат (XLSX за роками, 2021–2026; включно з майбутніми засіданнями).
  stiahnennia — 305877d5 (притягнення), 9328aad3 (звільнення), 0bf18f2b (відсторонення), a1eaafbc (втручання).

Команди:
  stan                                   — ресурси наборів, дати оновлення, охоплення JSON
  skarzhnyk "Прізвище І.Б." [--suddia "Прізвище"] [--teksty]
                                         — попередні рішення палат і ВРП за скаргами цієї особи
  suddia "Прізвище І.Б." [--sud "частина назви"] [--teksty]
                                         — рішення палат і ВРП щодо судді
  sklad --data РРРР-ММ-ДД [--palata 1|2|3|vrp]
                                         — хто голосував у палаті в цей день (або найближчі засідання)
  zvirka [--reiestr Реєстр_рішень_ВРП.csv] [--xlsx] [--out файл.csv]
                                         — рішення по суті, рішення за скаргами й окремі думки, яких немає в реєстрі
                                           практики (--xlsx — також переліки 2017–2024 набору «Акти ВРП»)
  poshuk "регулярний вираз" [--organ 1дп|2дп|3дп|vrp] [--vid РРРР-ММ-ДД] [--do РРРР-ММ-ДД] [--context 300]
                                         — пошук у текстах актів (наприклад, номер скарги «К-2972/6/7-24»)
  tekst <номер> [--data РРРР-ММ-ДД] [--dir тека]
                                         — витягти файл(и) акта з архіву
  odnoosibni [--khto "Прізвище"] [--rik 2026] [--nazva "регулярний вираз"]
                                         — одноосібні акти (з 2025 р. — ухвали інспекторів) за переліками XLSX
  rozpodil [--skarzhnyk ПІБ] [--suddia ПІБ] [--sud "частина назви"] [--uchasnyk ПІБ] [--nomer № матеріалу]
           [--dopovidach ПІБ] [--typ chlen|inspektor] [--kategoriia вираз] [--sut вираз] [--vid/--do РРРР-ММ-ДД]
           [--zvit] [--novishi] [--limit 200]
                                         — розподіли матеріалів (дата надходження, номер, категорія, учасники,
                                           доповідач, час розподілу, виключені члени); хоч один фільтр обов'язковий;
                                           --vid/--do — за датою надходження; --zvit — повні звіти про розподіл
                                           знайдених записів (до 30; потоково з повного файлу, ~15 с);
                                           --novishi — спершу найновіші надходження
  poriadok [--nomer № скарги] [--suddia ПІБ] [--sud "частина"] [--skarzhnyk ПІБ] [--dopovidach ПІБ]
           [--palata 1|2|3|vrp] [--data | --vid/--do РРРР-ММ-ДД] [--tekst вираз] [--limit 200]
                                         — питання проєктів порядків денних (зокрема майбутніх засідань)
  stiahnennia ["ПІБ судді"] [--sud "частина"] [--palata 1|2|3] [--vid/--do РРРР-ММ-ДД]
              [--nabir prytiahnennia,zvilnennia,vidstoronennia,vtruchannia]
                                         — стягнення, звільнення, відсторонення судді й повідомлення про втручання
                                           (без ПІБ — перелік за періодом чи палатою з підсумком за видами стягнень)
Спільні: --out файл.tsv|csv, --onovyty (завантажити заново, без кешу).

Кеш — ~/.cache/vrp_od/ (метадані — 12 год; файли — доки на порталі не з'явиться новий ресурс). Архів текстів
розпаковується один раз (~0,9 ГБ) лише для --teksty, poshuk, tekst і перевірки окремих думок у zvirka.
Розподіл: distributions.json (1,7 ГБ, ≈3 хв) завантажується один раз і стискається в rozpodil_indeks.jsonl.gz
(без reportText і списку обраних членів, ≈1 хв); індекс чинний, доки на порталі той самий ресурс, і повний файл для
нього не потрібен — його можна видалити з кешу, тоді --zvit завантажить файл знову.
Персональні дані: ПІБ скаржників брати лише для доводів конкретної скарги (повторні скарги, конфлікт інтересів),
переліків звернень особи для інших цілей не складати.
Перший рядок виводу — джерело й дата даних: зазначати у звіті в чаті (у тексті висновку — ні).

Застереження: пошук за прізвищем дає й тезок — перевіряти ініціали, суд і текст ухвали; скарги, ще не розглянуті
палатами, у наборі відсутні; акти новіші за останню дату JSON шукати на hcj.gov.ua (з робочого середовища Claude
сайт недоступний — помилка TLS-сертифіката, обходити не можна) або в «Реєстрі_рішень_ВРП.csv».
"""
import argparse, collections, contextlib, csv, datetime as dt, fcntl, glob, json, os, re, shutil, subprocess, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # під python3 -I тека скрипта не в sys.path
import bezpechne_rozpakuvannia as br

LIMIT_OBSIAH = 20 * br.GiB   # архіви текстів актів ВРП
LIMIT_FAILIV = 500_000

PKG = {'rishennia': '16a4fb23-e65d-4a4a-956d-32f5f2d14dd4', 'akty': '04ccf0ad-c7e5-4e13-99f5-1b08498d1255',
       'rozpodil': '83d567d1-4111-468a-b6cb-d3ac4d0f0ec2', 'poriadok': '9234110d-de5e-40fa-86a2-33879d803671',
       'prytiahnennia': '305877d5-f250-4849-a1b7-96d2344fea4e', 'zvilnennia': '9328aad3-cfd8-4934-9b90-c50d2dedbf81',
       'vidstoronennia': '0bf18f2b-10d6-4f9c-b01e-9378f5e181e5', 'vtruchannia': 'a1eaafbc-241d-4099-a752-e99b95ec492c'}
CACHE = os.path.expanduser('~/.cache/vrp_od')
META_AGE = 12 * 3600
ZAMOK_KHV = int(os.environ.get('VRP_ZAMOK_KHV') or 40)   # скільки хвилин чекати замка кешу, потім зупинитися
ZAPAS_MISTSIA = 1.1                                      # вільне місце перед завантаженням: розмір ресурсу × 1,1
ORGAN = {'Вища рада правосуддя': 'ВРП', 'Перша дисциплінарна палата': '1ДП',
         'Друга дисциплінарна палата': '2ДП', 'Третя дисциплінарна палата': '3ДП'}
PAL = {'1': 'Перша дисциплінарна палата', '1дп': 'Перша дисциплінарна палата',
       '2': 'Друга дисциплінарна палата', '2дп': 'Друга дисциплінарна палата',
       '3': 'Третя дисциплінарна палата', '3дп': 'Третя дисциплінарна палата',
       'vrp': 'Вища рада правосуддя', 'врп': 'Вища рада правосуддя', '0': 'Вища рада правосуддя'}
SUB = re.compile(r'^\s*(?:про|прo)\s+(притягнення|відмову\s+(?:у|в)\s+притягненні|залишення\s+без\s+змін\s+рішення|'
                 r'скасування\s+(?:повністю\s+|частково\s+)?рішення|часткове\s+скасування\s+рішення|зміну\s+рішення|'
                 r'змін\w*\s+рішення|розгляд\s+скарги\s+.{0,120}?на\s+рішення)', re.I)
APO = str.maketrans({'’': "'", 'ʼ': "'", '`': "'", '´': "'"})


def say(*a):
    print(*a, file=sys.stderr)


@contextlib.contextmanager
def cache_lock(name):
    """Файловий замок на ресурс кешу: одночасні запуски (картки справи, паралельні чати) чекають, а не пишуть разом.

    У файлі замка — хто його тримає (pid і час); той, хто чекає, щохвилини пише, скільки вже чекає і скільки
    завантажено, а після ZAMOK_KHV хвилин зупиняється з поясненням замість безкінечного очікування.
    Замок fcntl знімається й тоді, коли власника вбито (тайм-аут картки справи), тож очікування не вічне."""
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, name + '.lock'), 'a+') as lf:
        try:
            fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            lf.seek(0)
            holder = lf.read().strip() or 'інший процес'
            say(f'Чекаю: кеш «{name}» оновлює {holder}…')
            t0 = last = time.time()
            while True:
                try:
                    fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    break
                except BlockingIOError:
                    pass
                if time.time() - t0 > ZAMOK_KHV * 60:
                    sys.exit(f'Кеш «{name}» понад {ZAMOK_KHV} хв зайнятий ({holder}). Якщо цей процес ще завантажує '
                             f'дані — дочекайтеся його завершення й повторіть запуск; час очікування задає змінна '
                             f'VRP_ZAMOK_KHV (хвилини).{postup(name)}')
                if time.time() - last >= 60:
                    say(f'  … чекаю {round((time.time() - t0) / 60)} хв{postup(name)}')
                    last = time.time()
                time.sleep(2)
        lf.seek(0)
        lf.truncate()
        lf.write(f'pid {os.getpid()} з {dt.datetime.now():%d.%m.%Y %H:%M:%S}')
        lf.flush()
        try:
            yield
        finally:
            lf.seek(0)
            lf.truncate()
            lf.flush()
            fcntl.flock(lf, fcntl.LOCK_UN)


def postup(name):
    """Скільки вже завантажив процес, що тримає замок (за розміром його тимчасового файла)."""
    parts = glob.glob(os.path.join(CACHE, glob.escape(name) + '.part.*'))
    n = sum(os.path.getsize(t) for t in parts if os.path.exists(t))
    return f'; завантажено {n / 1e6:.0f} МБ' if n else ''


def pid_zhyvyi(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def prybraty_syroty(path):
    """Тимчасові файли <файл>.part.<pid>[.body] процесів, яких уже немає (вбитих тайм-аутом картки справи чи аварійно
    завершених), — видалити: інакше кожен перерваний запуск лишає у кеші гігабайти і диск заповнюється."""
    zvilneno = 0
    for t in glob.glob(glob.escape(path) + '.part.*'):
        m = re.match(r'(\d+)', t.rsplit('.part.', 1)[-1])
        if m and not pid_zhyvyi(int(m.group(1))):
            try:
                zvilneno += os.path.getsize(t)
                os.remove(t)
            except FileNotFoundError:
                pass
    if zvilneno:
        say(f'Прибрано незавершені завантаження попередніх запусків: {zvilneno / 1e6:.0f} МБ')


def perevirka_mistsia(path, potribno, nazva):
    """Зупинитися з поясненням, якщо на диску немає місця для завантаження (раніше curl заповнював диск і
    процеси, що чекали замка, висіли без жодного повідомлення)."""
    vilno = shutil.disk_usage(os.path.dirname(path)).free
    if potribno and vilno < potribno:
        sys.exit(f'Недостатньо місця на диску для {nazva}: потрібно ≈{potribno / 1e9:.1f} ГБ, вільно {vilno / 1e9:.1f} ГБ '
                 f'(кеш {CACHE}). Звільніть місце і повторіть запуск.')


def curl_to(url, path, timeout=1800):
    """Завантаження в унікальний тимчасовий файл і атомарна заміна."""
    tmp = f'{path}.part.{os.getpid()}'
    try:
        curl(url, tmp, timeout)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)


def curl(url, out=None, timeout=1800):
    cmd = ['curl', '-sSfL', '--retry', '2', '-m', str(timeout), url]
    if out:
        cmd[1:1] = ['-o', out]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise RuntimeError(f'curl {url}: {r.stderr.decode(errors="ignore").strip()[:300]}')
    return r.stdout


def meta(kind, fresh=False):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f'meta_{kind}.json')
    if not fresh and os.path.exists(p) and time.time() - os.path.getmtime(p) < META_AGE:
        return json.load(open(p))
    try:
        m = json.loads(curl(f'https://data.gov.ua/api/3/action/package_show?id={PKG[kind]}', timeout=90))['result']
        tmp = f'{p}.{os.getpid()}'
        with open(tmp, 'w') as f:
            json.dump(m, f, ensure_ascii=False)
        os.replace(tmp, p)
        return m
    except Exception as e:
        if os.path.exists(p):
            say(f'! data.gov.ua не відповідає ({e}); беру метадані з кешу від '
                f'{dt.datetime.fromtimestamp(os.path.getmtime(p)):%d.%m.%Y %H:%M}')
            return json.load(open(p))
        sys.exit(f'data.gov.ua не відповідає і кешу немає: {e}')


def fmt_of(r):
    """Формат ресурсу без крапок і пробілів у верхньому регістрі: портал пише і «JSON», і «.json»."""
    return (r.get('format') or '').strip(' .').upper()


def pick(kind, fmt, fresh=False):
    """Найсвіжіший ресурс формату fmt без завантаження → (шлях у кеші, ресурс, позначка версії)."""
    m = meta(kind, fresh)
    rs = [r for r in m['resources'] if fmt_of(r) == fmt]
    if not rs:
        sys.exit(f'У наборі {PKG[kind]} немає ресурсу {fmt}')
    r = max(rs, key=lambda r: r.get('last_modified') or r.get('created') or '')
    return os.path.join(CACHE, r['url'].rsplit('/', 1)[-1]), r, r.get('last_modified') or r.get('created') or ''


def resource(kind, fmt, fresh=False):
    """Найсвіжіший ресурс формату fmt ('JSON'/'ZIP') → (шлях, ресурс). Кеш за назвою файлу ресурсу."""
    path, r, stamp = pick(kind, fmt, fresh)
    fetch(path, r, stamp, fresh)
    return path, r


def fetch(path, r, stamp, fresh=False):
    """Завантажити ресурс у кеш, якщо його немає чи на порталі новіша версія (позначка — <файл>.stamp)."""
    name = os.path.basename(path)
    sp = path + '.stamp'

    def stale():
        return not os.path.exists(path) or (os.path.exists(sp) and open(sp).read() != stamp)

    prybraty_syroty(path)       # і тоді, коли кеш свіжий: файли вбитих процесів не мають лишатися на диску
    if fresh or stale():
        with cache_lock(name):
            if fresh or stale():    # поки чекали замка, файл міг завантажити інший процес
                rozmir = int(r.get('size') or 0)
                perevirka_mistsia(path, int(rozmir * ZAPAS_MISTSIA), name)
                say(f'Завантажую {name} ({rozmir / 1e6:.0f} МБ)…')
                try:
                    curl_to(r['url'], path)
                except RuntimeError as e:
                    sys.exit(f'Не вдалося завантажити {name}: {e}. Вільно на диску: '
                             f'{shutil.disk_usage(CACHE).free / 1e9:.1f} ГБ.')
                with open(sp + f'.{os.getpid()}', 'w') as f:
                    f.write(stamp)
                os.replace(sp + f'.{os.getpid()}', sp)


def norm_num(s):
    return re.sub(r'\s|№', '', str(s or '')).lower().replace('дп', 'дп')


def load_json(a):
    path, r = resource('rishennia', 'JSON', a.onovyty)
    d = json.load(open(path, encoding='utf-8'))
    for x in d:
        x['proceedingId'] = [p for p in (x.get('proceedingId') or []) if p]
        x['texts'] = x.get('texts') or []
        x['votingResult'] = x.get('votingResult') or []
        x['decisionNum'] = re.sub(r'\s+', '', (x.get('decisionNum') or '').replace('№', ''))
        x['day'] = (x.get('dateTime') or '')[:10]
        x['org'] = ORGAN.get(x.get('authority'), x.get('authority'))
    last = max(x['day'] for x in d)
    first = min(x['day'] for x in d)
    print(f'# Джерело: data.gov.ua {PKG["rishennia"]}, ресурс «{r.get("name")}» ({path.rsplit("/", 1)[-1]}), '
          f'оновлено {(r.get("last_modified") or "")[:10]}; голосування {first} – {last} ({len(d)} записів). '
          f'Акти після {last} у наборі відсутні.')
    return d


def ddmm(day):
    return f'{day[8:10]}.{day[5:7]}.{day[:4]}' if len(day) >= 10 else day


# ---------- імена ----------

def name_rx(q):
    """«Стояновський В.В.» / «Стояновський Валерій Володимирович» / «Стояновський» → regex для будь-якого відмінка
    й запису (ініціали чи повне ім'я)."""
    q = q.translate(APO).strip()
    parts = [p for p in re.split(r'[\s.]+', q) if p]
    if not parts:
        sys.exit('Порожнє ім\'я')
    sur = parts[0]
    low = sur.lower()
    # основа: відкидаємо закінчення називного відмінка
    for end in ('ський', 'цький', 'зький', 'ська', 'цька', 'зька', 'ий', 'ій', 'ая', 'а', 'я', 'о', 'ь', 'е', 'і', 'ї'):
        if low.endswith(end) and len(low) - len(end) >= 3:
            stem = sur[:len(sur) - len(end)]
            if end in ('ський', 'цький', 'зький', 'ська', 'цька', 'зька'):
                stem = sur[:len(sur) - len(end) + 2]   # «Стояновськ»
            break
    else:
        stem = sur if len(sur) <= 4 else sur[:-1]
    stem = re.escape(stem).replace("'", "['’ʼ`]?")
    rest = parts[1:]
    if not rest:
        return re.compile(rf'(?<![А-ЯІЇЄҐа-яіїєґ]){stem}\w*', re.I)
    ini = [p[0] for p in rest[:2]]
    tail = r'\s*'.join(rf"(?:{i}\.|{i}[\w'’ʼ`]+)" for i in ini)     # «В’ячеслав» — з апострофом
    return re.compile(rf'(?<![А-ЯІЇЄҐа-яіїєґ]){stem}\w*\s+{tail}', re.I)


def sud_match(q):
    """Назва суду в будь-якому відмінку: кожне слово запиту (≥ 4 літер) — основою без 3 останніх літер (не коротше 4),
    коротші — цілим словом; збіг, якщо в тексті є всі основи. Основа ≥ 5 літер може бути з однією пропущеною літерою
    («окруж» знаходить і «оружного»). «м.» = «міста»."""
    q = q.translate(APO).lower().replace('м.', 'міста ')
    stems = []
    for w in re.findall(r"[а-яіїєґ'a-z0-9]+", q):
        stems.append(w if len(w) < 4 else w[:max(4, len(w) - 3)])

    def ok(st, hay):
        if st in hay:
            return True
        return len(st) >= 5 and any(st[:i] + st[i + 1:] in hay for i in range(1, len(st) - 1))

    def match(text):
        hay = re.sub(r'\s+', ' ', (text or '').translate(APO).lower().replace('м.', 'міста '))
        return bool(stems) and all(ok(st, hay) for st in stems)
    return match


VT = re.compile(r'(?is)скарг\w*\s+(?P<who>.{3,220}?)\s+(?:стосовно|щодо)\s+(?:судді|суддів)\s+(?P<judge>.{5,700}?)'
                r'(?=\s+(?:залишити|та\s+повернути|повернути|відмовити)|\s*[;]|\s*$)')


def vote_parts(x):
    t = re.sub(r'\s+', ' ', x.get('votingTitle') or '')
    m = VT.search(t)
    who, judge = (m['who'].strip(' ,'), m['judge'].strip(' ,.')) if m else ('', '')
    who = re.split(r'\s+(?:від\s+\d|в\s+частині|за\s+вхідним|№)', who)[0].strip(' ,')
    low = t.lower()
    if 'відмовити у відкритті' in low or 'відмовити в відкритті' in low:
        res = 'відмова у відкритті'
    elif 'залишити без розгляду' in low and 'повернути' in low:
        res = 'залишено без розгляду, повернуто'
    elif 'залишити без розгляду' in low:
        res = 'залишено без розгляду'
    elif re.search(r'відкрити\s+дисциплінарн', low):
        res = 'відкрито справу'
    elif re.search(r'повернути', low):
        res = 'повернуто'
    elif re.search(r'притягнути', low):
        res = 'притягнуто'
    elif re.search(r'відмовити\s+(у|в)\s+притягненні', low):
        res = 'відмовлено у притягненні'
    else:
        res = re.sub(r'^\s*Про\s+', '', x.get('title') or '')[:80]
    return who, judge, res, t


# ---------- тексти ----------

def texts_dir(a):
    path, r = resource('rishennia', 'ZIP', a.onovyty)
    d = os.path.join(CACHE, 'teksty_' + os.path.basename(path).rsplit('.', 1)[0])
    if not os.path.exists(os.path.join(d, '.ok')):
        with cache_lock(os.path.basename(d)):
            if not os.path.exists(os.path.join(d, '.ok')):    # інший процес міг розпакувати, поки чекали
                unpack(path, d, r)
    return d


def unpack(path, d, r):
    """Розпаковування архіву текстів у теку кешу (лише під замком, із texts_dir)."""
    say(f'Розпаковую {os.path.basename(path)} (один раз, ~1–3 хв)…')
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    try:
        n, obsiah = br.rozpakuvaty(path, d, maks_obsiah=LIMIT_OBSIAH, maks_failiv=LIMIT_FAILIV)
    except br.PomylkaArkhivu as e:
        shutil.rmtree(d, ignore_errors=True)
        sys.exit(f'Архів {os.path.basename(path)} не розпаковано: {e}')
    open(os.path.join(d, '.ok'), 'w').write(r.get('last_modified') or '')


def to_text(fp):
    """Текст файла акта; кеш поруч (.txt)."""
    tp = fp + '.txt'
    if os.path.exists(tp):
        return open(tp, encoding='utf-8', errors='ignore').read()
    ext = fp.rsplit('.', 1)[-1].lower()
    t = ''
    try:
        if ext == 'docx':
            import docx
            t = '\n'.join(p.text for p in docx.Document(fp).paragraphs)
        elif ext == 'rtf':
            try:
                from striprtf.striprtf import rtf_to_text
            except ImportError:
                sys.exit('Немає пакета «striprtf». Встановіть залежності окремою командою: bash get.sh (або python3 -m pip install -q --break-system-packages striprtf)')
            t = rtf_to_text(open(fp, encoding='latin-1', errors='ignore').read(), errors='ignore')
        elif ext == 'pdf':
            t = subprocess.run(['pdftotext', '-layout', fp, '-'], capture_output=True, timeout=120).stdout.decode('utf-8', 'ignore')
        elif ext == 'doc':
            out = os.path.dirname(fp)
            subprocess.run(['soffice', '--headless', '--convert-to', 'txt:Text', '--outdir', out + '/.soffice', fp],
                           capture_output=True, timeout=180)
            q = os.path.join(out, '.soffice', os.path.basename(fp).rsplit('.', 1)[0] + '.txt')
            if os.path.exists(q):
                t = open(q, encoding='utf-8', errors='ignore').read()
    except Exception as e:
        say(f'! {os.path.basename(fp)}: {e}')
    open(tp, 'w', encoding='utf-8').write(t)
    return t


def file_path(tdir, name):
    p = os.path.join(tdir, name)
    if os.path.exists(p):
        return p
    hits = glob.glob(os.path.join(tdir, '**', glob.escape(name)), recursive=True)
    return hits[0] if hits else None


def complaint_block(text, who_rx):
    """Абзац «N) До ВРП надійшла скарга …» про цього скаржника: номер скарги, інспектор, пропозиція, підстава."""
    tt = re.sub(r'\s+', ' ', text)
    parts = re.split(r'(?i)(?=(?:\b\d+\)\s*)?до\s+вищої\s+ради\s+правосуддя\s+надійшл)', tt)
    out = []
    for p in parts[1:]:
        p = p[:2500]
        if not who_rx.search(p[:500]):
            continue
        nums = re.findall(r'№\s*([А-ЯІЇЄҐ]{1,3}-\d+/\d+/\d+-\d+)', p[:900])
        ins = re.search(r'інспектор\w*\s+Вищої ради правосуддя\s*[–-]\s*доповідач\w*\s+([А-ЯІЇЄҐ][а-яіїєґ’\'-]+\s+'
                        r'[А-ЯІЇЄҐ]\.\s?[А-ЯІЇЄҐ]\.)\s+скла\w*\s+висновок\s+про\s+(.{5,140}?)(?:,|\.)', p)
        gr = re.findall(r'пункт\w*\s+(\d+)\s+частини\s+першої\s+статті\s+(4[345])', p)
        out.append({'skargy': ', '.join(dict.fromkeys(nums)), 'inspektor': ins[1] if ins else '',
                    'vysnovok': ins[2] if ins else '',
                    'pidstava': '; '.join(dict.fromkeys(f'п. {g[0]} ч. 1 ст. {g[1]}' for g in gr))})
    return out


# ---------- команди ----------

def write(rows, cols, a, sep='\t'):
    if a.out:
        sep = ',' if a.out.endswith('.csv') else '\t'
        with open(a.out, 'w', encoding='utf-8-sig' if sep == ',' else 'utf-8', newline='') as f:
            w = csv.writer(f, delimiter=sep)
            w.writerow(cols)
            w.writerows([[r.get(c, '') for c in cols] for r in rows])
        print(f'# Записано {len(rows)} рядків у {a.out}')
    else:
        print('\t'.join(cols))
        for r in rows:
            print('\t'.join(str(r.get(c, '')).replace('\t', ' ') for c in cols))


def cmd_stan(a):
    for k in PKG:
        m = meta(k, a.onovyty)
        print(f'== {k}: {m["title"][:110]}\n   https://data.gov.ua/dataset/{PKG[k]}  змінено {m["metadata_modified"][:10]}')
        rs = sorted(m['resources'], key=lambda r: r.get('last_modified') or r.get('created') or '', reverse=True)
        if k in ('rishennia', 'akty'):
            rs = sorted(rs, key=lambda r: r.get('name') or '')
        elif len(rs) > 3:      # у наборах стягнень — десятки щотижневих знімків 2020–2022 рр.
            print(f'   ресурсів {len(rs)}; три найновіші:')
            rs = rs[:3]
        for r in rs:
            print(f'   {fmt_of(r) or "?":5} {(r.get("size") or 0) / 1e6:8.1f} МБ  {(r.get("last_modified") or r.get("created") or "")[:10]}  {(r.get("name") or "").strip()[:90]}')
    d = load_json(a)
    c = collections.Counter((x['org'], x['day'][:4]) for x in d)
    docs = {(x['decisionNum'], x['day']) for x in d}
    print(f'# Документів (номер + дата): {len(docs)}; голосувань: {len(d)}')
    for o in ('ВРП', '1ДП', '2ДП', '3ДП'):
        print(f'   {o}: ' + ', '.join(f'{y} — {c[(o, y)]}' for y in sorted({x["day"][:4] for x in d})))


def search_votes(d, rx, field):
    rows = []
    for x in d:
        who, judge, res, t = vote_parts(x)
        hay = who if field == 'who' else judge
        if not hay and field == 'who':      # рішення ВРП і по суті: скаржник у назві чи тексті голосування
            hay = (x.get('title') or '') + ' ' + t
        if not hay and field == 'judge':
            hay = (x.get('title') or '') + ' ' + t
        if rx.search(hay):
            rows.append({'data': ddmm(x['day']), 'organ': x['org'], 'nomer': x['decisionNum'], 'rezultat': res,
                         'skarzhnyk': who, 'suddia': judge, 'fail': '; '.join(x['texts']),
                         'nazva': re.sub(r'\s+', ' ', x.get('title') or '')[:200], '_x': x})
    rows.sort(key=lambda r: (r['_x']['day'], r['nomer']))
    return rows


def add_texts(rows, a, rx_who):
    tdir = texts_dir(a)
    for r in rows:
        blocks = []
        for n in r['_x']['texts']:
            fp = file_path(tdir, n)
            if fp:
                blocks += complaint_block(to_text(fp), rx_who)
        if blocks:
            for k in ('skargy', 'inspektor', 'vysnovok', 'pidstava'):
                r[k] = ' | '.join(dict.fromkeys(b[k] for b in blocks if b[k]))


def variants(rows, key):
    c = collections.Counter(re.sub(r'\s+', ' ', r[key]) for r in rows if r[key])
    if len(c) > 1:
        print(f'# Варіанти запису ({key}) — перевірте тезок: ' + '; '.join(f'{k} — {v}' for k, v in c.most_common(8)))


def cmd_skarzhnyk(a):
    d = load_json(a)
    rx = name_rx(a.imia)
    rows = search_votes(d, rx, 'who')
    if a.suddia:
        rj = name_rx(a.suddia)
        rows = [r for r in rows if rj.search(r['suddia'] or r['nazva'])]
    if a.teksty and rows:
        add_texts(rows, a, rx)
    print(f'# Скаржник «{a.imia}»{" щодо судді «" + a.suddia + "»" if a.suddia else ""}: {len(rows)} голосувань у '
          f'{len({(r["nomer"], r["data"]) for r in rows})} актах')
    variants(rows, 'skarzhnyk')
    cols = ['data', 'organ', 'nomer', 'rezultat', 'skarzhnyk', 'suddia', 'fail']
    if a.teksty:
        cols += ['skargy', 'inspektor', 'vysnovok', 'pidstava']
    write(rows, cols, a)


def cmd_suddia(a):
    d = load_json(a)
    rx = name_rx(a.imia)
    rows = search_votes(d, rx, 'judge')
    if a.sud:
        m = sud_match(a.sud)
        rows = [r for r in rows if m(r['suddia'] or vote_parts(r['_x'])[3] or r['nazva'])]
    if a.teksty and rows:
        add_texts(rows, a, re.compile('.'))
    print(f'# Суддя «{a.imia}»{" (" + a.sud + ")" if a.sud else ""}: {len(rows)} голосувань у '
          f'{len({(r["nomer"], r["data"]) for r in rows})} актах')
    variants(rows, 'suddia')
    cols = ['data', 'organ', 'nomer', 'rezultat', 'skarzhnyk', 'suddia', 'fail']
    write(rows, cols + (['skargy', 'inspektor', 'vysnovok', 'pidstava'] if a.teksty else []), a)


def short(v):
    p = v.split()
    if len(p) >= 3:
        return f'{p[0].capitalize()} {p[1][0]}.{p[2][0]}.'
    return v.title()


def cmd_sklad(a):
    d = load_json(a)
    orgs = [PAL[a.palata.lower()]] if a.palata else ['Перша дисциплінарна палата', 'Друга дисциплінарна палата',
                                                       'Третя дисциплінарна палата']
    for o in orgs:
        days = sorted({x['day'] for x in d if x['authority'] == o})
        if a.data in days:
            pick = [a.data]
            note = ''
        else:
            before = [x for x in days if x < a.data][-1:]
            after = [x for x in days if x > a.data][:1]
            pick = before + after
            note = ' (засідання цього дня в наборі немає; найближчі: ' + ', '.join(ddmm(p) for p in pick) + ')'
        print(f'== {o}{note}')
        for p in pick:
            c = collections.Counter()
            n = 0
            for x in d:
                if x['authority'] == o and x['day'] == p:
                    n += 1
                    for v in x['votingResult']:
                        c[v.get('voterName', '').strip()] += 1
            print(f'   {ddmm(p)}: голосувань {n}; голосували: ' + ', '.join(f'{short(k)} ({v})' for k, v in sorted(c.items())))
    print('# Головуючого набір не зазначає — брати з тексту ухвали чи рішення («у складі головуючого – …»).')


class RegKeys(set):
    """Номери реєстру + пари «номер без суфікса, дата» (з колонки date або назви файлу): описка в номері
    («15-19» замість «15-18») не дає хибного «немає в реєстрі»."""
    def __init__(self, R):
        super().__init__(norm_num(r['number']) for r in R)
        self.pd = set()
        for r in R:
            p = norm_num(r['number']).split('/')[0]
            for d in [r.get('date') or ''] + re.findall(r'\d\d\.\d\d\.\d{4}', r.get('title') or ''):
                if d:
                    self.pd.add((p, d))

    def has(self, num, day):
        return norm_num(num) in self or (norm_num(num).split('/')[0], ddmm(day) if '-' in day else day) in self.pd


def reg_rows(path):
    R = list(csv.DictReader(open(path, encoding='utf-8')))
    return R, RegKeys(R)


def cmd_zvirka(a):
    reg = a.reiestr or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Реєстр_рішень_ВРП.csv')
    R, RN = reg_rows(reg)
    d = load_json(a)
    last = max(x['day'] for x in d)
    first = min(x['day'] for x in d)
    out = []
    seen = set()
    for x in d:
        k = (x['decisionNum'], x['day'])
        if k in seen or not SUB.search(x.get('title') or ''):
            continue
        seen.add(k)
        if not RN.has(x['decisionNum'], x['day']):
            out.append({'dzherelo': 'rishennia JSON', 'data': ddmm(x['day']), 'nomer': x['decisionNum'], 'organ': x['org'],
                        'nazva': re.sub(r'\s+', ' ', x['title']), 'fail': '; '.join(x['texts']) or '(тексту немає)',
                        'posylannia': '', 'golosy': f'{x.get("votingFor")}/{x.get("votingAgainst")}'})
    # окремі думки (файли «_od» в архіві)
    try:
        tdir = texts_dir(a)
        reg_od = {re.split(r'[_.]', r['title'])[0] + '_' + (re.search(r'\d\d\.\d\d\.\d{4}', r['title']) or [''])[0]
                  for r in R if 'окрем' in r['folder'].lower() or '_od' in r['title'].lower()}
        for fp in sorted(glob.glob(os.path.join(tdir, '**', '*_od*'), recursive=True)):
            if fp.endswith('.txt'):
                continue
            n = os.path.basename(fp)
            m = re.match(r'(\d+)[_ ,-]+(\d\d\.\d\d\.\d{4})', n)
            if m and f'{m[1]}_{m[2]}' not in reg_od:
                out.append({'dzherelo': 'rishennia архів', 'data': m[2], 'nomer': m[1], 'organ': '',
                            'nazva': 'Окрема думка (у реєстрі немає)', 'fail': n, 'posylannia': '', 'golosy': ''})
    except SystemExit:
        raise
    except Exception as e:
        print(f'# ! Окремі думки не перевірено: {e}')
    if a.xlsx:
        out += zvirka_xlsx(a, RN, {o['nomer'] for o in out})
    # зворотна звірка: рядки реєстру в періоді JSON, яких немає в JSON
    J = {norm_num(x['decisionNum']) for x in d}
    back = []
    for r in R:
        m = re.match(r'(\d\d)\.(\d\d)\.(\d{4})', r['date'] or '')
        if not m:
            continue
        iso = f'{m[3]}-{m[2]}-{m[1]}'
        if first <= iso <= last and norm_num(r['number']) not in J:
            back.append(f'{r["date"]} {r["number"]} ({r["folder"]})')
    out.sort(key=lambda o: (o['data'][-4:], o['data'][3:5], o['data'][:2]))
    print(f'# Реєстр: {reg} ({len(R)} рядків). Немає в реєстрі: {len(out)}.')
    print(f'# Рядки реєстру за {ddmm(first)}–{ddmm(last)}, яких немає в JSON за номером ({len(back)}; часто — описка '
          f'в номері): ' + '; '.join(back[:40]))
    write(out, ['dzherelo', 'data', 'nomer', 'organ', 'nazva', 'fail', 'posylannia', 'golosy'], a)


def xlsx_lists(a, single):
    try:
        import openpyxl
    except ImportError:
        sys.exit('Немає пакета «openpyxl». Встановіть залежності окремою командою: bash get.sh (або python3 -m pip install -q --break-system-packages openpyxl)')
    m = meta('akty', a.onovyty)
    rows = []
    for r in m['resources']:
        if (r.get('format') or '').upper() not in ('XLSX', 'XLS'):
            continue
        name = r['url'].rsplit('/', 1)[-1]
        if ('single' in name) != single or 'onovleno' in name:
            continue
        p = os.path.join(CACHE, name)
        if a.onovyty or not os.path.exists(p):
            with cache_lock(name):
                if a.onovyty or not os.path.exists(p):
                    curl_to(r['url'], p, 300)
        ws = openpyxl.load_workbook(p, read_only=True).worksheets[0]
        it = ws.iter_rows(values_only=True)
        hdr = [str(c).strip().lower() if c else '' for c in next(it)]
        next(it, None)          # другий рядок — українські назви стовпців
        for v in it:
            if not any(v):
                continue
            x = dict(zip(hdr, v))
            x['_res'] = name
            rows.append(x)
    return rows


def zvirka_xlsx(a, RN, have):
    out = []
    for x in xlsx_lists(a, single=False):
        t = re.sub(r'\s+', ' ', str(x.get('title') or ''))
        n = re.sub(r'\s|№', '', str(x.get('number') or ''))
        dd = str(x.get('date') or '')[:10]
        if SUB.search(t) and not RN.has(n, dd) and n not in have:
            out.append({'dzherelo': x['_res'], 'data': ddmm(dd), 'nomer': n, 'organ': '', 'nazva': t, 'fail': '',
                        'posylannia': x.get('link') or x.get('url') or '',
                        'golosy': f'{x.get("vote_for") or ""}/{x.get("vote_agains") or ""}'})
    return out


def cmd_poshuk(a):
    d = load_json(a)
    rx = re.compile(a.vyraz, re.I)
    org = PAL.get((a.organ or '').lower())
    docs = {}
    for x in d:
        if org and x['authority'] != org:
            continue
        if a.vid and x['day'] < a.vid or a.do and x['day'] > a.do:
            continue
        for n in x['texts']:
            docs.setdefault(n, x)
    tdir = texts_dir(a)
    print(f'# Переглядаю {len(docs)} файлів (DOC — через LibreOffice, перший раз повільно; звужуйте --organ/--vid/--do)')
    hits = 0
    for n, x in sorted(docs.items(), key=lambda kv: kv[1]['day']):
        fp = file_path(tdir, n)
        if not fp:
            continue
        t = re.sub(r'\s+', ' ', to_text(fp))
        ms = list(rx.finditer(t))
        if not ms:
            continue
        hits += 1
        nazva = re.sub(r'\s+', ' ', x['title'])[:160]    # окремо від f-рядка: зворотна риска у виразі f-рядка — лише з Python 3.12
        print(f'\n== {ddmm(x["day"])} {x["org"]} № {x["decisionNum"]} — {n}\n   {nazva}')
        for m in ms[:a.max]:
            s = max(0, m.start() - a.context)
            print('   …' + t[s:m.end() + a.context] + '…')
        if a.limit and hits >= a.limit:
            print(f'# Зупинено на {hits} документах (--limit)')
            break
    print(f'\n# Документів зі збігом: {hits}')


def cmd_tekst(a):
    d = load_json(a)
    n = norm_num(a.nomer)
    xs = [x for x in d if norm_num(x['decisionNum']) == n and (not a.data or x['day'] == a.data)]
    if not xs:
        sys.exit(f'Акта № {a.nomer} у наборі немає (охоплення — див. перший рядок).')
    tdir = texts_dir(a)
    os.makedirs(a.dir, exist_ok=True)
    names = sorted({t for x in xs for t in x['texts']})
    # додатки й окремі думки до того самого акта
    day = xs[0]['day']
    base = f'{n.split("/")[0]}_{ddmm(day)}'
    names += [os.path.basename(p) for p in glob.glob(os.path.join(tdir, '**', base + '*'), recursive=True)
              if not p.endswith('.txt') and os.path.basename(p) not in names]
    for t in names:
        fp = file_path(tdir, t)
        if fp:
            shutil.copy(fp, os.path.join(a.dir, t))
            print(os.path.join(a.dir, t))
        else:
            print(f'! {t} — в архіві немає')
    print(f'# {xs[0]["org"]} № {xs[0]["decisionNum"]} від {ddmm(day)}: {re.sub(chr(10), " ", xs[0]["title"])[:200]}; '
          f'голосувань {len(xs)}; «за» / «проти»: ' + ', '.join(f'{x.get("votingFor")}/{x.get("votingAgainst")}' for x in xs[:10]))


def cmd_odnoosibni(a):
    rows = xlsx_lists(a, single=True)
    out = []
    rx = re.compile(a.nazva, re.I) if a.nazva else None
    khto = name_rx(a.khto) if a.khto else None
    for x in rows:
        dd = x.get('date')
        dd = dd.strftime('%Y-%m-%d') if hasattr(dd, 'strftime') else str(dd or '')[:10]
        if a.rik and not dd.startswith(str(a.rik)):
            continue
        member = re.sub(r'\s+', ' ', str(x.get('member') or '')).strip()
        if khto and not khto.search(re.sub(r'^([А-ЯІЇЄҐ]\.\s?[А-ЯІЇЄҐ]\.)\s?(.+)$', r'\2 \1', member)):
            continue
        t = re.sub(r'\s+', ' ', str(x.get('title') or ''))
        if rx and not rx.search(t):
            continue
        out.append({'data': ddmm(dd), 'nomer': x.get('number'), 'khto': member, 'nazva': t,
                    'posylannia': x.get('link') or x.get('url') or '', 'resurs': x['_res']})
    c = collections.Counter(re.sub(r'^\s*Про\s+', '', o['nazva'])[:45] for o in out)
    print(f'# Одноосібні акти (data.gov.ua {PKG["akty"]}): {len(out)}. Найчастіші: ' +
          '; '.join(f'{k}… — {v}' for k, v in c.most_common(5)))
    print('# З 2025 р. стовпець «Член ВРП» містить дисциплінарного інспектора. Дати з помилками (напр. 2027-03-27) — як у джерелі.')
    write(out, ['data', 'nomer', 'khto', 'nazva', 'posylannia', 'resurs'], a)


# ---------- спільне для наборів розподілу, порядків денних і стягнень ----------

NUM = re.compile(r'(?<![\w/-])([А-ЯІЇЄҐA-Z]{0,3}-?\d+/\d+/\d+-\d+)')
LAT = str.maketrans('ABCEHIKMOPTXY', 'АВСЕНІКМОРТХУ')


def num_key(s):
    """Номер матеріалу для порівняння: без пробілів, «№», «вх.», латиниця → кирилиця, великі літери."""
    s = re.sub(r'\s|№|вх\.?', '', str(s or ''), flags=re.I).upper().translate(LAT)
    return s.replace('–', '-').replace('—', '-')


def num_match(q):
    """«К-2972/6/7-24» — точно (середня частина — номер окремої скарги особи); «К-2972/7-24» — будь-яка середня."""
    k = num_key(q)
    m = re.fullmatch(r'(.*?\d+)/(\d+-\d+)', k)
    if m and k.count('/') == 1:
        rx = re.compile(re.escape(m[1]) + r'/\d+/' + re.escape(m[2]))
        return lambda s: bool(rx.fullmatch(num_key(s)))
    return lambda s: num_key(s) == k


def iso(d):
    """«ДД.ММ.РРРР», datetime чи «РРРР-ММ-ДДT…» → «РРРР-ММ-ДД» (порожньо, якщо дати немає)."""
    if hasattr(d, 'strftime'):
        return d.strftime('%Y-%m-%d')
    s = str(d or '').strip()
    m = re.search(r'(\d{1,2})\.(\d{1,2})\.(\d{4})', s)
    if m:
        return f'{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}'
    m = re.match(r'\d{4}-\d\d-\d\d', s)
    return m[0] if m else ''


def in_period(day, a):
    return day and (not a.vid or day >= a.vid) and (not a.do or day <= a.do) or (not day and not a.vid and not a.do)


def stdout_limit(rows, a):
    if not a.out and a.limit and len(rows) > a.limit:
        print(f'# Показано перші {a.limit} з {len(rows)} рядків (--limit 0 — усі, --out файл — у файл)')
        return rows[:a.limit]
    return rows


def short_name(v):
    """«Плескач Вячеслав Юрійович» → «Плескач В.Ю.»; уже скорочене лишається."""
    v = re.sub(r'\s+', ' ', str(v or '')).strip()
    p = v.split(' ')
    if len(p) == 3 and all(len(x) > 2 for x in p[1:]) and not any('.' in x for x in p):
        return f'{p[0]} {p[1][0]}.{p[2][0]}.'
    return v


# ---------- rozpodil: автоматизований розподіл (83d567d1) ----------

IDX_VER = 2
TYP = {'Член Вищої ради правосуддя': 'член ВРП', 'Дициплінарний інспектор Вищої ради правосуддя': 'інспектор',
       'Дисциплінарний інспектор Вищої ради правосуддя': 'інспектор'}


def ijson_mod():
    try:
        import ijson
    except ImportError:
        sys.exit('Немає пакета «ijson» (потоковий розбір distributions.json, 1,7 ГБ). Встановіть залежності окремою '
                 'командою: bash get.sh (або python3 -m pip install -q --break-system-packages ijson)')
    return ijson


def compact(x):
    """Запис розподілу без reportText і списку обраних членів: лише те, що потрібно для пошуку й таблиці."""
    s = x.get('assign') or {}
    return {'i': x.get('id'), 'n': (x.get('caseNum') or '').strip(), 'r': (x.get('received') or '')[:10],
            'c': (x.get('caseCategory') or '').strip(), 'e': re.sub(r'\s+', ' ', x.get('essence') or '').strip(),
            'p': x.get('proceedingNum'),
            'u': [[re.sub(r'\s+', ' ', p.get('name') or '').strip(), (p.get('roleName') or '').strip(), p.get('role') or '',
                   re.sub(r'\s+', ' ', p.get('workplaceName') or '').strip()] for p in x.get('parties') or []],
            'a': re.sub(r'^0000.*', '', s.get('assignDate') or '')[:16].replace('T', ' '), 's': re.sub(r'\s+', ' ', s.get('speaker') or '').strip(),
            't': TYP.get((s.get('speakerType') or '').strip(), (s.get('speakerType') or '').strip()),
            'url': s.get('reportUrl') or '', 'v': len(s.get('membersSelect') or []) or None,
            'x': [[d.get('name') or '', d.get('reason') or ''] for d in s.get('membersDeselect') or [] if isinstance(d, dict)]}


def rozpodil_index(a):
    """Компактний індекс у кеші; перебудовується, коли на порталі новий ресурс. → (записи, заголовок)."""
    import gzip
    path, r, stamp = pick('rozpodil', 'JSON', a.onovyty)
    ip = os.path.join(CACHE, 'rozpodil_indeks.jsonl.gz')
    want = {'ver': IDX_VER, 'stamp': stamp, 'url': r['url']}

    def header():
        try:
            with gzip.open(ip, 'rt', encoding='utf-8') as f:
                return json.loads(f.readline())
        except Exception:
            return {}

    def valid():
        h = header()
        return all(h.get(k) == v for k, v in want.items())

    prybraty_syroty(path)       # файли вбитих процесів прибираються й тоді, коли індекс свіжий і завантаження немає
    prybraty_syroty(ip)
    if a.onovyty or not valid():
        ijson = ijson_mod()
        with cache_lock('rozpodil_indeks'):
            if a.onovyty or not valid():
                fetch(path, r, stamp, a.onovyty)
                prybraty_syroty(ip)
                say(f'Будую індекс розподілу з {os.path.basename(path)} (один раз, ≈1 хв)…')
                tmp = f'{ip}.part.{os.getpid()}'
                n, days = 0, []
                try:
                    with open(path, 'rb') as f, gzip.open(tmp + '.body', 'wt', encoding='utf-8') as g:
                        for x in ijson.items(f, 'item'):
                            c = compact(x)
                            g.write(json.dumps(c, ensure_ascii=False, separators=(',', ':')) + '\n')
                            n += 1
                            if c['r']:
                                days.append(c['r'])
                    h = dict(want, zapysiv=n, vid=min(days), do=max(days), name=(r.get('name') or '').strip(),
                             zbudovano=dt.datetime.now().strftime('%Y-%m-%d %H:%M'))
                    with gzip.open(tmp, 'wt', encoding='utf-8') as g, gzip.open(tmp + '.body', 'rt', encoding='utf-8') as b:
                        g.write(json.dumps(h, ensure_ascii=False) + '\n')
                        shutil.copyfileobj(b, g)
                    os.replace(tmp, ip)
                finally:
                    for t in (tmp, tmp + '.body'):
                        if os.path.exists(t):
                            os.remove(t)
    with gzip.open(ip, 'rt', encoding='utf-8') as f:
        h = json.loads(f.readline())
        rows = [json.loads(line) for line in f]
    return rows, h


def zvity(ids, a):
    """Повні звіти про розподіл (reportText) для записів з ids — потоково з distributions.json."""
    ijson = ijson_mod()
    path, r, stamp = pick('rozpodil', 'JSON', False)
    fetch(path, r, stamp)
    say(f'Шукаю звіти в {os.path.basename(path)} (≈15 с)…')
    out = {}
    with open(path, 'rb') as f:
        for x in ijson.items(f, 'item'):
            if x.get('id') in ids:
                out[x['id']] = ((x.get('assign') or {}).get('reportText') or '').replace('\r\n', '\n').replace('\r', '\n')
                if len(out) == len(ids):
                    break
    return out


def parties(c, roles):
    return [p for p in c['u'] if p[2] in roles]


JUDGE = ('суддя',)
COMPL = ('скаржник', 'представик')


def cmd_rozpodil(a):
    if not any([a.skarzhnyk, a.suddia, a.sud, a.uchasnyk, a.nomer, a.dopovidach, a.kategoriia, a.sut]):
        sys.exit('Потрібен хоч один фільтр: --skarzhnyk, --suddia, --sud, --uchasnyk, --nomer, --dopovidach, '
                 '--kategoriia чи --sut (лише період — забагато записів).')
    R, h = rozpodil_index(a)
    print(f'# Джерело: data.gov.ua {PKG["rozpodil"]}, ресурс «{h.get("name")}», оновлено {h["stamp"][:10]}; '
          f'{h["zapysiv"]} розподілів, надходження {h["vid"]} – {h["do"]}. Розподіл — не результат: рішення за '
          f'скаргою брати з ухвали чи набору рішень (skarzhnyk, suddia).')
    rs = name_rx(a.skarzhnyk) if a.skarzhnyk else None
    rj = name_rx(a.suddia) if a.suddia else None
    ru = name_rx(a.uchasnyk) if a.uchasnyk else None
    rd = name_rx(a.dopovidach) if a.dopovidach else None
    sm = sud_match(a.sud) if a.sud else None
    nm = num_match(a.nomer) if a.nomer else None
    rk = re.compile(a.kategoriia, re.I) if a.kategoriia else None
    re_ = re.compile(a.sut, re.I) if a.sut else None
    typ = {'chlen': 'член ВРП', 'inspektor': 'інспектор'}.get(a.typ or '')
    found, hit_names = [], collections.Counter()
    for c in R:
        if (a.vid or a.do) and not in_period(c['r'], a):
            continue
        if nm and not nm(c['n']) or rk and not rk.search(c['c']) or re_ and not re_.search(c['e']):
            continue
        if typ and c['t'] != typ or rd and not rd.search(c['s']):
            continue
        if rs:
            hs = [p[0] for p in parties(c, COMPL) if rs.search(p[0].translate(APO))]
            if not hs:
                continue
            hit_names.update(hs)
        if rj or sm:
            js = [p for p in parties(c, JUDGE) if (not rj or rj.search(p[0].translate(APO))) and (not sm or sm(p[3]))]
            if not js and rj and not sm:      # суддя без ролі «суддя» (старі записи) — в суті «(суддя …)»
                js = [['', '', '', '']] if rj.search(c['e'].translate(APO)) else []
            if not js:
                continue
            hit_names.update(p[0] for p in js if p[0] and rj)
        if ru:
            hs = [p[0] for p in c['u'] if ru.search(p[0].translate(APO))]
            if not hs:
                continue
            hit_names.update(hs)
        found.append(c)
    found.sort(key=lambda c: (c['r'], c['n'], c['a']), reverse=bool(a.novishi))
    nums = collections.Counter(c['n'] for c in found)
    print(f'# Знайдено розподілів: {len(found)}, матеріалів (номерів): {len(nums)}; розподілено більше одного разу: '
          f'{sum(1 for v in nums.values() if v > 1)}')
    if found:
        yc = collections.Counter(c['r'][:4] for c in found)
        print('# За роком надходження: ' + ', '.join(f'{y} — {yc[y]}' for y in sorted(yc)))
        if not a.dopovidach:
            sc = collections.Counter(short_name(c['s']) + (' (інсп.)' if c['t'] == 'інспектор' else '') for c in found)
            print('# Доповідачі: ' + '; '.join(f'{k} — {v}' for k, v in sc.most_common(10)))
        else:
            cc = collections.Counter(c['c'] for c in found)
            print('# Категорії: ' + '; '.join(f'{k} — {v}' for k, v in cc.most_common(6)))
    if len(hit_names) > 1:
        print('# Варіанти запису ПІБ — перевірте тезок: ' + '; '.join(f'{k} — {v}' for k, v in hit_names.most_common(10)))
    if a.skarzhnyk or a.uchasnyk:
        print('# ПІБ скаржників — персональні дані: брати лише для доводів цієї скарги.')
    rows = []
    for c in found:
        js = parties(c, JUDGE)
        rows.append({'nadiishlo': ddmm(c['r']), 'nomer': c['n'], 'kategoriia': c['c'],
                     'skarzhnyk': '; '.join(p[0] for p in parties(c, COMPL)),
                     'suddia': '; '.join(p[0] for p in js), 'sud': '; '.join(dict.fromkeys(p[3] for p in js if p[3])),
                     'inshi': '; '.join(f'{p[0]} ({p[1]})' for p in c['u'] if p[2] not in JUDGE + COMPL),
                     'dopovidach': c['s'], 'typ': c['t'],
                     'rozpodil': (ddmm(c['a'][:10]) + c['a'][10:]) if c['a'] else '',
                     'vykliucheno': '; '.join(f'{x[0]} ({x[1]})' if x[1] else x[0] for x in c['x']),
                     'sut': c['e'] if a.out else c['e'][:200], 'zvit': c['url'], '_i': c['i']})
    cols = ['nadiishlo', 'nomer', 'kategoriia', 'skarzhnyk', 'suddia', 'sud', 'dopovidach', 'typ', 'rozpodil',
            'vykliucheno', 'sut']
    if a.out:
        cols += ['inshi', 'zvit']
    write(stdout_limit(rows, a), cols, a)
    if a.zvit:
        if not rows:
            return
        if len(rows) > 30:
            print(f'# --zvit: знайдено {len(rows)} розподілів; звіти видаються не більше ніж для 30 — звузьте фільтр '
                  f'(--nomer, --vid/--do).')
            return
        zv = zvity({r['_i'] for r in rows}, a)
        for r in rows:
            print(f'\n== Звіт про розподіл: {r["nomer"]}, {r["rozpodil"]}, доповідач {r["dopovidach"]} ({r["typ"]})')
            print(zv.get(r['_i']) or '(звіту в записі немає)')


# ---------- poriadok: проєкти порядків денних (9234110d) ----------

ORG_PD = {'вища рада правосуддя': 'ВРП', 'перша дисциплінарна палата': '1ДП', 'друга дисциплінарна палата': '2ДП',
          'третя дисциплінарна палата': '3ДП'}
PAL_PD = {'1': '1ДП', '1дп': '1ДП', '2': '2ДП', '2дп': '2ДП', '3': '3ДП', '3дп': '3ДП', 'vrp': 'ВРП', 'врп': 'ВРП', '0': 'ВРП'}
JSEG = re.compile(r'(?is)(?:щодо|стосовно)\s+(?:судді|суддів)\s+(?P<j>.+?)(?=,\s*відкрит|\s*\(|\s*$)')


def poriadok_resources(a):
    """XLSX набору за роками: рік → найсвіжіший ресурс (рік — з назви файлу, інакше з дати створення)."""
    m = meta('poriadok', a.onovyty)
    by = {}
    for r in m['resources']:
        if fmt_of(r) not in ('XLSX', 'XLS'):
            continue
        y = re.search(r'(20\d\d)', r['url'].rsplit('/', 1)[-1])
        y = y[1] if y else (r.get('created') or '')[:4]
        if y not in by or (r.get('last_modified') or '') > (by[y].get('last_modified') or ''):
            by[y] = r
    return by


def poriadok_rows(r, a):
    """Рядки XLSX одного року (кеш розбору — poriadok_<файл>.json з позначкою версії ресурсу)."""
    path = os.path.join(CACHE, r['url'].rsplit('/', 1)[-1])
    stamp = r.get('last_modified') or r.get('created') or ''
    cp = path + '.rows.json'
    if not a.onovyty and os.path.exists(cp):
        c = json.load(open(cp, encoding='utf-8'))
        if c.get('stamp') == stamp:
            return c['rows']
    try:
        import openpyxl
    except ImportError:
        sys.exit('Немає пакета «openpyxl». Встановіть залежності окремою командою: bash get.sh (або python3 -m pip install -q --break-system-packages openpyxl)')
    fetch(path, r, stamp, a.onovyty)
    ws = openpyxl.load_workbook(path, read_only=True).worksheets[0]
    rows, head = [], {}
    for i, v in enumerate(ws.iter_rows(values_only=True)):
        if i < 2 or not v or not any(v):
            continue
        v = list(v) + [None] * 10
        org = re.sub(r'\s+', ' ', str(v[3] or '')).strip()
        x = {'d': iso(v[1]), 'o': ORG_PD.get(org.lower(), org), 'pd': str(v[2] or '').strip(),
             'p': str(v[4] or '').strip(), 'pp': str(v[5] or '').strip(),
             't': re.sub(r'\s+', ' ', str(v[6] or '')).strip(), 's': re.sub(r'\s+', ' ', str(v[7] or '')).strip(),
             's2': re.sub(r'\s+', ' ', str(v[8] or '')).strip()}
        key = (x['d'], x['o'], x['pd'], x['p'])
        if not x['pp']:
            head[key] = x['t']
            x['h'] = ''
        else:
            x['h'] = head.get(key, '')
        rows.append(x)
    tmp = f'{cp}.{os.getpid()}'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump({'stamp': stamp, 'rows': rows}, f, ensure_ascii=False)
    os.replace(tmp, cp)
    return rows


def pd_parts(t):
    """Текст питання → (частина про суддю, решта — скаржник, представник тощо)."""
    m = JSEG.search(t)
    if not m:
        return '', t
    return m['j'], t[:m.start()] + ' ' + t[m.end():]


def cmd_poriadok(a):
    if a.data:
        a.vid = a.do = a.data
    if not any([a.nomer, a.suddia, a.sud, a.skarzhnyk, a.dopovidach, a.tekst, a.vid, a.do]):
        sys.exit('Потрібен хоч один фільтр: --nomer, --suddia, --sud, --skarzhnyk, --dopovidach, --tekst, --data чи --vid/--do.')
    by = poriadok_resources(a)
    years = sorted(by)
    if a.vid:
        years = [y for y in years if y >= a.vid[:4]]
    if a.do:
        years = [y for y in years if y <= a.do[:4]]
    R = []
    for y in years:
        R += poriadok_rows(by[y], a)
    last = max((x['d'] for x in R if x['d']), default='')
    upd = max(((by[y].get('last_modified') or '')[:10] for y in years), default='')
    print(f'# Джерело: data.gov.ua {PKG["poriadok"]}, XLSX за {", ".join(years)} (найновіший оновлено {upd}); '
          f'засідання до {ddmm(last)}. Це проєкти: питання можуть зняти чи перенести, результат — в ухвалі чи рішенні.')
    org = PAL_PD.get((a.palata or '').lower())
    nm = num_match(a.nomer) if a.nomer else None
    rj = name_rx(a.suddia) if a.suddia else None
    sm = sud_match(a.sud) if a.sud else None
    rs = name_rx(a.skarzhnyk) if a.skarzhnyk else None
    rd = name_rx(a.dopovidach) if a.dopovidach else None
    rt = re.compile(a.tekst, re.I) if a.tekst else None
    today = dt.date.today().isoformat()
    out = []
    for x in R:
        if org and x['o'] != org or (a.vid or a.do) and not in_period(x['d'], a):
            continue
        t = x['t'].translate(APO)
        if nm and not any(nm(n) for n in NUM.findall(num_key(t))):
            continue
        j, rest = pd_parts(t)
        if rj and not rj.search(j or t) or sm and not sm(j or t) or rs and not rs.search(rest):
            continue
        if rd and not (rd.search(x['s'].translate(APO)) or rd.search(x['s2'].translate(APO))):
            continue
        if rt and not rt.search(t):
            continue
        out.append({'data': ddmm(x['d']), 'organ': x['o'], 'pd': x['pd'],
                    'pytannia': x['p'] + ('.' + x['pp'] if x['pp'] else ''),
                    'rozdil': x['h'][:120], 'tekst': x['t'], 'dopovidach': x['s'], 'spivdopovidach': x['s2'],
                    'stan': 'заплановано' if x['d'] > today else '', '_d': x['d']})
    out.sort(key=lambda r: (r['_d'], r['organ'], r['pd'], r['pytannia']))
    oc = collections.Counter(r['organ'] for r in out)
    print(f'# Питань: {len(out)}' + (' (' + ', '.join(f'{k} — {v}' for k, v in sorted(oc.items())) + ')' if oc else '') +
          (f'; майбутніх засідань: {sum(1 for r in out if r["stan"])}' if any(r['stan'] for r in out) else ''))
    if not a.dopovidach and out:
        sc = collections.Counter(r['dopovidach'] for r in out if r['dopovidach'])
        print('# Доповідачі: ' + '; '.join(f'{k} — {v}' for k, v in sc.most_common(8)))
    write(stdout_limit(out, a), ['data', 'organ', 'pd', 'pytannia', 'stan', 'rozdil', 'tekst', 'dopovidach',
                                 'spivdopovidach'], a)


# ---------- stiahnennia: притягнення, звільнення, відсторонення, втручання ----------

NABORY = {
    'prytiahnennia': ('Притягнення до дисциплінарної відповідальності', [
        ('data', 'Дата прийняття рішення'), ('nomer', 'Номер рішення'), ('vyd', 'Вид дисциплінарного стягнення'),
        ('prymitky', 'Примітки'), ('avtor', 'Автор звернення'), ('dopovidach', 'Доповідач')]),
    'zvilnennia': ('Звільнення за істотний дисциплінарний проступок', [
        ('data', 'Дата рішення ВРП'), ('nomer', 'Номер рішення ВРП'),
        ('palata', 'Дата прийняття рішення палатою'), ('palata_nomer', 'Номер рішення палати'),
        ('avtor', 'Автор звернення'), ('dopovidach', 'Доповідач')]),
    'vidstoronennia': ('Тимчасове відсторонення від здійснення правосуддя', [
        ('data', 'Дата прийняття рішення'), ('nomer', 'Номер рішення'), ('orhan', 'Орган'),
        ('pidstava', 'Підстава'), ('strok', 'Граничний строк'), ('avtor', 'Автор звернення'), ('dopovidach', 'Доповідач')]),
    'vtruchannia': ('Повідомлення судді про втручання в діяльність', [
        ('data', 'Дата надходження'), ('nomer', 'Справа № / документ'), ('rishennia', 'Результат перевірки'),
        ('reahuvannia', 'Реагування'), ('dopovidach', 'Доповідач'), ('prymitky', 'Примітки')]),
}


def pole(x, prefix):
    """Значення поля за початком назви (у назвах полів є «’» і довгі хвости: «Дата прийняття рішення палатою / …»)."""
    for k, v in x.items():
        if k.translate(APO).lower().startswith(prefix.translate(APO).lower()):
            return re.sub(r'\s*\n\s*', ' ', str(v or '')).strip()
    return ''


def cmd_stiahnennia(a):
    nab = [n.strip() for n in (a.nabir or ','.join(NABORY)).split(',') if n.strip()]
    bad = [n for n in nab if n not in NABORY]
    if bad:
        sys.exit(f'Невідомий набір: {", ".join(bad)}; є: {", ".join(NABORY)}')
    if not any([a.imia, a.sud, a.palata, a.vid, a.do]):
        sys.exit('Потрібен ПІБ судді або фільтр: --sud, --palata, --vid/--do.')
    rj = name_rx(a.imia) if a.imia else None
    sm = sud_match(a.sud) if a.sud else None
    pal = (a.palata or '').lower().replace('дп', '')
    allrows = []
    for k in nab:
        path, r = resource(k, 'JSON', a.onovyty)
        d = json.load(open(path, encoding='utf-8-sig'))
        title, fields = NABORY[k]
        days = [iso(pole(x, fields[0][1])) for x in d]
        days = [x for x in days if x]
        print(f'\n# {title}: data.gov.ua {PKG[k]}, ресурс оновлено {(r.get("last_modified") or "")[:10]}; '
              f'{len(d)} записів, {ddmm(min(days)) if days else "?"} – {ddmm(max(days)) if days else "?"}')
        rows = []
        for x in d:
            who = pole(x, 'Прізвище')
            if rj and not rj.search(who.translate(APO)) or sm and not sm(pole(x, 'Назва суду')):
                continue
            row = {'suddia': who, 'sud': pole(x, 'Назва суду')}
            for c, f in fields:
                row[c] = pole(x, f)
            row['_d'] = iso(row['data'])
            if pal and not re.search(rf'/{pal}дп/', (row.get('nomer', '') + ' ' + row.get('palata_nomer', '')).lower()):
                continue
            if (a.vid or a.do) and not in_period(row['_d'], a):
                continue
            row['nabir'] = k
            rows.append(row)
        rows.sort(key=lambda r: r['_d'])
        if k == 'prytiahnennia' and rows and not a.imia:
            vc = collections.Counter(r['vyd'] for r in rows)
            print('# Види стягнень: ' + '; '.join(f'{v_} — {n}' for v_, n in vc.most_common()))
        if k == 'prytiahnennia':
            print('# Прогалина джерела: 2022 р. записів немає, 2023 р. — 6; відсутність запису не доводить, що стягнень не було.')
        if k == 'vtruchannia' and rows:
            print('# Без результату перевірки: ' + str(sum(1 for r in rows if not r['rishennia'])))
        print(f'# Знайдено: {len(rows)}')
        if len({r['suddia'] for r in rows}) > 1 and a.imia:
            print('# Варіанти запису — перевірте тезок і суд: ' + '; '.join(
                f'{n} ({s})' for n, s in list(dict.fromkeys((r['suddia'], r['sud']) for r in rows))[:8]))
        if not a.out:
            write(stdout_limit(rows, a), ['suddia', 'sud'] + [c for c, _ in fields], a)
        allrows += rows
    if a.imia:
        nc = collections.Counter(r['nabir'] for r in allrows if r['nabir'] != 'vtruchannia')
        if nc:
            print('\n# ⚠ Щодо судді є записи в наборах ВРП: ' + ', '.join(
                f'{NABORY[k][0].lower()} — {nc[k]}' for k in nab if nc[k]) + '. Звірити ПІБ і суд (тезки).')
    if a.out:
        cols = ['nabir', 'suddia', 'sud'] + list(dict.fromkeys(c for k in nab for c, _ in NABORY[k][1]))
        write(allrows, cols, a)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    com = argparse.ArgumentParser(add_help=False)
    com.add_argument('--out')
    com.add_argument('--onovyty', action='store_true')
    sp.add_parser('stan', parents=[com])
    p = sp.add_parser('skarzhnyk', parents=[com]); p.add_argument('imia'); p.add_argument('--suddia'); p.add_argument('--teksty', action='store_true')
    p = sp.add_parser('suddia', parents=[com]); p.add_argument('imia'); p.add_argument('--sud'); p.add_argument('--teksty', action='store_true')
    p = sp.add_parser('sklad', parents=[com]); p.add_argument('--data', required=True); p.add_argument('--palata')
    p = sp.add_parser('zvirka', parents=[com]); p.add_argument('--reiestr'); p.add_argument('--xlsx', action='store_true')
    p = sp.add_parser('poshuk', parents=[com]); p.add_argument('vyraz'); p.add_argument('--organ'); p.add_argument('--vid'); p.add_argument('--do')
    p.add_argument('--context', type=int, default=300); p.add_argument('--max', type=int, default=3); p.add_argument('--limit', type=int, default=0)
    p = sp.add_parser('tekst', parents=[com]); p.add_argument('nomer'); p.add_argument('--data'); p.add_argument('--dir', default='vrp_teksty')
    p = sp.add_parser('odnoosibni', parents=[com]); p.add_argument('--khto'); p.add_argument('--rik'); p.add_argument('--nazva')
    per = argparse.ArgumentParser(add_help=False)
    per.add_argument('--vid', help='РРРР-ММ-ДД'); per.add_argument('--do', help='РРРР-ММ-ДД')
    per.add_argument('--limit', type=int, default=200, help='рядків у виводі на екран (0 — усі)')
    p = sp.add_parser('rozpodil', parents=[com, per], help='автоматизований розподіл матеріалів (83d567d1)')
    for o in ('--skarzhnyk', '--suddia', '--sud', '--uchasnyk', '--nomer', '--dopovidach', '--kategoriia', '--sut'):
        p.add_argument(o)
    p.add_argument('--typ', choices=['chlen', 'inspektor']); p.add_argument('--zvit', action='store_true')
    p.add_argument('--novishi', action='store_true', help='спершу найновіші надходження')
    p = sp.add_parser('poriadok', parents=[com, per], help='проєкти порядків денних (9234110d)')
    for o in ('--nomer', '--suddia', '--sud', '--skarzhnyk', '--dopovidach', '--palata', '--data', '--tekst'):
        p.add_argument(o)
    p = sp.add_parser('stiahnennia', parents=[com, per], help='стягнення, звільнення, відсторонення, втручання')
    p.add_argument('imia', nargs='?'); p.add_argument('--sud'); p.add_argument('--palata'); p.add_argument('--nabir')
    a = ap.parse_args()
    for k in ('vid', 'do', 'data'):
        v = getattr(a, k, None)
        if v:
            try:
                setattr(a, k, dt.date.fromisoformat(iso(v)).isoformat())
            except ValueError:
                sys.exit(f'--{k}: дата РРРР-ММ-ДД або ДД.ММ.РРРР, а не «{v}»')
    {'stan': cmd_stan, 'skarzhnyk': cmd_skarzhnyk, 'suddia': cmd_suddia, 'sklad': cmd_sklad, 'zvirka': cmd_zvirka,
     'poshuk': cmd_poshuk, 'tekst': cmd_tekst, 'odnoosibni': cmd_odnoosibni, 'rozpodil': cmd_rozpodil,
     'poriadok': cmd_poriadok, 'stiahnennia': cmd_stiahnennia}[a.cmd](a)


if __name__ == '__main__':
    main()
