"""Round 4a: split the Voynich by section ($I illustration type) and Currier language ($L), same tests.
Usage: python -I round4_sections.py <ZL>"""
import sys, re, collections, pathlib
ZL = sys.argv[1]; HERE = pathlib.Path(__file__).parent
src = open(HERE / 'analyze.py', encoding='utf-8').read().split('cat = json.load')[0]
sys.argv = ['x', ZL, 'x', 'x', 'x']; exec(src)
r2 = open(HERE / 'round2.py', encoding='utf-8').read(); exec(r2[r2.index('def families'):r2.index('res = {}')])
NAMES = {'H': 'herbal', 'A': 'astronomical', 'B': 'biological/bath', 'C': 'cosmological', 'P': 'pharmaceutical', 'S': 'stars/recipes', 'Z': 'zodiac', 'T': 'text only'}
groups = collections.defaultdict(list); page = {}
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)>\s*<!(.*)>', line)
    if m: page = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); continue
    m = re.match(r'<(f\w+)\.[^>]*>\s*(.*)', line)
    if not m: continue
    t = re.sub(r'<[^>]*>', '', m.group(2)); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t).replace(',', '.')
    ws = [re.sub(r'[^a-z]', '', w) for w in t.split('.')]; ws = [w for w in ws if w]
    sec = NAMES.get(page.get('I', '?'), page.get('I', '?')); lang = 'Currier ' + page.get('L', '?')
    groups[f'section: {sec}'] += ws; groups[lang] += ws; groups[f'{lang} + {sec}'] += ws
print('group'.ljust(40), 'words  h2    len   top10  rep%  near%  sibling%  where(s/m/e)  dbl-x')
for k in sorted(groups, key=lambda k: (not k.startswith('Currier') or '+' in k, k)):
    w = groups[k]
    if len(w) < 3000: continue
    globals()['N'] = 3300
    s = stats(w); f = families(w); d = doubling(w); wh = f['where_the_extra_letter_sits']
    print(k.ljust(40), str(len(w)).ljust(6), f"{s['h2']:.2f}  {s['mean_len']:.2f}  {s['top10_share']:.3f}  {s['repeat_pct']:.2f}  {s['near_repeat_pct']:.2f}  {f['pct_types_with_one_letter_shorter_sibling']:5}    {wh.get('start',0)}/{wh.get('middle',0)}/{wh.get('end',0)}     {d.get('times_more_than_random')}")
