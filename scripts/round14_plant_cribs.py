"""Round 14 (study 3): plant cribs under ONE shared key, with the false-positive rate measured FIRST on a known herbal.
Read first: Alex 2026-11-18-bax (Bax's 14-sign table does not read Nenufar f2v / Edera nigra f35v; his calibration on the
1485 Gart der Gesundheit shows a correct partial key reads new names with zero wrong letters). We do not redo that.
Our question: if each herbal page names its plant somewhere in its FIRST LINE, is there one consistent glyph->sound key under which
the published candidate IDs (all candidates, all medieval names) fit MORE pages than wrong-page candidates do?
Model (deliberately generous, so it measures how easily a key 'fits'):
 - a Voynich word = sequence of glyph units (EVA ch, sh, cth, ckh, cph, cfh, iin, in, ii count as one);
 - a key maps every unit to one consonant OR to 'silent' (vowel / mark), the same everywhere; injective on consonants;
 - a name matches a word if the word's key-skeleton STARTS WITH the name's consonant skeleton (endings can be inflected),
   skeleton length >= MINC consonants;
 - the key is searched (greedy packing, many random restarts) to maximize the number of pages with at least one match.
Controls on a KNOWN herbal (Macer Floridus, 77 chapters; the plant name really is in the opening lines):
 TRUE  = each chapter's candidate list holds its real name + decoys (same list size as the Voynich average);
 FALSE = the candidate lists are shuffled between chapters (no real name on the page) -> false-positive level.
The Macer text is enciphered with a FAKE key (letter -> opaque code) first, so the search sees only codes, like the Voynich.
Usage: python -I round14_plant_cribs.py <ZL> <corpora/raw> <plant_cribs.json> [min consonants, default 3]"""
import sys, re, json, random, itertools, collections, unicodedata, pathlib
sys.stdout.reconfigure(encoding='utf-8')
ZL, RAWD, CRIBS = sys.argv[1:4]; RAW = pathlib.Path(RAWD); HERE = pathlib.Path(__file__).parent
MINC = int(sys.argv[4]) if len(sys.argv) > 4 else 3
WINDOW = 8          # words of the first line(s) searched per page
RESTARTS = 60
LNS = 1500

def strip(s):
    s = unicodedata.normalize('NFD', s.lower()); return ''.join(c for c in s if unicodedata.category(c) != 'Mn')
def skeleton(name):
    """consonant skeleton of a plant name's first word, Latin-style endings removed; crude, same for every language."""
    w = re.sub(r'[^a-z]', '', strip(name.split()[0] if name.split() else ''))
    w = re.sub(r'(orum|arum|ium|ius|um|us|ae|a|is|es|e|i|o)$', '', w) if len(w) > 4 else w
    w = w.replace('sch', 's').replace('ph', 'f').replace('th', 't').replace('ch', 'k').replace('ck', 'k').replace('qu', 'k')
    w = w.translate(str.maketrans('cqxzjwy', 'kkkssiu'))
    sk = re.sub(r'[aeiouvh]', '', w)  # u/v one letter in medieval Latin -> treated as vowel; h silent
    sk = re.sub(r'(.)\1', r'\1', sk)  # double consonants written once
    return sk

UNITS = ['cth', 'ckh', 'cph', 'cfh', 'iin', 'ch', 'sh', 'in', 'ii']
def units(w):
    out, i = [], 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i): out.append(u); i += len(u); break
        else: out.append(w[i]); i += 1
    return out

def requirements(wunits, sk):
    """all ways a glyph-unit word can start with skeleton sk: list of frozensets of (unit, value)."""
    m, n = len(sk), len(wunits); out = []
    if m < MINC or n < m: return out
    for pos in itertools.combinations(range(min(n, m + 4)), m):  # at most 4 silent units before the last needed consonant
        req = {}; ok = True
        for k in range(pos[-1] + 1):
            u = wunits[k]; v = sk[pos.index(k)] if k in pos else '_'
            if req.get(u, v) != v: ok = False; break
            req[u] = v
        if ok:
            vals = [v for v in req.values() if v != '_']
            if len(vals) == len(set(vals)): out.append(frozenset(req.items()))
    return out

def greedy(pages, rng, seed_key=None):
    key = dict(seed_key or {}); inv = {v: u for u, v in key.items() if v != '_'}; hit = 0
    order = list(range(len(pages))); rng.shuffle(order)
    for p in order:
        cands = []
        for req in pages[p]:
            new = 0; ok = True
            for u, v in req:
                if u in key:
                    if key[u] != v: ok = False; break
                else:
                    if v != '_' and v in inv and inv[v] != u: ok = False; break
                    new += 1
            if ok: cands.append((new, rng.random(), req))
        if cands:
            _, _, req = min(cands)
            for u, v in req:
                key[u] = v
                if v != '_': inv[v] = u
            hit += 1
    return hit, key
def best_key(pages, rng):
    """greedy packing from random orders, then large-neighbourhood search: force a random requirement of an unmatched
    page, keep the compatible part of the key, re-pack; keep if not worse. Same effort for every condition."""
    best = (0, {})
    for _ in range(RESTARTS):
        h, k = greedy(pages, rng)
        if h > best[0]: best = (h, k)
    hit, key = best
    flat = [(p, r) for p, reqs in enumerate(pages) for r in reqs]
    for _ in range(LNS):
        if not flat: break
        p, r = rng.choice(flat); forced = dict(r); finv = {v: u for u, v in forced.items() if v != '_'}
        seed = {u: v for u, v in key.items() if (u not in forced) and not (v != '_' and v in finv)}
        seed.update(forced)
        h, k = greedy(pages, rng, seed)
        if h >= hit: hit, key = h, k
    return hit, key

