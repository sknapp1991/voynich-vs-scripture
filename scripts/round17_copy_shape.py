"""Round 17 (plan item 8, Skylar's idea): is the herbal a copy/translation of a known herbal? The SHAPE should survive translation
even if the words don't: a plant with a long entry in the source should get a long entry in the copy.
Read first: Alex 2026-12-14-herbier-en-vers (no 18-line run matches Macer verse word counts; one 10-line coincidence f84v that fails
on repeated words) and 2026-12-14-manuscrits-apparentes (no match of page sequences to related herbals). Not redone.
Step 1 CONTROL: does a known translation keep entry lengths? Vulgate (Latin) vs KJV (English) chapter word counts, Spearman rank
correlation, vs shuffled pairing. Also Vulgate vs Czech 1613.
Step 2 VOYNICH: herbal pages whose published candidate plant (plant_cribs.json) is also a chapter of Macer Floridus (77 plants):
rank correlation of Voynich words-on-page vs Macer verses-in-chapter, vs shuffled pairing.
Caveat in advance: a Voynich herbal page has a fixed size (one plant per page), which squeezes lengths; the IDs are disputed.
Usage: python -I round17_copy_shape.py <ZL> <VA texts> <corpora/raw> <plant_cribs.json>"""
import sys, re, json, random, collections, statistics, pathlib
sys.stdout.reconfigure(encoding='utf-8')
HERE = pathlib.Path(__file__).parent
ZL, TEXTS, RAWD, CRIBS = sys.argv[1:5]; RAW = pathlib.Path(RAWD)
def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2
        i = j + 1
    return r
def spearman(a, b):
    ra, rb = ranks(a), ranks(b); ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** .5
    return num / den if den else 0
def perm_p(a, b, reps=5000, seed=17):
    r0 = spearman(a, b); rng = random.Random(seed); bb = b[:]; hits = 0
    for _ in range(reps):
        rng.shuffle(bb); hits += spearman(a, bb) >= r0
    return round(r0, 3), round((hits + 1) / (reps + 1), 4)

# --- Step 1: translation control (chapter lengths)
def chapter_lengths_va(work, ver):
    d = pathlib.Path(TEXTS) / work / ver; out = {}
    for f in sorted(d.rglob('*.json')):
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        n = sum(len(re.findall(r'\w+', v.get('t', ''))) for v in j.get('verses', []))
        if n: out[str(f.relative_to(d))] = n
    return out
lat = chapter_lengths_va('bible', 'vulgate'); eng = chapter_lengths_va('bible', 'kjv')
common = sorted(set(lat) & set(eng))
print(f'CONTROL translation Vulgate vs KJV, {len(common)} chapters: Spearman, permutation p =', perm_p([lat[k] for k in common], [eng[k] for k in common], 1000))
# a harder control: only the first 60 chapters (like a small herbal)
c60 = common[:60]; print('  first 60 chapters only:', perm_p([lat[k] for k in c60], [eng[k] for k in c60]))
c25 = common[:25]; print('  first 25 chapters only:', perm_p([lat[k] for k in c25], [eng[k] for k in c25]))

# --- Step 2: Voynich herbal pages vs Macer chapters
w = json.load(open(RAW / 'latin-herbals' / 'De_viribus_herbarum.json', encoding='utf-8'))['parse']['wikitext']
chap = re.split(r'==+\s*[IVXLC]+\.\s*([^=]+?)\.?\s*==+', w)
macer = {}
for i in range(1, len(chap) - 1, 2):
    name = chap[i].strip().lower().split()[0]
    verses = [l for l in re.sub(r'\{\{[^}]*\}\}|<[^>]+>', '', chap[i + 1]).split('\n') if re.search(r'[a-z]', l)]
    macer[name] = len(verses)
SYN = {'artemisia': ['artemisia', 'mugwort'], 'abrotanum': ['abrotanum', 'artemisia abrotanum'], 'absinthium': ['absinthium', 'artemisia absinthium'],
       'althaea': ['althaea', 'althea', 'altea', 'malvaviscus'], 'violae': ['viola'], 'aristolochia': ['aristolochia', 'aristologia'],
       'enula': ['inula', 'enula'], 'ysopum': ['hyssopus', 'ysopus', 'isopo'], 'feniculum': ['foeniculum', 'feniculum'],
       'jusquiamus': ['hyoscyamus', 'jusquiamus'], 'chelidonia': ['chelidonium', 'chelidonia'], 'elleborus': ['helleborus', 'elleborus'],
       'paeonia': ['paeonia', 'peonia'], 'nasturtium': ['nasturtium', 'lepidium'], 'satureia': ['satureja', 'satureia'], 'cepa': ['allium cepa', 'cepa'],
       'porrum': ['allium porrum', 'porrum'], 'caulis': ['brassica', 'caulis'], 'pulegium': ['mentha pulegium', 'pulegium'],
       'serpillum': ['thymus serpyllum', 'serpillum'], 'centaurea': ['centaurea', 'centaurium'], 'nepeta': ['nepeta'], 'acidula': ['rumex acetosa', 'acidula']}
cribs = json.load(open(CRIBS, encoding='utf-8'))
def cand_terms(sp):
    d = cribs['names'].get(sp, {}); t = [sp.lower()] + [x.lower() for x in d.get('latin', []) if isinstance(x, str)]
    return t
pagelen = collections.Counter()
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)\.(\d+),.P\w*>\s*(.*)', line)
    if m:
        t = re.sub(r'<[^>]*>|\{[^}]*\}', '', m.group(3)); pagelen[m.group(1)] += len([x for x in re.split(r'[.,]', t) if re.search(r'[a-z]', x)])
pairs = []
for f, cands in cribs['folios'].items():
    if not pagelen.get(f): continue
    hit = set()
    for c in cands:
        terms = cand_terms(c['candidate'])
        for mname, n in macer.items():
            keys = SYN.get(mname, [mname])
            if any(t.split()[0] == k.split()[0] and (len(k.split()) == 1 or t.startswith(k)) for t in terms for k in keys): hit.add(mname)
    if len(hit) == 1: pairs.append((f, hit.pop()))
print(f'\nVOYNICH herbal pages whose candidate plant (exactly one Macer chapter) is in Macer: {len(pairs)}')
for f, m in pairs: print(f'  {f:7} words {pagelen[f]:4}  <-> Macer {m:14} verses {macer[m]}')
if len(pairs) >= 6:
    print('Spearman (page words vs Macer verses), permutation p =', perm_p([pagelen[f] for f, _ in pairs], [macer[m] for _, m in pairs]))
print('\nshape only (no pairing): Voynich herbal words/page median', statistics.median([pagelen[f] for f in cribs['folios'] if pagelen.get(f)]),
      '| Macer verses/chapter median', statistics.median(macer.values()), '| ratio max/median Voynich',
      round(max(pagelen[f] for f in cribs['folios'] if pagelen.get(f)) / statistics.median([pagelen[f] for f in cribs['folios'] if pagelen.get(f)]), 1),
      'Macer', round(max(macer.values()) / statistics.median(macer.values()), 1))
