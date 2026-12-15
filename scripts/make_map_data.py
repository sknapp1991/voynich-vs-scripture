"""Plan item 6: data for the 'map of the world's scripture' page. Same 6 measures as round 5 (h2, word length, top-10 share,
near-repeats, families, middle-change) on 15,000 words of every text, then a 2D map by PCA (principal component analysis) on
the z-scored measures. Writes map_data.json. Usage: python -I make_map_data.py <ZL> <VA texts> <corpora/raw> <VA catalog.json>"""
import sys, re, json, math, pathlib
sys.stdout.reconfigure(encoding="utf-8")
HERE = pathlib.Path(__file__).parent
ZL, TEXTS, RAWD, CAT = sys.argv[1:5]
r3 = open(HERE / 'round3.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD, 'x']; __file__ = str(HERE / 'round3.py')
exec(r3[:r3.rindex("\nres = {}")])  # builds C (Voynich + 20 texts)
C['Yiddish | Bible (eBible)'] = vpl('ydd'); C['Amharic | Bible (eBible)'] = vpl('amh')
cat = json.load(open(CAT, encoding='utf-8'))
LANG = {'es': 'Spanish', 'fr': 'French', 'de': 'German', 'it': 'Italian', 'pt': 'Portuguese', 'ru': 'Russian', 'el': 'Greek'}
seen = set()
for v in cat['versions']:
    l = v['language']
    if l in LANG and l not in seen and v.get('kind') in (None, 'native') and '-ai-' not in v['id'] and (pathlib.Path(TEXTS) / v['work'] / v['id']).exists():
        w = va_words(v['work'], v['id'])
        if len(w) >= N: C[f"{LANG[l]} | {v['name'][:34]} (VA)"] = w; seen.add(l)
GROUP = {'VOYNICH': 'Voynich'}
SEM = ('Syriac', 'Aramaic', 'Hebrew', 'Arabic', 'Yiddish')
EUR = ('Latin', 'Czech', 'Middle English', 'English', 'Church Slavonic', 'Spanish', 'French', 'German', 'Italian', 'Portuguese', 'Russian', 'Greek')
rows = []
for k, w in C.items():
    if len(w) < N: continue
    s = stats(w); f = families(w)
    m = dict(h2=s['h2'], len=s['mean_len'], top10=round(100 * s['top10_share'], 1), near=s['near_repeat_pct'],
             families=f['pct_types_with_one_letter_shorter_sibling'], middle=f['where_the_extra_letter_sits'].get('middle', 0))
    lang = k.split(' | ')[0]
    g = 'Voynich' if k == 'VOYNICH' else ('Hebrew-letter and Arabic-letter texts' if lang.startswith(SEM) else
         'European alphabets' if lang.startswith(EUR) else 'Other scripts (Ge\'ez, Coptic, Indic)')
    rows.append(dict(name='Voynich manuscript' if k == 'VOYNICH' else k.replace(' (VA)', ''), group=g, va='(VA)' in k, m=m))
    print(k, m, flush=True)
keys = list(rows[0]['m'])
mu = {k: sum(r['m'][k] for r in rows) / len(rows) for k in keys}
sd = {k: (sum((r['m'][k] - mu[k]) ** 2 for r in rows) / len(rows)) ** .5 for k in keys}
Z = [[(r['m'][k] - mu[k]) / sd[k] for k in keys] for r in rows]
cov = [[sum(z[i] * z[j] for z in Z) / len(Z) for j in range(len(keys))] for i in range(len(keys))]
def top_eig(M, deflate=None):
    v = [1.0] * len(M)
    for _ in range(500):
        w = [sum(M[i][j] * v[j] for j in range(len(M))) for i in range(len(M))]
        if deflate: d = sum(a * b for a, b in zip(w, deflate)); w = [a - d * b for a, b in zip(w, deflate)]
        n = math.sqrt(sum(a * a for a in w)); v = [a / n for a in w]
    lam = sum(v[i] * sum(M[i][j] * v[j] for j in range(len(M))) for i in range(len(M)))
    return v, lam
v1, l1 = top_eig(cov); v2, l2 = top_eig(cov, v1)
tot = sum(cov[i][i] for i in range(len(keys)))
for r, z in zip(rows, Z): r['x'] = round(sum(a * b for a, b in zip(z, v1)), 3); r['y'] = round(sum(a * b for a, b in zip(z, v2)), 3)
out = dict(words_per_text=N, measures=keys, explained=[round(l1 / tot, 3), round(l2 / tot, 3)],
           axis1={k: round(a, 2) for k, a in zip(keys, v1)}, axis2={k: round(a, 2) for k, a in zip(keys, v2)}, rows=rows)
json.dump(out, open(HERE / 'map_data.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('explained', out['explained'], 'axis1', out['axis1'], 'axis2', out['axis2'])
