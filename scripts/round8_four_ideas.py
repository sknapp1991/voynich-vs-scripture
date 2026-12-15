"""Round 8 (12-14): four tests.
 1 Line-aware copying: does a word have an exact/one-letter twin in the line DIRECTLY ABOVE more than in a line 5-10 above?
 2 Line starts/ends: how different are first and last words of a line from middle words? (letter make-up + length)
 3 Labels vs paragraphs: what share of label words also appear in the running text?
 4 Page topic words: what share of repeated words are concentrated on one page (like a plant name on its own page)?
Real texts have no manuscript lines, so they are cut into lines/pages of the Voynich's average size (honest limit:
that tests language + topic, not a scribe's line habits). Usage: python -I round8_four_ideas.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, pathlib, random, collections, math, statistics
HERE = pathlib.Path(__file__).parent
r3 = open(HERE/'round3.py', encoding='utf-8').read()
ZL, TEXTS, RAWD = sys.argv[1:4]; sys.argv = ['x', ZL, TEXTS, RAWD, 'x']
exec(r3[:r3.index("C = {'VOYNICH'")])

def clean(t):
    t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t).replace(',', '.')
    return [w for w in (re.sub(r'[^a-z]', '', x) for x in t.split('.')) if w]
pages = collections.OrderedDict(); labels = []
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)\.(\d+),(.)(\w)[^>]*>\s*(.*)', line)
    if not m: continue
    pg, kind, ws = m.group(1), m.group(4), clean(m.group(5))
    if not ws: continue
    if kind == 'L': labels.append(ws); continue
    if kind == 'P': pages.setdefault(pg, []).append(ws)
vlines = [l for p in pages.values() for l in p]
LINE = round(statistics.mean(len(l) for l in vlines)); PAGE = round(statistics.median(sum(len(l) for l in p) for p in pages.values()))
print(f'Voynich paragraph lines: {len(vlines)}, avg {LINE} words/line; median {PAGE} words/page; {len(labels)} labels\n')

def near(a, b):
    if a == b: return True
    if abs(len(a)-len(b)) > 1: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    s, l = sorted((a, b), key=len); return any(l[:i]+l[i+1:] == s for i in range(len(l)))
def test1(lines):
    def rate(gap):
        hit = tot = 0
        for i in range(10, len(lines)):
            src = lines[i-gap] if gap else None
            for w in lines[i]:
                if len(w) < 3: continue
                tot += 1; hit += any(near(w, x) for x in src)
        return hit/tot
    above = rate(1); far = statistics.mean(rate(g) for g in (5, 7, 9))
    return round(100*above, 1), round(100*far, 1), round(above/far, 2)
def test2(lines):  # how much do line-first / line-last words differ from middle words? (letter distribution distance + length)
    first = collections.Counter(); last = collections.Counter(); mid = collections.Counter(); lf = []; ll = []; lm = []
    for l in lines:
        if len(l) < 3: continue
        first.update(l[0]); last.update(l[-1]); lf.append(len(l[0])); ll.append(len(l[-1]))
        for w in l[1:-1]: mid.update(w); lm.append(len(w))
    def tv(a, b):
        na, nb = sum(a.values()), sum(b.values()); return round(50*sum(abs(a[k]/na - b[k]/nb) for k in set(a)|set(b)), 1)
    return tv(first, mid), tv(last, mid), round(statistics.mean(lf)-statistics.mean(lm), 2), round(statistics.mean(ll)-statistics.mean(lm), 2)
def test4(pgs):  # share of repeated words (>=3 uses) that have >=60% of their uses on a single page
    where = collections.defaultdict(collections.Counter)
    for i, p in enumerate(pgs):
        for w in p: where[w][i] += 1
    rep = [c for c in where.values() if sum(c.values()) >= 3]
    return round(100*sum(1 for c in rep if max(c.values())/sum(c.values()) >= .6)/len(rep), 1)

def chunk(words, size): return [words[i:i+size] for i in range(0, len(words)-size+1, size)]
REAL = {'Hebrew (VA)': va_words('tanakh', 'mt'), 'Syriac': peshitta(), 'Talmud (VA)': va_words('talmud', 'talmud-he'),
        'Arabic Quran (VA)': va_words('quran', 'tanzil'), 'Latin Vulgate (VA)': va_words('bible', 'vulgate'),
        'Latin herbals': wikisource(['De_viribus_herbarum.json', 'Hortulus.json']), 'Czech 1613': vpl('ces1613'),
        'Middle English': vpl('engWycliffe'), 'English KJV (VA)': va_words('bible', 'kjv'), 'Greek NT (VA)': va_words('bible', 'tisch')}
vwords = [w for l in vlines for w in l]
print('TEST 1  twin in line above vs 5-9 lines above (% of words; ratio)')
print('  VOYNICH'.ljust(22), test1(vlines))
for k, w in REAL.items(): print(('  '+k).ljust(22), test1(chunk(w[:N], LINE)))
print('\nTEST 2  line-first / line-last words vs middle words: letter-mix difference % (first, last); extra length (first, last)')
print('  VOYNICH'.ljust(22), test2(vlines))
for k, w in REAL.items(): print(('  '+k).ljust(22), test2(chunk(w[:N], LINE)))
print('\nTEST 3  labels: share of label words that also appear in paragraph text')
ptypes = collections.Counter(vwords); lw = [w for l in labels for w in l]
print(f'  VOYNICH: {round(100*sum(1 for w in lw if w in ptypes)/len(lw),1)}% of label words ({len(lw)}); distinct label words found: {round(100*len({w for w in lw if w in ptypes})/len(set(lw)),1)}%')
mac = json.load(open(RAW/'latin-herbals'/'De_viribus_herbarum.json', encoding='utf-8'))['parse']['wikitext']
heads = [toks(h) for h in re.findall(r'==+\s*([^=]+?)\s*==+', mac)]; hw = [w for h in heads for w in h]
body = collections.Counter(wikisource(['De_viribus_herbarum.json']))
if hw: print(f'  Macer herbal headings (plant names): {round(100*sum(1 for w in hw if w in body)/len(hw),1)}% of heading words ({len(hw)}) appear in body text')
print('\nTEST 4  page topic words: % of repeated words concentrated (>=60%) on one page')
herbal_pages = [sum(p, []) for pg, p in pages.items()]
print('  VOYNICH (real pages)'.ljust(28), test4(herbal_pages))
for k, w in REAL.items(): print(('  '+k).ljust(28), test4(chunk(w[:N], PAGE)))
