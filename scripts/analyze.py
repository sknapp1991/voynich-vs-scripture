"""Voynich (ZL3b-n, EVA) vs Verses Across texts: same-size samples, same measurements.
Read-only on VA data. Usage: python -I analyze.py <ZL file> <VA data/texts dir> <VA catalog.json> <out.json>"""
import sys, json, re, math, random, unicodedata, collections, pathlib

ZL, TEXTS, CATALOG, OUT = sys.argv[1:5]
N = 30000  # words per sample (Voynich has ~38k)

def voynich_words(path, section=None):
    words = []
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.match(r'<(f\w+)\.[^>]*>\s*(.*)', line)
        if not m: continue
        t = m.group(2)
        t = re.sub(r'<[^>]*>', '', t)                 # comments/markers
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)  # [a:b] -> first reading
        t = re.sub(r'\{[^}]*\}', '', t)               # ligature/odd glyph notes
        t = t.replace(',', '.')                         # uncertain space = space
        for w in t.split('.'):
            w = re.sub(r'[^a-z]', '', w.lower())
            if w and '?' not in w: words.append(w)
    return words

def norm(s):
    s = unicodedata.normalize('NFD', s)
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return s.lower()

def va_words(work, version):
    d = pathlib.Path(TEXTS) / work / version
    files = sorted(d.rglob('*.json'), key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', str(p))])
    words = []
    for f in files:
        try: j = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        for v in j.get('verses', []):
            for w in re.findall(r'\w+', norm(v.get('t', ''))):
                if not w.isdigit(): words.append(w)
        if len(words) > N * 3: break
    return words

def ent(counter):
    n = sum(counter.values()); return -sum(c/n*math.log2(c/n) for c in counter.values())

def stats(words):
    w = words[:N]
    if len(w) < N: return None
    text = ' '.join(w)
    uni = collections.Counter(text); bi = collections.Counter(zip(text, text[1:]))
    h1 = ent(uni); h2 = ent(bi) - h1          # conditional entropy of next char
    lens = [len(x) for x in w]; ml = sum(lens)/len(lens)
    sd = (sum((l-ml)**2 for l in lens)/len(lens))**.5
    c = collections.Counter(w)
    rep = sum(1 for a, b in zip(w, w[1:]) if a == b) / (len(w)-1)
    def near(a, b):  # differ by one letter (substitution/insert/delete)
        if a == b or abs(len(a)-len(b)) > 1: return False
        if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
        s, l = sorted((a, b), key=len); return any(l[:i]+l[i+1:] == s for i in range(len(l)))
    nr = sum(1 for a, b in zip(w, w[1:]) if near(a, b)) / (len(w)-1)
    return dict(words=len(w), alphabet=len(uni)-1, h1=round(h1, 3), h2=round(h2, 3),
                mean_len=round(ml, 2), sd_len=round(sd, 2), vocab=len(c),
                hapax=round(sum(1 for v in c.values() if v == 1)/len(c), 3),
                top10_share=round(sum(v for _, v in c.most_common(10))/len(w), 3),
                repeat_pct=round(100*rep, 3), near_repeat_pct=round(100*nr, 3))

cat = json.load(open(CATALOG, encoding='utf-8'))
res = {}
vw = voynich_words(ZL); res['VOYNICH (ZL3b, all)'] = stats(vw)
rnd = vw[:]; random.Random(1).shuffle(rnd); res['VOYNICH shuffled (control)'] = stats(rnd)

# one or two versions per language, scripture first; skip Chinese (characters, not letters)
picked, per_lang = [], collections.Counter()
for v in cat['versions']:
    lang = v['language']
    if lang == 'zh' or v.get('kind') not in (None, 'native') or '-ai-' in v['id']: continue
    if per_lang[lang] >= (3 if lang == 'en' else 2): continue
    if not (pathlib.Path(TEXTS) / v['work'] / v['id']).exists(): continue
    picked.append(v); per_lang[lang] += 1
for v in picked:
    s = stats(va_words(v['work'], v['id']))
    if s: res[f"{v['language']} | {v['work']} | {v['name'][:38]}"] = s
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, s in res.items():
    print(f"{k[:58]:58} h2={s['h2']:.2f} len={s['mean_len']:.2f} vocab={s['vocab']:5} rep%={s['repeat_pct']:.2f} near%={s['near_repeat_pct']:.2f} top10={s['top10_share']}")
