"""Round 4b (12-14, Skylar's ideas): more Semitic (Akkadian = Semitic WITH vowels written, Maltese = Semitic in Latin letters,
Amharic), blends (Yiddish = Germanic in Hebrew letters, Maltese = Arabic+Italian), ancient-style Hebrew (fewer vowel letters),
and how one language drifts over time (English 1380s -> 1611 -> modern; Hebrew Biblical -> Mishnaic -> modern).
All 15,000-word samples. Usage: python -I round4_semitic_blends.py <ZL> <VA texts> <corpora/raw>"""
import sys, json, re, collections, pathlib, zipfile, glob
ZL, TEXTS, RAWD = sys.argv[1:4]; HERE = pathlib.Path(__file__).parent
r3 = open(HERE / 'round3.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD, 'x']
exec(r3[:r3.index("C = {'VOYNICH'")])  # loaders + stats/families/doubling, N=15000

def akkadian():
    z = zipfile.ZipFile(RAW / 'oracc-saa01.zip'); out = []
    def walk(o):
        if isinstance(o, dict):
            f = o.get('f')
            if isinstance(f, dict) and f.get('norm') and str(f.get('lang', '')).startswith('akk'): out.extend(toks(f['norm']))
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    for n in z.namelist():
        if '/corpusjson/' in n and n.endswith('.json'):
            try: walk(json.loads(z.read(n)))
            except Exception: pass
    return out

def maltese():
    out = []
    for f in sorted(glob.glob(str(RAW / 'maltese' / 'a*.json'))):
        for p in json.load(open(f, encoding='utf-8'))['query']['pages'].values(): out += toks(p.get('extract', ''))
    return out

def defective(words):  # rough "older Hebrew" spelling: drop vav/yod used as vowel letters inside words
    return [w[0] + re.sub('[וי]', '', w[1:-1]) + w[-1] if len(w) > 2 else w for w in words]

heb = va_words('tanakh', 'mt')
C = {'VOYNICH': voynich_words(ZL),
     'Akkadian (Neo-Assyrian letters, vowels written)': akkadian(),
     'Maltese (Semitic in Latin letters)': maltese(),
     'Amharic NT (Ethiopic script)': vpl('amh'),
     'Yiddish NT (German in Hebrew letters)': vpl('ydd'),
     'Hebrew Biblical, as written': heb,
     'Hebrew Biblical, older-style fewer vowel letters': defective(heb),
     'Hebrew Mishnaic (~200 AD)': va_words('mishnah', 'mishnah-he'),
     'Hebrew modern (eBible heb)': vpl('heb'),
     'English 1380s Wycliffe': vpl('engWycliffe'),
     'English 1611/1769 KJV': va_words('bible', 'kjv'),
     'English modern WEB': va_words('bible', 'web')}
print('corpus'.ljust(50), 'words   h2    len   top10  rep%  near%  sibling%  where(s/m/e)  dbl-x')
for k, w in C.items():
    if len(w) < N: print(k.ljust(50), 'only', len(w), 'words'); continue
    s = stats(w); f = families(w); d = doubling(w); wh = f['where_the_extra_letter_sits']
    print(k.ljust(50), str(len(w)).ljust(7), f"{s['h2']:.2f}  {s['mean_len']:.2f}  {s['top10_share']:.3f}  {s['repeat_pct']:.2f}  {s['near_repeat_pct']:.2f}  {f['pct_types_with_one_letter_shorter_sibling']:5}    {wh.get('start',0)}/{wh.get('middle',0)}/{wh.get('end',0)}     {d.get('times_more_than_random')}")
