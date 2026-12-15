"""Round 16 (plan item 5 + Skylar's add-on): bath section structure, and do the ain / aiin / aiiin words behave like NUMBERS?
Alex already showed (2026-12-18-listes-et-nombres; 2026-11-18-nombres-et-reperes): no column tables, no formula-list repeats,
no line-start numbering, zodiac figures not numbered 1-30. Not redone. Here, Skylar's specific question:
the 'i-count' k in [prefix]a + i*k + n. If it were a count/dose:
 T1 value spread: how often each k occurs (by section);
 T2 interchangeable slot: the word AFTER a number should not depend on its value ('ij pounde', 'iij pounde').
    Measure: distance (Jensen-Shannon) between next-word distributions for k=2 vs k=3, against the noise floor
    (two random halves of the same k) -> ratio near 1 = interchangeable like numerals; >> 1 = different words;
 T3 counting: in consecutive lines, does k go up by one (k -> k+1) more than with the lines shuffled?
 T4 fixed slot: where in the line these words sit, and whether k changes with position.
Control: Two Fifteenth-Century Cookery-Books (Austin 1888 ed., Harleian 279 c.1430 / Harl. 4016 c.1450; Internet Archive OCR,
public domain) using Roman numerals j, ij, iij, iiij (value = number of minims). OCR is noisy (thorn often read as 'j'):
so for the control only ij, iij, iiij (k = 2..4) count; 'j' alone is excluded.
Usage: python -I round16_bath_numbers.py <ZL> <austin_two15c_cookery.txt>"""
import sys, re, math, random, collections, statistics
sys.stdout.reconfigure(encoding='utf-8')
ZL, AUSTIN = sys.argv[1:3]
def clean(t):
    t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t).replace(',', '.')
    return [w for w in (re.sub(r'[^a-z]', '', x) for x in t.split('.')) if w]
sec = {}; lines = []  # (section, page, words)
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)>\s*<!(.*)>', line)
    if m: sec[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))).get('I', '?'); continue
    m = re.match(r'<(f\w+)\.(\d+),(.)P\w*>\s*(.*)', line)
    if m:
        ws = clean(m.group(4))
        if ws: lines.append((sec.get(m.group(1), '?'), m.group(1), ws))
SECT = {'H': 'herbal', 'B': 'bath/biological', 'S': 'stars', 'P': 'pharma', 'A': 'astro', 'C': 'cosmo', 'Z': 'zodiac', 'T': 'text'}
VF = re.compile(r'^(.*?)a(i{0,4})([nr])$')
def vk(w):
    m = VF.match(w)
    return (len(m.group(2)), m.group(1), m.group(3)) if m else None
RF = re.compile(r'^(i{1,3})j$')
def rk(w):
    m = RF.match(w); return len(m.group(1)) + 1 if m else None

def jsd(a, b):
    na, nb = sum(a.values()), sum(b.values()); out = 0
    for k in set(a) | set(b):
        p, q = a[k] / na, b[k] / nb; m = (p + q) / 2
        if p: out += p / 2 * math.log2(p / m)
        if q: out += q / 2 * math.log2(q / m)
    return out
def slot_test(nexts, k1, k2, rng, reps=200):
    A, B = nexts[k1], nexts[k2]; n = min(len(A), len(B)) // 2
    if n < 15: return None
    between = statistics.mean(jsd(collections.Counter(rng.sample(A, n)), collections.Counter(rng.sample(B, n))) for _ in range(reps))
    within = statistics.mean(jsd(*[collections.Counter(x) for x in (lambda s: (s[:n], s[n:2 * n]))(rng.sample(A, 2 * n))]) for _ in range(reps))
    return round(between, 3), round(within, 3), round(between / within, 2), n
def counting(seq_lines, getk, rng):
    """seq_lines: list of lists of k values per line (only lines with >=1 family word). share of consecutive pairs where
    first-k of next line = first-k of this line + 1, vs shuffled line order."""
    ks = [l[0] for l in seq_lines]
    def rate(s): return sum(1 for a, b in zip(s, s[1:]) if b == a + 1) / max(1, len(s) - 1)
    real = rate(ks); sh = statistics.mean(rate(rng.sample(ks, len(ks))) for _ in range(500))
    same = sum(1 for a, b in zip(ks, ks[1:]) if a == b) / max(1, len(ks) - 1)
    same_sh = statistics.mean((lambda s: sum(1 for a, b in zip(s, s[1:]) if a == b) / max(1, len(s) - 1))(rng.sample(ks, len(ks))) for _ in range(500))
    return dict(pairs=len(ks) - 1, up_by_one=round(real, 3), up_by_one_shuffled=round(sh, 3), same=round(same, 3), same_shuffled=round(same_sh, 3))

rng = random.Random(16)
print('T1 value spread: share of words that are [prefix]a+i*k+n, and k distribution, by section')
bysec = collections.defaultdict(lambda: [0, collections.Counter()])
for s, p, ws in lines:
    for w in ws:
        bysec[s][0] += 1; r = vk(w)
        if r and r[2] == 'n': bysec[s][1][r[0]] += 1
