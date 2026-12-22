"""Безпечне розпакування архівів ZIP і 7z для скриптів sdi-tools.

Автор: В'ячеслав Плескач. Версія 1.1 (20.12.2026; незалежний аудит ЄДРСР, № 29): тека розпакування має бути порожньою
(чи новою), за помилки вміст, записаний цим викликом, прибирається; однакові імена членів — відмова (раніше — тихий
перезапис); ZIP — обсяг кожного члена й коефіцієнт стиснення рахуються під час запису (хибний заголовок не допоможе);
7z — py7zr лише розпаковує в пам'ять частинами, а шлях запису, ліміт обсягу й вільне місце перевіряє цей модуль під час
запису (WriterFactory), тож безпечність не залежить лише від номера версії py7zr і від заголовка архіву; посилання,
junction і спецфайли відкидаються до розпакування. Версія 1.0 (06.12.2026; зовнішній аудит, № 22).

Що перевіряється до запису на диск:
- шлях кожного члена архіву: заборонено абсолютні шляхи, букви дисків, «..», символічні посилання;
- кількість файлів і загальний обсяг після розпакування (ліміти задає скрипт, що викликає);
- коефіцієнт стиснення члена (захист від zip-бомб) і вільне місце на диску;
- для ZIP обсяг рахується ще й під час запису, тож хибний заголовок не допоможе обійти ліміт.
Для 7z потрібен py7zr не старіший за 1.1.4 (виправлення шляхів і symlink-ланцюжків).

Використання:
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # під python3 -I тека скрипта не в sys.path
    from bezpechne_rozpakuvannia import rozpakuvaty, PomylkaArkhivu
    rozpakuvaty(шлях, тека, maks_obsiah=20 * 2**30, maks_failiv=500_000)
Помилка — виняток PomylkaArkhivu з поясненням українською; з 1.1 записане цим викликом прибирається (тека лишається
порожньою), а непорожня тека не приймається — для кожного архіву окрема нова тека (tempfile.mkdtemp).
"""
import os
import re
import shutil
import stat
import zipfile

VERSIIA = '1.1'

GiB = 2 ** 30
MiB = 2 ** 20


class PomylkaArkhivu(Exception):
    pass


def _bezpechnyi_shliakh(imia, teka):
    """Повертає повний шлях члена всередині теки або піднімає PomylkaArkhivu."""
    n = imia.replace('\\', '/')
    if not n or n.startswith('/') or re.match(r'^[A-Za-z]:', n) or '\x00' in n:
        raise PomylkaArkhivu(f'Недопустимий шлях в архіві: {imia!r}')
    chastyny = [c for c in n.split('/') if c not in ('', '.')]
    if any(c == '..' for c in chastyny):
        raise PomylkaArkhivu(f'Шлях в архіві виходить за межі теки: {imia!r}')
    koren = os.path.realpath(teka)
    p = os.path.realpath(os.path.join(koren, *chastyny)) if chastyny else koren
    if p != koren and not p.startswith(koren + os.sep):
        raise PomylkaArkhivu(f'Шлях в архіві виходить за межі теки: {imia!r}')
    return p


def _misce(teka, potribno):
    os.makedirs(teka, exist_ok=True)
    vilno = shutil.disk_usage(teka).free
    if potribno > vilno - GiB:
        raise PomylkaArkhivu(f'Замало місця на диску: архів після розпакування займе {potribno / GiB:.1f} ГБ, '
                             f'вільно {vilno / GiB:.1f} ГБ (потрібен запас 1 ГБ)')


def _porozhnia_teka(teka):
    """1.1: розпаковувати лише в нову чи порожню теку — інакше члени архіву змішуються з чужими файлами, а прибирання
    після помилки зачепило б їх."""
    if os.path.lexists(teka) and (not os.path.isdir(teka) or os.path.islink(teka)):
        raise PomylkaArkhivu(f'Тека розпакування — не тека або посилання: {teka}')
    if os.path.isdir(teka) and os.listdir(teka):
        raise PomylkaArkhivu(f'Тека розпакування не порожня: {teka} — для кожного архіву потрібна окрема нова тека')
    os.makedirs(teka, exist_ok=True)


def _prybraty(teka):
    """Прибирає вміст теки (вона була порожньою до виклику)."""
    for n in os.listdir(teka):
        p = os.path.join(teka, n)
        if os.path.isdir(p) and not os.path.islink(p):
            shutil.rmtree(p, ignore_errors=True)
        else:
            try:
                os.remove(p)
            except OSError:
                pass