def page_reqs(words, names):
    reqs = []
    sks = {skeleton(n) for n in names}; sks = {s for s in sks if len(s) >= MINC}
    for w in words[:WINDOW]:
        wu = units(w)
        for s in sorted(sks): reqs += requirements(wu, s)
    return reqs

# ---------- known herbal control: Macer Floridus
w = json.load(open(RAW / 'latin-herbals' / 'De_viribus_herbarum.json', encoding='utf-8'))['parse']['wikitext']
chap = re.split(r'==+\s*[IVXLC]+\.\s*([^=]+?)\.?\s*==+', w)
macer = []
for i in range(1, len(chap) - 1, 2):
    name = chap[i].strip(); body = re.sub(r'\{\{[^}]*\}\}|<[^>]+>', ' ', chap[i + 1])
    words = [x for x in re.findall(r'[a-z]+', strip(body))][:WINDOW]
    if words: macer.append((name, words))
rng0 = random.Random(1)
letters = 'abcdefghijklmnopqrstuvwxyz'
codes = [chr(0x4e00 + k) for k in range(26)]; rng0.shuffle(codes); FAKE = dict(zip(letters, codes))  # opaque one-char codes
def encipher(word): return ''.join(FAKE[c] for c in word)
def macer_pages(true_names, n_names, rng):
    all_names = [m[0] for m in macer]; pages = []
    for k, (name, words) in enumerate(macer):
        pool = [x for x in all_names if x != name]
        decoys = rng.sample(pool, n_names - (1 if true_names else 0))
        names = ([name] if true_names else []) + decoys
        pages.append(page_reqs([encipher(x) for x in words], names))
    return pages

# ---------- Voynich
cribs = json.load(open(CRIBS, encoding='utf-8'))
folio_cands = cribs['folios']; NAMES = cribs['names']
def names_for(species):
    d = NAMES.get(species, {}); out = [species]
    for lang in ('latin', 'italian', 'german', 'czech', 'hebrew', 'arabic', 'greek'):
        for x in d.get(lang, []) or []:
            if isinstance(x, dict): x = x.get('translit') or x.get('name') or ''
            if x and re.search(r'[A-Za-z]', x): out.append(x)
    return out
first_line = collections.defaultdict(list)
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)\.(\d+),.P\w*>\s*(.*)', line)
    if not m: continue
    t = re.sub(r'<[^>]*>', '', m.group(3)); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t).replace(',', '.')
    ws = [x for x in (re.sub(r'[^a-z]', '', y) for y in t.split('.')) if x]
    if len(first_line[m.group(1)]) < WINDOW: first_line[m.group(1)] += ws
fol = [f for f in folio_cands if f in first_line and folio_cands[f]]
cand_names = {f: sorted({n for c in folio_cands[f] for n in names_for(c['candidate'])}) for f in fol}
avg_names = round(sum(len(v) for v in cand_names.values()) / len(fol)) if fol else 12
print(f'Voynich folios with candidates and text: {len(fol)}; candidate names per folio: avg {avg_names}; MINC {MINC}; window {WINDOW} words')

res = {}
def run(label, pages, seed):
    rng = random.Random(seed); hit, key = best_key(pages, rng)
    res[label] = dict(pages=len(pages), matched=hit, share=round(hit / len(pages), 3)); print(f'  {label:58} {hit:3}/{len(pages)}  ({hit/len(pages):.0%})')
    return key
print('\nKNOWN HERBAL (Macer, enciphered with a fake key) - best single key:')
for t in range(3):
    run(f'Macer TRUE (real name + {avg_names-1} decoys) trial {t}', macer_pages(True, avg_names, random.Random(10 + t)), 100 + t)
    run(f'Macer FALSE (only wrong names, {avg_names}) trial {t}', macer_pages(False, avg_names, random.Random(20 + t)), 200 + t)
# reference: the REAL key (inverse of the fake cipher, letters -> the same consonant classes the skeleton uses)
CLS = {c: ('_' if c in 'aeiouvhjwy' else {'c': 'k', 'q': 'k', 'x': 'k', 'z': 's'}.get(c, c)) for c in letters}
TRUEKEY = {FAKE[c]: CLS[c] for c in letters}
def matched_under(key, pages): return sum(1 for reqs in pages if any(all(key.get(u) == v for u, v in r) for r in reqs))
for t in range(3):
    pg = macer_pages(True, avg_names, random.Random(10 + t)); pf = macer_pages(False, avg_names, random.Random(20 + t))
    a, b = matched_under(TRUEKEY, pg), matched_under(TRUEKEY, pf)
    res[f'Macer under the REAL key trial {t}'] = dict(true_lists=a, false_lists=b)
    print(f'  under the REAL key (not searched): TRUE lists {a}/77, FALSE lists {b}/77')
print('\nVOYNICH - best single key:')
vp = [page_reqs(first_line[f], cand_names[f]) for f in fol]
key = run('Voynich REAL candidates (all published IDs, all names)', vp, 300)
for t in range(5):
    rng = random.Random(40 + t); sh = fol[:]; rng.shuffle(sh)
    run(f'Voynich SHUFFLED candidates (wrong pages) trial {t}', [page_reqs(first_line[f], cand_names[g]) for f, g in zip(fol, sh)], 400 + t)
json.dump(dict(minc=MINC, window=WINDOW, restarts=RESTARTS, lns=LNS, avg_names=avg_names, results=res,
               voynich_best_key={k: v for k, v in (key or {}).items()}), open(HERE / 'round14.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