for s, (n, c) in sorted(bysec.items(), key=lambda x: -x[1][0]):
    if n < 1500: continue
    tot = sum(c.values()); print(f'  {SECT.get(s, s):16} words {n:6}  family {100 * tot / n:4.1f}%   k=0..3: ' + ' '.join(f'{100 * c[k] / tot:4.1f}%' for k in range(4)))

def analyse(name, line_words, getk):
    nexts = collections.defaultdict(list); pos = collections.defaultdict(list); seq = []
    for ws in line_words:
        ks = []
        for i, w in enumerate(ws):
            k = getk(w)
            if k is None: continue
            ks.append(k); pos[k].append('first' if i == 0 else 'last' if i == len(ws) - 1 else 'mid')
            if i + 1 < len(ws): nexts[k].append(ws[i + 1])
        if ks: seq.append(ks)
    print(f'\n{name}')
    print('  counts by k:', {k: len(v) for k, v in sorted(pos.items())})
    ks = sorted(k for k in nexts if len(nexts[k]) >= 40)
    for a, b in zip(ks, ks[1:]):
        r = slot_test(nexts, a, b, rng)
        if r: print(f'  T2 next word, k={a} vs k={b}: JSD between {r[0]}, noise floor {r[1]}, ratio {r[2]}  (n={r[3]} per half)')
    print('  T3 consecutive lines:', counting(seq, getk, rng))
    for k in sorted(pos):
        if len(pos[k]) >= 30:
            c = collections.Counter(pos[k]); n = len(pos[k]); print(f'  T4 k={k}: first {100 * c["first"] / n:.0f}%  mid {100 * c["mid"] / n:.0f}%  last {100 * c["last"] / n:.0f}%  (n={n})')
    return nexts

allw = [w for _, _, ws in lines for w in ws]; c_all = collections.Counter(allw)
analyse('VOYNICH, all paragraph text: k = i-count in [prefix]a+i*k+n', [ws for _, _, ws in lines], lambda w: (vk(w) or (None,))[0] if vk(w) and vk(w)[2] == 'n' else None)
analyse('VOYNICH, bath/biological only', [ws for s, _, ws in lines if s == 'B'], lambda w: vk(w)[0] if vk(w) and vk(w)[2] == 'n' else None)
analyse('VOYNICH, same prefix only (d-: dain/daiin/daiiin)', [ws for _, _, ws in lines], lambda w: vk(w)[0] if vk(w) and vk(w)[2] == 'n' and vk(w)[1] == 'd' else None)
# real-word control in the Voynich: two DIFFERENT frequent words should give ratio >> 1
nx = collections.defaultdict(list)
for _, _, ws in lines:
    for i, w in enumerate(ws[:-1]):
        if w in ('chedy', 'shedy', 'qokeey', 'qokain'): nx[w].append(ws[i + 1])
for a, b in (('chedy', 'shedy'), ('chedy', 'qokeey')):
    r = slot_test(nx, a, b, rng); print(f'  control, different Voynich words {a} vs {b}: ratio {r[2]} (n={r[3]})')

txt = open(AUSTIN, encoding='utf-8', errors='replace').read()
alines = [re.findall(r'[a-z]+', l.lower()) for l in txt.split('\n')]
alines = [l for l in alines if len(l) >= 3]
nx = analyse('RECIPES 15th c. (Austin ed.), Roman numerals ij/iij/iiij (k = value)', alines, rk)
print('  most common word after a numeral:', collections.Counter(w for k in nx for w in nx[k]).most_common(10))
an = collections.defaultdict(list)
for l in alines:
    for i, w in enumerate(l[:-1]):
        if w in ('take', 'caste', 'and', 'hem'): an[w].append(l[i + 1])
for a, b in (('take', 'caste'),):
    r = slot_test(an, a, b, rng); print(f'  control, different recipe words {a} vs {b}: ratio {r[2]} (n={r[3]})')

# T3b: is the line-to-line 'same k' just page-level drift? shuffle lines WITHIN each page only
bypage = collections.defaultdict(list)
for s, p, ws in lines:
    ks = [vk(w)[0] for w in ws if vk(w) and vk(w)[2] == 'n']
    if ks: bypage[p].append(ks[0])
def same(seqs): 
    pr = [(a, b) for s in seqs for a, b in zip(s, s[1:])]; return sum(a == b for a, b in pr) / len(pr), sum(b == a + 1 for a, b in pr) / len(pr)
real = same(bypage.values())
shw = [same([rng.sample(v, len(v)) for v in bypage.values()]) for _ in range(300)]
print(f"\nT3b within-page: same k next line {real[0]:.3f} vs lines shuffled inside each page {statistics.mean(x[0] for x in shw):.3f}; up-by-one {real[1]:.3f} vs {statistics.mean(x[1] for x in shw):.3f}")