def _dubli(imena):
    bachyly, dubli = set(), []
    for n in imena:
        k = '/'.join(c for c in n.replace('\\', '/').split('/') if c not in ('', '.')).casefold()
        if k in bachyly:
            dubli.append(n)
        bachyly.add(k)
    if dubli:
        raise PomylkaArkhivu(f'Однакові імена членів в архіві (перезапис): {dubli[0]!r}' + (f' і ще {len(dubli) - 1}' if len(dubli) > 1 else ''))


def perevirka_zip(z, maks_obsiah, maks_failiv, maks_koef):
    chleny = [i for i in z.infolist() if not i.is_dir()]
    if len(chleny) > maks_failiv:
        raise PomylkaArkhivu(f'В архіві {len(chleny)} файлів — більше за ліміт {maks_failiv}')
    vsogo = 0
    for i in chleny:
        if stat.S_ISLNK(i.external_attr >> 16):
            raise PomylkaArkhivu(f'Символічне посилання в архіві: {i.filename!r}')
        if i.file_size > MiB and i.compress_size and i.file_size / i.compress_size > maks_koef:
            raise PomylkaArkhivu(f'Підозрілий коефіцієнт стиснення ({i.file_size // max(i.compress_size, 1)}:1) '
                                 f'у {i.filename!r} — можлива zip-бомба')
        vsogo += i.file_size
    _dubli([i.filename for i in chleny])
    if vsogo > maks_obsiah:
        raise PomylkaArkhivu(f'Обсяг архіву після розпакування {vsogo / GiB:.1f} ГБ — більше за ліміт {maks_obsiah / GiB:.1f} ГБ')
    return chleny, vsogo


def rozpakuvaty_zip(shliakh, teka, maks_obsiah=20 * GiB, maks_failiv=500_000, maks_koef=200, imia=None):
    """Розпаковує ZIP у нову чи порожню теку. imia(info) -> відносний шлях (напр., для перекодування імен); None — як в
    архіві. 1.1: обсяг члена і коефіцієнт стиснення перевіряються й під час запису; за помилки записане прибирається."""
    _porozhnia_teka(teka)
    try:
        with zipfile.ZipFile(shliakh) as z:
            chleny, vsogo = perevirka_zip(z, maks_obsiah, maks_failiv, maks_koef)
            _misce(teka, vsogo)
            shliakhy = [_bezpechnyi_shliakh(imia(i) if imia else i.filename, teka) for i in chleny]
            _dubli(os.path.relpath(p, teka) for p in shliakhy)
            zapysano = 0
            for i, p in zip(chleny, shliakhy):
                os.makedirs(os.path.dirname(p), exist_ok=True)
                chlen = 0
                with z.open(i) as src, open(p, 'xb') as dst:
                    while True:
                        b = src.read(MiB)
                        if not b:
                            break
                        zapysano += len(b); chlen += len(b)
                        if zapysano > maks_obsiah:
                            raise PomylkaArkhivu(f'Під час розпакування перевищено ліміт {maks_obsiah / GiB:.1f} ГБ')
                        if chlen > i.file_size:
                            raise PomylkaArkhivu(f'Член {i.filename!r} більший, ніж зазначено в заголовку архіву — архів пошкоджено чи підмінено')
                        if chlen > MiB and chlen / max(i.compress_size, 1) > maks_koef:
                            raise PomylkaArkhivu(f'Підозрілий коефіцієнт стиснення під час запису {i.filename!r} — можлива zip-бомба')
                        dst.write(b)
    except BaseException:
        _prybraty(teka)
        raise
    return len(chleny), zapysano


def py7zr_bezpechnyi():
    try:
        import py7zr
    except ImportError:
        raise PomylkaArkhivu('Немає пакета «py7zr». Встановіть залежності окремою командою: bash get.sh '
                             '(або python3 -m pip install -q --break-system-packages "py7zr>=1.1.4")')
    v = tuple(int(x) for x in re.findall(r'\d+', py7zr.__version__)[:3])
    if v < (1, 1, 4):   # CVE-2026-23879 (виправлено в 1.1.3) і неповне виправлення symlink-ланцюжків (1.1.4)
        raise PomylkaArkhivu(f'py7zr {py7zr.__version__} має відомі вразливості розпакування; '
                             'потрібна версія 1.1.4 або новіша: bash get.sh')
    return py7zr


