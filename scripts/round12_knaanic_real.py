"""Round 12 (study 1): REAL Knaanic (Judeo-Czech, 13th c.) spelling rules, learned from attested glosses, then round 11 redone.
Sources: Ulicna 2015 PhD thesis (Charles Univ., open access, glosses re-read from the manuscripts of Arugat ha-bosem
c.1234, Mahzor of Nuremberg, Or Zarua c.1246); Pronk 2018 'Czech and Sorbian in the 11th-13th c. Judeo-Slavic glosses'
(spelling section). Hebrew shown WITHOUT vowel points (points appear only on some glosses).
Steps: (1) align each Czech word to its Hebrew spelling and count what each Czech sound becomes;
(2) check the learned rules reproduce the attested spellings (vs round 11's guessed rules);
(3) spell 15,000 words of Czech (Kralice 1613, diacritics KEPT) with the learned rules and score distance to the Voynich.
Usage: python -I round12_knaanic_real.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, json, random, collections, unicodedata, zipfile, pathlib
sys.stdout.reconfigure(encoding='utf-8')
HERE = pathlib.Path(__file__).parent
ZL, TEXTS, RAWD = sys.argv[1:4]

# (Czech form as attested, Hebrew consonantal spelling, work). Curated by hand from knaanic_words.json + Pronk 2018.
AB, MN, OZ, PR = 'Arugat ha-bosem', 'Mahzor Nuremberg', 'Or Zarua', 'Pronk 2018 (OZ/AB)'
PAIRS = [('ano','אנו',AB),('daleko','דלוקו',AB),('dalek','דלוק',AB),('chvoštišče','חבושתישצי',AB),('loket','לוקיט',AB),
 ('lokte','לוקטי',AB),('lopata','לופטא',AB),('lopatka','לופיטקא',AB),('mast','מסט',AB),('oružie','אורוזי',AB),
 ('osvietitisa','אוסביטיטיסא',AB),('ot','אוט',AB),('po','פו',AB),('povědán','פובידן',AB),('povědáno','פובידנו',AB),
 ('prut','פרוט',AB),('rataj','רטיי',AB),('sa','סא',AB),('suk','סוק',AB),('to','טו',AB),('vidla','וידלא',AB),
 ('vidle','וידלי',AB),('zasa','זסא',AB),('okol','אוקול',MN),('pochodňa','פוחודנא',MN),('znak','זנק',MN),
 ('bamvelna','במוילנא',OZ),('bělmo','בילמו',OZ),('belcha','בילחא',OZ),('bilchy','בילחי',OZ),('črěp','צריף',OZ),
 ('ež','איש',OZ),('gnój','גנוי',OZ),('jelito','ייליטו',OZ),('konopie','קונופי',OZ),('kláda','כלדא',OZ),
 ('kopyto','קופיטו',OZ),('kraboška','קרבושקא',OZ),('květný','קויטני',OZ),('led','ליד',OZ),('ladviena','לדויינא',OZ),
 ('makovica','מקוביצה',OZ),('metla','מיטלא',OZ),('motovúz','מוטובוז',OZ),('motyka','מוטיקא',OZ),('myška','מישקא',OZ),
 ('ožeg','אושג',OZ),('pata','פטא',OZ),('pazucha','פזוחא',OZ),('pilt','פילט',OZ),('pometlo','פומיטלו',OZ),
 ('syrovádka','סרובדקא',OZ),('škrovada','אשקרובדא',OZ),('štět','שטיט',OZ),('věnec','ויניץ',OZ),('veš','ויש',OZ),
 ('zákova','זקובא',OZ),('zápona','זפונא',OZ),('putěc','פוטיץ',PR)]
FIN = str.maketrans('ךםןףץ', 'כמנפצ')
VOW = {'a':'a','á':'a','e':'e','é':'e','ě':'e','i':'i','í':'i','y':'i','ý':'i','o':'o','ó':'o','u':'u','ú':'u','ů':'u'}
CONS = {'ď':'d','ť':'t','ň':'n','ř':'r'}
def units(w):
    w = w.lower(); out = []; i = 0
    while i < len(w):
        if w[i:i+2] == 'ch': out.append('ch'); i += 2; continue
        c = w[i]; out.append(VOW.get(c) or CONS.get(c) or c); i += 1
    return out
OK = {'b':'ב','v':'בו','c':'צ','č':'צ','š':'ש','s':'סש','z':'ז','ž':'זש','ch':'חכ','h':'הג','g':'ג','k':'קכ','t':'טת',
      'd':'ד','p':'פ','f':'פ','l':'ל','m':'מ','n':'נ','r':'ר','j':'י'}
VL = 'אויהע'
def align(cz, he):
    u, h = units(cz), list(he.translate(FIN)); n, m = len(u), len(h)
    INF = 9e9; D = [[INF]*(m+1) for _ in range(n+1)]; B = [[None]*(m+1) for _ in range(n+1)]; D[0][0] = 0
    for i in range(n+1):
        for j in range(m+1):
            d = D[i][j]
            if d == INF: continue
            if i < n and j < m:  # unit -> letter
                isv = u[i] in 'aeiou'
                c = 0 if ((isv and h[j] in VL) or (not isv and h[j] in OK.get(u[i], ''))) else 3
                if d + c < D[i+1][j+1]: D[i+1][j+1] = d + c; B[i+1][j+1] = ('m', i, j)
            if i < n:  # unit not written
                c = 1 if u[i] in 'aeiou' else 3
                if d + c < D[i+1][j]: D[i+1][j] = d + c; B[i+1][j] = ('del', i, j)
            if j < m:  # extra letter (prosthetic aleph at start; doubled vav)
                c = 0.5 if (h[j] == 'א' and i == 0) else (1.5 if h[j] == 'ו' else 3)
                if d + c < D[i][j+1]: D[i][j+1] = d + c; B[i][j+1] = ('ins', i, j)
    path, i, j = [], n, m
    while (i, j) != (0, 0):
        op, pi, pj = B[i][j]; path.append((op, u[pi] if op != 'ins' else None, h[pj] if op != 'del' else None, pi, n)); i, j = (pi, pj) if op == 'm' else ((pi, j) if op == 'del' else (i, pj))
    return path[::-1], D[n][m]
def pos(i, n): return 'initial' if i == 0 else ('final' if i == n-1 else 'medial')

tally = collections.defaultdict(collections.Counter); prosthetic = collections.Counter(); bad = 0
for cz, he, _ in PAIRS:
    path, cost = align(cz, he)
    if cost >= 6: bad += 1; print('  poor alignment:', cz, he, cost)
    first = units(cz)[0]
    prosthetic['vowel-initial' if first in 'aeiou' else 'consonant-initial', path[0][0] == 'ins' and path[0][2] == 'א'] += 1
    for op, un, hl, i, n in path:
        if op == 'ins': continue
        key = (un, pos(i, n)) if un in 'aeiou' else (un, '')
        tally[key][hl or '-'] += 1
print(f'{len(PAIRS)} attested pairs (3 works, one pair via Pronk 2018).  Alignment failures: {bad}')
print('\nLEARNED RULES (count of how each Czech sound is written; - = not written)')
for k in sorted(tally, key=lambda k: (k[0] not in 'aeiou', k)):
    print(f'  {k[0]:>3} {k[1]:8} ', dict(tally[k].most_common()))
print('  extra aleph at word start:', dict(prosthetic))

# deterministic learned speller (most common choice per sound/position) + prosthetic aleph before initial vowel
def best(k): return tally[k].most_common(1)[0][0] if k in tally else None
def speller(w, rnd=None):
    u = units(w); n = len(u); out = []
    for i, x in enumerate(u):
        if x in 'aeiou':
            k = (x, pos(i, n)); c = tally.get(k)
            if not c: k = (x, 'medial'); c = tally.get(k)
            ch = (rnd.choices(list(c), weights=list(c.values()))[0] if rnd else best(k)) if c else '-'
            if i == 0: out.append('א')
            if ch != '-' and not (i == 0 and ch == 'א'): out.append(ch)
        else:
            c = tally.get((x, ''))
            ch = (rnd.choices(list(c), weights=list(c.values()))[0] if (rnd and c) else (best((x, '')) if c else None))
            if ch is None: ch = OK.get(x, x)[0] if x in OK else x
            if ch != '-': out.append(ch)
    return ''.join(out) or w
def guessed_round11(w):  # round 11's rules, in Hebrew letters, for a fair comparison
    out = []
    for i, x in enumerate(units(w)):
        if x in 'aeiou':
            if i == 0: out.append('א')
            elif x in 'ou': out.append('ו')
            elif x == 'i': out.append('י')
        else: out.append(OK.get(x, x)[0] if x in OK else x)
    return ''.join(out)
# leave-one-out check: learn from the other pairs, spell the held-out word
def loo(fn_name):
    hit = 0; near = 0
    global tally
    full = tally
    for k, (cz, he, _) in enumerate(PAIRS):
        t2 = collections.defaultdict(collections.Counter)
        for j, (c2, h2, _) in enumerate(PAIRS):
            if j == k: continue
            for op, un, hl, i, n in align(c2, h2)[0]:
                if op == 'ins': continue
                t2[(un, pos(i, n)) if un in 'aeiou' else (un, '')][hl or '-'] += 1
        tally = t2
        guess = speller(cz) if fn_name == 'learned' else guessed_round11(cz)
        target = he.translate(FIN)
        hit += guess == target
        near += sum(a != b for a, b in zip(guess, target)) + abs(len(guess) - len(target)) <= 1
    tally = full
    return hit, near
for nm in ('learned', 'round11'):
    h, nr = loo(nm)
    print(f'\nReproduce attested spelling (leave-one-out), {nm} rules: exact {h}/{len(PAIRS)}, within one letter {nr}/{len(PAIRS)}')

# (3) simulate on Czech 1613 with diacritics kept, score vs Voynich using round 5 machinery
src = open(HERE / 'round5_controls.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD]; __file__ = str(HERE / 'round5_controls.py')
exec(src[:src.index("print('VOYNICH target")])
z = zipfile.ZipFile(pathlib.Path(RAWD) / 'ces1613_vpl.zip'); t = z.read('ces1613_vpl.txt').decode('utf-8', 'replace')
t = re.sub(r'^\S+ \d+:\d+\s*', '', t, flags=re.M)
czw = [w for w in re.findall(r'\w+', unicodedata.normalize('NFC', t.lower())) if not w.isdigit()]
# Kralice 1613 as transcribed here uses modern letters; Old Czech differences (e.g. ou/au) are not modelled.
rng = random.Random(12)
print('\nVOYNICH target:', {k: vo[k] for k in KEYS})
rows = {}
for vn, fn in (('as written (diacritics stripped)', lambda w: novowel(w) if False else unicodedata.normalize('NFD', w).encode('ascii', 'ignore').decode() or w),
               ('plain vowel-less (round 5 A)', lambda w: novowel(unicodedata.normalize('NFD', w).encode('ascii', 'ignore').decode() or w)),
               ('round 11 guessed Knaanic', guessed_round11),
               ('REAL Knaanic, most-common rule', speller),
               ('REAL Knaanic, rules as observed (mixed)', lambda w: speller(w, rng)),
               ('REAL Knaanic + loose', lambda w: speller(loose(w), rng))):
    s = measure([fn(w) for w in czw[:N]]); rows[vn] = dict(dist=dist(s), **{k: s[k] for k in KEYS})
    print('Czech 1613'.ljust(11), vn.ljust(42), f"dist {dist(s):5}  h2 {s['h2']:.2f}  len {s['mean_len']:.2f}  top10 {s['top10_share']:.3f}  near {s['near_repeat_pct']:.2f}  sib {s['sib']}  mid {s['mid']}")
# Skylar's follow-up: Knaanic WITHOUT vowels = Czech squeezed into Hebrew's 22 consonant slots by the learned map, vowels dropped
HEB22 = set('אבגדהוזחטיכלמנסעפצקרשת')
def consonants_only(w, keep_initial_aleph):
    u = units(w); out = []
    for i, x in enumerate(u):
        if x in 'aeiou':
            if i == 0 and keep_initial_aleph: out.append('א')
            continue
        c = tally.get((x, '')); ch = best((x, '')) if c else (OK[x][0] if x in OK else None)
        if ch and ch != '-': out.append(ch)
    return ''.join(out) or w
for vn, fn in (('Knaanic consonants only (22 slots)', lambda w: consonants_only(w, False)),
               ('  same + aleph for an initial vowel', lambda w: consonants_only(w, True))):
    ws = [fn(w) for w in czw[:N]]
    s = measure(ws); rows[vn.strip()] = dict(dist=dist(s), **{k: s[k] for k in KEYS})
    print('Czech 1613'.ljust(11), vn.ljust(42), f"dist {dist(s):5}  h2 {s['h2']:.2f}  len {s['mean_len']:.2f}  top10 {s['top10_share']:.3f}  near {s['near_repeat_pct']:.2f}  sib {s['sib']}  mid {s['mid']}  letters used {len(set(''.join(ws)))}")
pv = [novowel(unicodedata.normalize('NFD', w).encode('ascii', 'ignore').decode() or w) for w in czw[:N]]
print('  (plain vowel-less Czech uses', len(set(''.join(pv))), 'letters)')
print('\nsample:', ' '.join(speller(w) for w in czw[:12]))
json.dump(dict(pairs=PAIRS, rules={f'{k[0]} {k[1]}'.strip(): dict(v) for k, v in tally.items()}, results=rows),
          open(HERE / 'round12.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
