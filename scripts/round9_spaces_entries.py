"""Round 9 (12-14).
A) Are the Voynich's spaces real word breaks? Remove spaces, then let the letters vote: a boundary is likely where the
   next letter becomes hard to guess (high 'branching entropy', a classic unsupervised word-finding trick).
   Score = how well those guessed breaks line up with the spaces actually written (F1, %). In real languages spaces are
   true word breaks, so this gives the normal range.
B) Do lines work like entries (headword + description)? Lines that START with the same word should share more of their
   other words than random line pairs, if the first word names what the line is about. Real comparison: scripture verses.
Usage: python -I round9_spaces_entries.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, math, random, collections, pathlib, json, statistics
HERE = pathlib.Path(__file__).parent
src = open(HERE/'round8_four_ideas.py', encoding='utf-8').read()
exec(src[:src.index("def chunk")])
K = 3
def seg_f1(lines):
    text_lines = [''.join(l) for l in lines]; gold = []
    for l in lines:
        b = set(); p = 0
        for w in l[:-1]: p += len(w); b.add(p)
        gold.append(b)
    nxt = collections.defaultdict(collections.Counter); prv = collections.defaultdict(collections.Counter)
    for t in text_lines:
        for i in range(len(t)):
            if i >= K: nxt[t[i-K:i]][t[i]] += 1
            if i + K < len(t): prv[t[i+1:i+1+K]][t[i]] += 1
    def H(c):
        n = sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values()) if n else 0
    tp = fp = fn = 0
    for t, g in zip(text_lines, gold):
        sc = [0.0]*(len(t)+1)
        for i in range(1, len(t)):
            sc[i] = (H(nxt[t[i-K:i]]) if i >= K else 0) + (H(prv[t[i:i+K]]) if i + K <= len(t) else 0)
        guess = {i for i in range(2, len(t)-1) if sc[i] > sc[i-1] and sc[i] >= sc[i+1] and sc[i] > 0}
        tp += len(guess & g); fp += len(guess - g); fn += len(g - guess)
    p = tp/(tp+fp) if tp+fp else 0; r = tp/(tp+fn) if tp+fn else 0
    return round(100*2*p*r/(p+r), 1) if p+r else 0
def verse_lines(work, ver, limit=2000):
    d = pathlib.Path(TEXTS)/work/ver; out = []
    for f in sorted(d.rglob('*.json'), key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', str(p))]):
        for v in json.load(open(f, encoding='utf-8')).get('verses', []):
            ws = toks(v.get('t', ''))
            if len(ws) >= 3: out.append(ws)
        if len(out) >= limit: break
    return out[:limit]
REALV = {'Hebrew (VA verses)': verse_lines('tanakh', 'mt'), 'Arabic Quran (VA verses)': verse_lines('quran', 'tanzil'),
         'Latin Vulgate (VA verses)': verse_lines('bible', 'vulgate'), 'Greek NT (VA verses)': verse_lines('bible', 'tisch'),
         'English KJV (VA verses)': verse_lines('bible', 'kjv')}
ps = peshitta()[:16000]; REALV['Syriac (8-word lines)'] = [ps[i:i+8] for i in range(0, len(ps)-8, 8)]
cz = vpl('ces1613')[:16000]; REALV['Czech 1613 (8-word lines)'] = [cz[i:i+8] for i in range(0, len(cz)-8, 8)]
me = vpl('engWycliffe')[:16000]; REALV['Middle English (8-word lines)'] = [me[i:i+8] for i in range(0, len(me)-8, 8)]
print('A) word-break agreement (F1 %): letters-only guess vs written spaces')
print('  VOYNICH'.ljust(34), seg_f1(vlines[:2000]))
for k, L in REALV.items(): print(('  '+k).ljust(34), seg_f1(L[:2000]))
def entry(lines):
    rng = random.Random(2); by = collections.defaultdict(list)
    for l in lines:
        if len(l) >= 3: by[l[0]].append(set(l[1:]))
    def jac(a, b): return len(a & b)/len(a | b)
    same = [jac(a, b) for g in by.values() if len(g) >= 2 for i, a in enumerate(g[:20]) for b in g[i+1:20]]
    allr = [set(l[1:]) for l in lines if len(l) >= 3]
    rand = [jac(rng.choice(allr), rng.choice(allr)) for _ in range(len(same) or 1)]
    return round(100*statistics.mean(same), 2), round(100*statistics.mean(rand), 2), round(statistics.mean(same)/statistics.mean(rand), 2)
print('\nB) lines with the SAME first word: shared rest-of-line words vs random line pairs (%, %, ratio)')
print('  VOYNICH lines'.ljust(34), entry(vlines))
for k, L in REALV.items():
    if 'verses' in k: print(('  '+k).ljust(34), entry(L))