class _Zapys7z:
    """Писач одного члена 7z (py7zr.io.Py7zIO): шлях — з _bezpechnyi_shliakh, обсяг — під час запису."""

    def __init__(self, sp, p):
        self.sp, self.p = sp, p
        os.makedirs(os.path.dirname(p), exist_ok=True)
        self.f = open(p, 'xb')
        self.n = 0

    def write(self, b):
        self.n += len(b); self.sp.zapysano += len(b)
        if self.sp.zapysano > self.sp.maks_obsiah:
            raise PomylkaArkhivu(f'Під час розпакування перевищено ліміт {self.sp.maks_obsiah / GiB:.1f} ГБ '
                                 '(заголовок архіву занизив обсяг)')
        if self.sp.zapysano - self.sp.perevireno_misce > 256 * MiB:
            self.sp.perevireno_misce = self.sp.zapysano
            if shutil.disk_usage(self.sp.teka).free < GiB:
                raise PomylkaArkhivu('Під час розпакування вільного місця на диску лишилося менше 1 ГБ — зупинено')
        return self.f.write(b)

    def read(self, size=None):
        return b''

    def seek(self, offset, whence=0):
        return self.f.tell()

    def flush(self):
        self.f.flush()

    def size(self):
        return self.n

    def close(self):
        if not self.f.closed:
            self.f.close()


def rozpakuvaty_7z(shliakh, teka, maks_obsiah=20 * GiB, maks_failiv=500_000, maks_koef=200):
    """Розпаковує 7z у нову чи порожню теку. 1.1 (аудит № 29): py7zr не пише на диск сам — члени надходять через
    WriterFactory, а шлях (_bezpechnyi_shliakh), ліміт обсягу й вільне місце перевіряються тут під час запису;
    посилання, junction, спецфайли й однакові імена відкидаються до розпакування; за помилки записане прибирається."""
    py7zr = py7zr_bezpechnyi()
    from py7zr.io import WriterFactory
    _porozhnia_teka(teka)
    try:
        with py7zr.SevenZipFile(shliakh) as z:
            usi = z.list()
            chleny = [f for f in usi if not f.is_directory]
            if len(chleny) > maks_failiv:
                raise PomylkaArkhivu(f'В архіві {len(chleny)} файлів — більше за ліміт {maks_failiv}')
            vsogo = 0
            for f in usi:
                if f.is_symlink or getattr(f, 'is_junction', False) or getattr(f, 'is_socket', False):
                    raise PomylkaArkhivu(f'Символічне посилання чи спецфайл в архіві: {f.filename!r}')
                _bezpechnyi_shliakh(f.filename, teka)
            for f in chleny:
                vsogo += f.uncompressed or 0
            _dubli(f.filename for f in chleny)
            if vsogo > maks_obsiah:
                raise PomylkaArkhivu(f'Обсяг архіву після розпакування {vsogo / GiB:.1f} ГБ — більше за ліміт {maks_obsiah / GiB:.1f} ГБ')
            stysnuto = os.path.getsize(shliakh)
            if vsogo > MiB and vsogo / max(stysnuto, 1) > maks_koef:
                raise PomylkaArkhivu(f'Підозрілий коефіцієнт стиснення архіву ({vsogo // max(stysnuto, 1)}:1) — можлива бомба')
            _misce(teka, vsogo)
            sp = type('Stan', (), {})()
            sp.teka, sp.maks_obsiah, sp.zapysano, sp.perevireno_misce = teka, maks_obsiah, 0, 0
            stvoreno = {}

            class Fabryka(WriterFactory):
                def create(self, filename):
                    p = _bezpechnyi_shliakh(str(filename), teka)
                    if p in stvoreno:
                        raise PomylkaArkhivu(f'Повторний запис члена {filename!r}')
                    stvoreno[p] = _Zapys7z(sp, p)
                    return stvoreno[p]

            try:
                z.extractall(factory=Fabryka())
            finally:
                for w in stvoreno.values():
                    w.close()
        for f in usi:   # каталоги й порожні файли py7zr через фабрику не передає
            p = _bezpechnyi_shliakh(f.filename, teka)
            if f.is_directory:
                os.makedirs(p, exist_ok=True)
            elif p not in stvoreno:
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, 'xb').close()
        fakt = sum(os.path.getsize(os.path.join(d, n)) for d, _, ff in os.walk(teka) for n in ff)
        if fakt > maks_obsiah:
            raise PomylkaArkhivu(f'Після розпакування обсяг {fakt / GiB:.1f} ГБ — більше за ліміт {maks_obsiah / GiB:.1f} ГБ')
    except BaseException as e:
        _prybraty(teka)
        if isinstance(e, PomylkaArkhivu) or not isinstance(e, Exception):
            raise
        raise PomylkaArkhivu(f'Архів 7z не розпаковано: {type(e).__name__}: {e}') from e
    return len(chleny), fakt


def rozpakuvaty(shliakh, teka, **limity):
    """ZIP або 7z — за сигнатурою файла."""
    with open(shliakh, 'rb') as f:
        sig = f.read(6)
    if sig.startswith(b'7z\xbc\xaf'):
        return rozpakuvaty_7z(shliakh, teka, **limity)
    if sig.startswith(b'PK'):
        return rozpakuvaty_zip(shliakh, teka, **limity)
    raise PomylkaArkhivu(f'Невідомий формат архіву: {os.path.basename(shliakh)}')
