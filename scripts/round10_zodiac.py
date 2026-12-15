"""Round 10: zodiac labels. If labels are day numbers/names (1-30), the same labels should recur on every month page.
If they're star or saint names, each page should be mostly its own. Measure overlap of label words between zodiac pages,
vs. overlap between random same-size sets of label words from elsewhere in the book."""
import sys, re, random, collections, itertools
ZL = sys.argv[1]
def clean(t):
    t = re.sub(r'<[^>]*>', '', t); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t).replace(',', '.')
    return [w for w in (re.sub(r'[^a-z]', '', x) for x in t.split('.')) if w]
page = {}; zod = collections.defaultdict(list); other_labels = []; month = {}
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)>\s*<!(.*)>', line)
    if m: page = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); pg = m.group(1); continue
    m = re.match(r'<(f\w+)\.(\d+),(.)(\w)[^>]*>\s*(.*)', line)
    if not m: continue
    ws = clean(m.group(5)); kind = m.group(4)
    if not ws: continue
    if page.get('I') == 'Z' and kind in 'LRC' and len(ws) <= 3: zod[m.group(1)].append(ws[0])
    elif kind == 'L': other_labels.append(ws[0])
pages = {p: v for p, v in zod.items() if len(v) >= 10}
print('zodiac pages with labels:', {p: len(v) for p, v in pages.items()})
def overlap(a, b): a, b = set(a), set(b); return len(a & b) / min(len(a), len(b))
real = [overlap(a, b) for a, b in itertools.combinations(pages.values(), 2)]
rng = random.Random(4); pool = other_labels + [w for v in pages.values() for w in v]
rand = []
for _ in range(2000):
    a, b = rng.sample(pool, 30), rng.sample(pool, 30); rand.append(overlap(a, b))
print(f'zodiac page vs page: shared label words {100*sum(real)/len(real):.1f}% (pairs {len(real)})')
print(f'random label sets of 30: {100*sum(rand)/len(rand):.1f}%')
allz = collections.Counter(w for v in pages.values() for w in set(v))
print('label words on 3+ zodiac pages:', [(w, c) for w, c in allz.most_common(12) if c >= 3])
print('distinct zodiac label words:', len(allz), 'of', sum(len(v) for v in pages.values()), 'labels')
