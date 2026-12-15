"""Round 15 (plan item 4): EVOLVE a writing system. A genetic search over spelling-rule sets applied to real texts
(Czech 1613, Latin Vulgate, German 1912, Hebrew MT no marks, English KJV), scored by distance to the Voynich.
Genome, per source letter: keep | drop | merge into another letter | split into two glyphs (letter + one of 4 extra marks)
| vary (written as itself or an alternate glyph, 50/50 = loose spelling); plus keep-first-letter, a line-start mark and a
line-end mark. Fitness = round-5 distance (h2, word length, top-10 share, near-repeats, families, middle-change) + the
round-8 line-edge measure (first/last word letter-mix difference). Texts cut into 8-word lines.
Overfitting check: fit to HALF the Voynich pages (even), report distance to the other half (odd).
Question: do independent runs converge on the same KIND of rules?
Usage: python -I round15_evolve.py <ZL> <VA texts> <corpora/raw> [runs per language] [generations]"""
import sys, re, json, math, random, collections, pathlib, multiprocessing as mp
HERE = pathlib.Path(__file__).parent
NW = 8000; LINE = 8
KEYS = ['h2', 'mean_len', 'top10', 'near', 'sib', 'mid', 'lf', 'll']
SPREAD = {'h2': 0.3, 'mean_len': 0.8, 'top10': 0.07, 'near': 0.6, 'sib': 15, 'mid': 12, 'lf': 3, 'll': 3}
EXTRA = ['1', '2', '3', '4']; ALT = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

def measure(lines):
    w = [x for l in lines for x in l if x]
    text = ' '.join(w); uni = collections.Counter(text); bi = collections.Counter(zip(text, text[1:]))
    def ent(c): n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
    h2 = ent(bi) - ent(uni); ml = sum(map(len, w)) / len(w); c = collections.Counter(w)
    top10 = sum(v for _, v in c.most_common(10)) / len(w)
    def near(a, b):
        if a == b or abs(len(a) - len(b)) > 1: return False
        if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
        s, l = sorted((a, b), key=len); return any(l[:i] + l[i + 1:] == s for i in range(len(l)))
    nr = 100 * sum(1 for a, b in zip(w, w[1:]) if near(a, b)) / (len(w) - 1)
    S = set(c); pos = collections.Counter(); wn = 0
    for t in S:
        f = 0
        for i in range(len(t)):
            if t[:i] + t[i + 1:] in S:
                f = 1; rel = i / max(1, len(t) - 1); pos['s' if rel < .25 else 'e' if rel > .75 else 'm'] += 1
        wn += f
    sib = 100 * wn / len(S); mid = 100 * pos['m'] / (sum(pos.values()) or 1)
    first, last, midc = collections.Counter(), collections.Counter(), collections.Counter()
    for l in lines:
        l = [x for x in l if x]
        if len(l) < 3: continue
        first.update(l[0]); last.update(l[-1])
        for x in l[1:-1]: midc.update(x)
    def tv(a, b):
        na, nb = sum(a.values()) or 1, sum(b.values()) or 1; return 50 * sum(abs(a[k] / na - b[k] / nb) for k in set(a) | set(b))
    return dict(h2=h2, mean_len=ml, top10=top10, near=nr, sib=sib, mid=mid, lf=tv(first, midc), ll=tv(last, midc))
def dist(s, t): return math.sqrt(sum(((s[k] - t[k]) / SPREAD[k]) ** 2 for k in KEYS))

def random_genome(alpha, rng):
    return dict(acts={a: rng.choice(['keep'] * 3 + ['drop', 'merge', 'split', 'vary']) for a in alpha},
                merge={a: rng.choice(alpha) for a in alpha}, split={a: rng.choice(EXTRA) for a in alpha},
                alt={a: rng.choice(ALT) for a in alpha}, keep_first=rng.random() < .5,
                start=rng.choice([None] + EXTRA), end=rng.choice([None] + EXTRA))
def apply(g, lines, seed=0):
    rng = random.Random(seed); out = []
    for l in lines:
        nl = []
        for wi, w in enumerate(l):
            s = []
            for i, ch in enumerate(w):
                act = g['acts'].get(ch, 'keep')
                if i == 0 and g['keep_first']: act = 'keep'
                if act == 'keep': s.append(ch)
                elif act == 'merge': s.append(g['merge'][ch])
                elif act == 'split': s.append(ch + g['split'][ch])
                elif act == 'vary': s.append(ch if rng.random() < .5 else g['alt'][ch])
            s = ''.join(s)
            if wi == 0 and g['start']: s = g['start'] + s
            if wi == len(l) - 1 and g['end']: s = s + g['end']
            nl.append(s)
        out.append(nl)
    return out
def mutate(g, alpha, rng, rate=.08):
    g = json.loads(json.dumps(g))
    for a in alpha:
        if rng.random() < rate: g['acts'][a] = rng.choice(['keep', 'drop', 'merge', 'split', 'vary'])
        if rng.random() < rate: g['merge'][a] = rng.choice(alpha)
        if rng.random() < rate / 2: g['split'][a] = rng.choice(EXTRA)
    if rng.random() < .1: g['keep_first'] = not g['keep_first']
    if rng.random() < .1: g['start'] = rng.choice([None] + EXTRA)
    if rng.random() < .1: g['end'] = rng.choice([None] + EXTRA)
    return g
