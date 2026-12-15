"""Round 20 (12-14, Skylar: 'if not numbers, what else could aiin be?'). Four ideas, four tests, with real-text yardsticks.
 1 ENDING: is -aiin a productive suffix? stems seen with -aiin that also appear with other common endings
   (Latin -us/-um/-i/-is etc. as the yardstick).
 2 FUNCTION WORD: is 'daiin' spread like 'et'/'and' (on most pages, evenly) or clumped like a topic word?
 3 FILLER: does the aiin-word carry information about its neighbors (real words do; random filler doesn't)?
   And does deleting aiin-family words make the rest look more or less like language?
 4 FLOURISH: does the -aiin rate depend on scribe (ZL $H hand) and on line position (line end)?
Usage: python -I round20_aiin.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, math, random, collections, pathlib, statistics
HERE = pathlib.Path(__file__).parent
r3 = open(HERE/'round3.py', encoding='utf-8').read()
ZL, TEXTS, RAWD = sys.argv[1:4]; sys.argv = ['x', ZL, TEXTS, RAWD, 'x']
exec(r3[:r3.index("C = {'VOYNICH'")])

def clean(t):
    t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t).replace(',', '.')
    return [w for w in (re.sub(r'[^a-z]', '', x) for x in t.split('.')) if w]
pages = collections.OrderedDict(); hands = collections.defaultdict(list); lines = []; meta = {}
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)>\s*<!(.*)>', line)
    if m: meta = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); continue
    m = re.match(r'<(f\w+)\.(\d+),(.)(\w)[^>]*>\s*(.*)', line)
    if not m or m.group(4) != 'P': continue
    ws = clean(m.group(5))
    if not ws: continue
    pages.setdefault(m.group(1), []).extend(ws); hands[meta.get('H', '?')].extend(ws); lines.append(ws)
vw = [w for p in pages.values() for w in p]
AIIN = re.compile(r'a?i+n$')   # ain / aiin / aiiin endings
def is_aiin(w): return bool(re.search(r'ai+n$', w))

# 1 ENDING productivity
def productivity(words, suffix_re, other_endings):
    c = collections.Counter(words); stems_suffix = collections.Counter()
    for w in c:
        m = re.search(suffix_re, w)
        if m and m.start() >= 1: stems_suffix[w[:m.start()]] += 1
    shared = sum(1 for s in stems_suffix if any((s + e) in c for e in other_endings))
    return len(stems_suffix), round(100 * shared / max(1, len(stems_suffix)), 1)
v_other = ['y', 'dy', 'edy', 'ol', 'al', 'ar', 'or', 'eey', 'ey', 'am']
print('1 ENDING: stems taking the ending, and % of them also seen with other common endings')
print('  Voynich -aiin/-ain'.ljust(34), productivity(vw, r'ai+n$', v_other))
lat = va_words('bible', 'vulgate')[:40000]
print('  Latin -us (yardstick)'.ljust(34), productivity(lat, r'us$', ['um', 'i', 'o', 'is', 'os', 'a', 'am', 'ae', 'e']))
print('  Latin -ibus (rarer ending)'.ljust(34), productivity(lat, r'ibus$', ['us', 'um', 'i', 'is', 'a', 'em', 'es']))

# 2 FUNCTION WORD spread: share of pages containing it, and clumping (variance/mean of per-page counts)
def spread(page_lists, word):
    counts = [p.count(word) for p in page_lists]; mean = statistics.mean(counts)
    return round(100 * sum(1 for x in counts if x) / len(counts)), round(statistics.pvariance(counts) / mean, 2) if mean else None
vp = [p for p in pages.values() if len(p) >= 60]
def chunks(w, n=94): return [w[i:i+n] for i in range(0, len(w) - n, n)][:len(vp)]
print('\n2 FUNCTION WORD: % of pages containing the word; clumping (1 = random, higher = topic-like)')
for wd in ('daiin', 'aiin', 'chol', 'ol', 'chedy'): print(f'  Voynich {wd}'.ljust(34), spread(vp, wd))
print('  Latin et'.ljust(34), spread(chunks(lat), 'et')); print('  Latin dominus (topic word)'.ljust(34), spread(chunks(lat), 'dominus'))
kjv = va_words('bible', 'kjv')[:60000]
print('  English and'.ljust(34), spread(chunks(kjv), 'and')); print('  English lord (topic word)'.ljust(34), spread(chunks(kjv), 'lord'))

# 3 FILLER: information the word gives about the NEXT word (bits), vs. same word in shuffled order
def info_about_next(words, target_test):
    nxt = collections.Counter(b for a, b in zip(words, words[1:]) if target_test(a))
    allnext = collections.Counter(words[1:])
    def H(c): n = sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
    return round(H(allnext) - H(nxt), 2)  # how much narrower the next-word spread is after this word
def vs_shuffle(words, test):
    s = words[:]; random.Random(9).shuffle(s); return info_about_next(words, test), info_about_next(s, test)
print('\n3 FILLER: how much the word narrows down the next word (bits, real vs shuffled). Filler ~ same as shuffled.')
print('  Voynich -aiin words'.ljust(34), vs_shuffle(vw, is_aiin))
print('  Voynich daiin'.ljust(34), vs_shuffle(vw, lambda w: w == 'daiin'))
print('  Latin et'.ljust(34), vs_shuffle(lat, lambda w: w == 'et'))
print('  English and'.ljust(34), vs_shuffle(kjv, lambda w: w == 'and'))
rest = [w for w in vw if not is_aiin(w)]
a, b = stats(vw[:15000]), stats(rest[:15000])
print(f'  Delete all -aiin words: h2 {a["h2"]} -> {b["h2"]}, families: see round 3 (no change in kind); top10 {a["top10_share"]} -> {b["top10_share"]}')

# 4 FLOURISH: rate by scribe hand and by line position
print('\n4 FLOURISH: % of words ending -aiin/-ain, by scribe hand (ZL $H) and by line position')
for h, w in sorted(hands.items()):
    if len(w) > 1500: print(f'  hand {h}'.ljust(34), round(100 * sum(map(is_aiin, w)) / len(w), 1), f'({len(w)} words)')
pos = collections.Counter(); tot = collections.Counter()
for l in lines:
    if len(l) < 3: continue
    for i, w in enumerate(l):
        k = 'first' if i == 0 else 'last' if i == len(l) - 1 else 'middle'; tot[k] += 1; pos[k] += is_aiin(w)
print('  by position'.ljust(34), {k: round(100 * pos[k] / tot[k], 1) for k in ('first', 'middle', 'last')})
