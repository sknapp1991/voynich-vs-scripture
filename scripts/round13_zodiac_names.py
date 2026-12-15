"""Round 13 (study 2): do the ~300 zodiac labels have the SHAPE of a names list (saints' days, stars)?
Alex (2026-11-17-zodiac-paragraphs) showed labels are not copied at the start of the star-section paragraphs; not redone.
Here: compare shape measures of each NAMES list against ORDINARY TEXT in the same language, and ask whether the
zodiac labels differ from ordinary Voynich text in the same direction.
Names lists:
 - Latin saints, as written in medieval diocesan calendars (genitive: 'Georgii', 'Agnetis'): Grotefend, Zeitrechnung des
   deutschen Mittelalters (1891-98), calendars of Prague, Olomouc (Olmuetz), Passau; manuscripta-mediaevalia.de digitization.
 - Star names: Wikipedia 'List of Arabic star names' (Western Latinized form, Arabic transliteration, Arabic script w/o vowels).
Ordinary-text controls: Latin Vulgate, Arabic Quran (VA, marks stripped), Voynich paragraph text.
Every list: 200 random tokens, 300 resamples, mean. Usage: python -I round13_zodiac_names.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, json, math, random, collections, html, unicodedata, pathlib
sys.stdout.reconfigure(encoding='utf-8')
HERE = pathlib.Path(__file__).parent
ZL, TEXTS, RAWD = sys.argv[1:4]; RAW = pathlib.Path(RAWD)
r3 = open(HERE / 'round3.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD, 'x']; __file__ = str(HERE / 'round3.py')
exec(r3[:r3.index("C = {'VOYNICH'")])
sys.argv = ['x', ZL]
r10 = open(HERE / 'round10_zodiac.py', encoding='utf-8').read()
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(r10[:r10.index('def overlap')])
zodiac_labels = [w for v in pages.values() for w in v]
voy_text = voynich_words(ZL)

# --- saints (Latin genitive as in the calendars)
FEAST = set('''circumcisio vigilia translatio conversio purificatio annunciatio inventio nativitas commemoratio visitatio divisio
allatio recollectio kathedra cathedra decem milium militum septem fratrum epiphania domini dedicatio assumptio exaltatio
octava festum reliquiarum prima secunda marie mariae sancti sanctorum omnium animarum innocentum ossium transfiguratio
coronatio spineae corone conceptio presentatio oblatio crucis passio decollatio susceptio undecim milium virginum
ascensio pentecoste trinitatis corporis christi die fehlt comm regis regine pp ep cf ap ev abb vid soc pont prag'''.split())
saints = []
for f in ('grotefend_prag.htm', 'grotefend_olmuetz.htm', 'grotefend_passau.htm'):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', (RAW / 'zodiac' / f).read_text(encoding='utf-8')))
    for line in re.findall(r'\n\s*\d+\.\s+([^\n]+)', t):
        for w in re.findall(r'[A-Za-z]+', line):
            lw = w.lower()
            if w[0].isupper() and lw not in FEAST and len(lw) > 2 and not re.fullmatch(r'[ivxlc]+', lw): saints.append(lw)
# --- stars
wk = (RAW / 'zodiac' / 'arabic_star_names.wiki').read_text(encoding='utf-8')
rows = wk[wk.index('{|'):].split('\n|-')
west, translit, arab = [], [], []
for r in rows[1:]:
    m = re.search(r'^\s*\|\s*\[\[(?:[^|\]]*\|)?([^\]]+)\]\]', r)
    if m: west.append(m.group(1))
    m = re.search(r'\{\{Transliteration\|ar\|([^}]+)\}\}', r)
    if m: translit.append(m.group(1))
    m = re.search(r'\n\|\s*(?:rowspan="\d+"\s*\|\s*)?([؀-ۿ][؀-ۿ ,]*)', r)
    if m: arab.append(m.group(1).split(',')[0])
def first_word_norm(s):
    s = unicodedata.normalize('NFD', s); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    s = re.sub(r"[ʿʾ'’]", '', s)
    return re.sub(r'[^\w-]', '', s.split()[0]) if s.split() else ''
west = [first_word_norm(x) for x in west]; west = [x for x in west if x]
translit = [first_word_norm(x).replace('-', '') for x in translit]  # 'ad-dabaran' -> 'addabaran' (article kept, as written)
arab = [x for x in (first_word_norm(x) for x in arab) if x]

def measures(names):
    n = len(names); types = set(names)
    lens = [len(x) for x in names]; ml = sum(lens) / n; cv = (sum((l - ml) ** 2 for l in lens) / n) ** .5 / ml
    def conc(keys):  # share taken by the single most common key, and normalized entropy
        c = collections.Counter(keys); top = c.most_common(1)[0][1] / n
        H = -sum(v / n * math.log2(v / n) for v in c.values()); return top, H
    s1, _ = conc([x[0] for x in names]); s2, _ = conc([x[:2] for x in names])
    e1, _ = conc([x[-1] for x in names]); e2, _ = conc([x[-2:] for x in names])
    T = sorted(types)
    def near(a, b):
        if a == b or abs(len(a) - len(b)) > 1: return False
        if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
        s, l = sorted((a, b), key=len); return any(l[:i] + l[i + 1:] == s for i in range(len(l)))
    fam = sum(1 for a in T if any(near(a, b) for b in T)) / len(T)
    pre3 = collections.Counter(x[:3] for x in T); share_pre3 = sum(1 for x in T if pre3[x[:3]] > 1) / len(T)
    suf2 = collections.Counter(x[-2:] for x in T); share_suf2 = sum(1 for x in T if suf2[x[-2:]] > 1) / len(T)
    return dict(distinct=len(types) / n, len=ml, len_cv=cv, start1=s1, start2=s2, end1=e1, end2=e2,
                family=fam, shared_start3=share_pre3, shared_end2=share_suf2)
def boot(lst, k=200, reps=300, seed=13):
    rng = random.Random(seed); acc = collections.defaultdict(float)
    for _ in range(reps):
        for a, b in measures(rng.sample(lst, k) if len(lst) > k else rng.choices(lst, k=k)).items(): acc[a] += b / reps
    return dict(acc)
LISTS = {
 'VOYNICH zodiac labels': zodiac_labels,
 'VOYNICH paragraph words (control)': voy_text,
 'VOYNICH other labels (control)': other_labels,
 'Latin saints, calendars (genitive)': saints,
 'Latin Vulgate words (control)': va_words('bible', 'vulgate')[:30000],
 'Star names, Western Latinized': west,
 'Star names, Arabic translit.': translit,
 'Star names, Arabic script (no vowels)': arab,
 'Arabic Quran words (control)': va_words('quran', 'tanzil')[:30000],
}
print('list sizes:', {k: len(v) for k, v in LISTS.items()})
res = {k: boot(v) for k, v in LISTS.items()}
cols = ['distinct', 'len', 'len_cv', 'start1', 'start2', 'end1', 'end2', 'family', 'shared_start3', 'shared_end2']
print('\n' + 'list'.ljust(40) + ''.join(c[:9].rjust(10) for c in cols))
for k, r in res.items(): print(k.ljust(40) + ''.join(f'{r[c]:10.2f}' for c in cols))
print('\nNAME-LIST SHIFT = names minus ordinary text of the same script (what being a names list does):')
pairs = [('Voynich: zodiac labels - paragraph text', 'VOYNICH zodiac labels', 'VOYNICH paragraph words (control)'),
         ('Voynich: other labels - paragraph text', 'VOYNICH other labels (control)', 'VOYNICH paragraph words (control)'),
         ('Latin: saints - Vulgate', 'Latin saints, calendars (genitive)', 'Latin Vulgate words (control)'),
         ('Latin: star names - Vulgate', 'Star names, Western Latinized', 'Latin Vulgate words (control)'),
         ('Arabic: star names - Quran', 'Star names, Arabic script (no vowels)', 'Arabic Quran words (control)')]
shifts = {}
for nm, a, b in pairs:
    shifts[nm] = {c: res[a][c] - res[b][c] for c in cols}
    print(nm.ljust(40) + ''.join(f'{shifts[nm][c]:+10.2f}' for c in cols))
print('\nmost common starts/ends in zodiac labels:', collections.Counter(x[:2] for x in zodiac_labels).most_common(6),
      collections.Counter(x[-2:] for x in zodiac_labels).most_common(6))
print('saints sample:', saints[:15], '| stars:', west[:8], translit[:8], arab[:6])
json.dump(dict(sizes={k: len(v) for k, v in LISTS.items()}, results=res, shifts=shifts),
          open(HERE / 'round13.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# Follow-up: is the zodiac 'o-' start an article-like prefix (like Arabic al-)? Strip it and see if the rest is an ordinary word.
voc = collections.Counter(voy_text) - collections.Counter(zodiac_labels) - collections.Counter(other_labels); qv = collections.Counter(LISTS['Arabic Quran words (control)'])
zl = [x for x in set(zodiac_labels) if x.startswith('o') and len(x) > 3]
asis = sum(1 for x in zl if voc[x] > 0) / len(zl); stripped = sum(1 for x in zl if voc[x[1:]] > 0) / len(zl)
ctrl = [x for x in set(voy_text) if x.startswith('o') and len(x) > 3 and voc[x] >= 1]
rng = random.Random(5); ctrl = rng.sample(ctrl, min(len(ctrl), 400))
c_strip = sum(1 for x in ctrl if voc[x[1:]] > 0) / len(ctrl)
print(f"\nzodiac labels starting o- ({len(zl)} distinct): found in paragraph text as-is {asis:.0%}, with o- removed {stripped:.0%}"
      f" | ordinary o- words from the text, o- removed: {c_strip:.0%}")
ar = [x for x in set(arab) if x.startswith('ال') and len(x) > 3]
print(f"Arabic star names with al- ({len(ar)}): found in Quran as-is {sum(1 for x in ar if qv[x]>0)/len(ar):.0%}, al- removed {sum(1 for x in ar if qv[x[2:]]>0)/len(ar):.0%}")