def cross(a, b, alpha, rng):
    c = json.loads(json.dumps(a))
    for x in alpha:
        if rng.random() < .5:
            for k in ('acts', 'merge', 'split', 'alt'): c[k][x] = b[k][x]
    for k in ('keep_first', 'start', 'end'):
        if rng.random() < .5: c[k] = b[k]
    return c

def run(args):
    name, lines, alpha, target, holdout, seed, gens, pop = args
    rng = random.Random(seed)
    P = [random_genome(alpha, rng) for _ in range(pop)]
    P[0] = dict(acts={a: 'keep' for a in alpha}, merge={a: a for a in alpha}, split={a: '1' for a in alpha},
                alt={a: 'A' for a in alpha}, keep_first=False, start=None, end=None)  # 'as written' is in the first population
    def fit(g): return dist(measure(apply(g, lines)), target)
    F = [fit(g) for g in P]
    for _ in range(gens):
        NP = [P[min(range(pop), key=F.__getitem__)]]  # elitism
        while len(NP) < pop:
            a = min(rng.sample(range(pop), 3), key=F.__getitem__); b = min(rng.sample(range(pop), 3), key=F.__getitem__)
            NP.append(mutate(cross(P[a], P[b], alpha, rng), alpha, rng))
        P = NP; F = [fit(g) for g in P]
    i = min(range(pop), key=F.__getitem__); g = P[i]; s = measure(apply(g, lines))
    return dict(text=name, seed=seed, fit=round(F[i], 2), holdout=round(dist(s, holdout), 2),
                stats={k: round(v, 2) for k, v in s.items()}, genome=g)

VOW = set('aeiouy') | set('אהוי')
def summarize(r):
    g = r['genome']; acts = g['acts']; v = [a for a in acts if a in VOW]; c = [a for a in acts if a not in VOW]
    def share(group, act): return round(100 * sum(1 for a in group if acts[a] == act) / max(1, len(group)))
    return dict(vowel_drop=share(v, 'drop'), vowel_keep=share(v, 'keep'), cons_drop=share(c, 'drop'), merge=share(list(acts), 'merge'),
                split=share(list(acts), 'split'), vary=share(list(acts), 'vary'), keep_first=g['keep_first'],
                line_start=bool(g['start']), line_end=bool(g['end']),
                distinct_glyphs=len(set(''.join(''.join(l) for l in apply(g, LINES[r['text']][:300])))))

if __name__ == '__main__':
    ZL, TEXTS, RAWD = sys.argv[1:4]
    RUNS = int(sys.argv[4]) if len(sys.argv) > 4 else 4; GENS = int(sys.argv[5]) if len(sys.argv) > 5 else 30
    sys.stdout.reconfigure(encoding='utf-8')
    r3 = open(HERE / 'round3.py', encoding='utf-8').read()
    sys.argv = ['x', ZL, TEXTS, RAWD, 'x']; __file__ = str(HERE / 'round3.py')
    exec(r3[:r3.index("C = {'VOYNICH'")])
    r8 = open(HERE / 'round8_four_ideas.py', encoding='utf-8').read()
    exec(r8[r8.index('def clean'):r8.index('vlines =')])
    plist = list(pages.values())
    A = [l for i, p in enumerate(plist) if i % 2 == 0 for l in p]; B = [l for i, p in enumerate(plist) if i % 2 == 1 for l in p]
    tA, tB = measure(A), measure(B)
    print('Voynich half A (fit):', {k: round(v, 2) for k, v in tA.items()}); print('Voynich half B (held out):', {k: round(v, 2) for k, v in tB.items()})
    print('distance A<->B (how far the two halves sit from each other):', round(dist(tA, tB), 2))
    SRC = {'Czech 1613': vpl('ces1613'), 'Latin Vulgate': va_words('bible', 'vulgate'), 'German 1912': va_words('bible', 'luther1912'),
           'Hebrew MT (no marks)': va_words('tanakh', 'mt'), 'English KJV': va_words('bible', 'kjv')}
    LINES = {k: [v[i:i + LINE] for i in range(0, NW, LINE)] for k, v in SRC.items()}
    jobs = []
    for k, lines in LINES.items():
        alpha = sorted(set(''.join(''.join(l) for l in lines)))
        for s in range(RUNS): jobs.append((k, lines, alpha, tA, tB, 1000 + s * 17 + len(jobs), GENS, 24))
    for k, lines in LINES.items(): print(f'{k:22} as written: dist to A {dist(measure(lines), tA):.2f}')
    results = []
    for j in jobs:
        results.append(run(j)); print(f"  run done: {j[0]} seed {j[5]} fit {results[-1]['fit']}", flush=True)
    print('\ntext'.ljust(23), 'fit(A) holdout(B)  vowel-drop vowel-keep cons-drop merge split vary keepfirst start end glyphs  | h2 len sib near lf ll')
    for r in sorted(results, key=lambda r: r['fit']):
        s = summarize(r); r['summary'] = s; st = r['stats']
        print(f"{r['text']:22} {r['fit']:6} {r['holdout']:8}   {s['vowel_drop']:6}% {s['vowel_keep']:6}% {s['cons_drop']:6}% {s['merge']:4}% {s['split']:4}% {s['vary']:3}% {str(s['keep_first']):6} {str(s['line_start']):5} {str(s['line_end']):5} {s['distinct_glyphs']:4}  | {st['h2']} {st['mean_len']} {st['sib']:.0f} {st['near']:.1f} {st['lf']:.0f} {st['ll']:.0f}")
    json.dump(dict(targetA=tA, targetB=tB, results=results), open(HERE / 'round15.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
