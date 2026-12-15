"""Round 16b: is the bath section's -ain excess (round 16) just Currier language B? k-distribution of [prefix]a+i*k+n by
Currier language ($L in ZL page headers) x section ($I). Usage: python -I round16b_currier.py <ZL>"""
import sys, re, collections
ZL = sys.argv[1]; hdr = {}; c = collections.defaultdict(collections.Counter)
VF = re.compile(r'^(.*?)a(i{0,4})n$')
for line in open(ZL, encoding='utf-8', errors='replace'):
    m = re.match(r'<(f\w+)>\s*<!(.*)>', line)
    if m: hdr[m.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', m.group(2))); continue
    m = re.match(r'<(f\w+)\.(\d+),.P\w*>\s*(.*)', line)
    if not m: continue
    h = hdr.get(m.group(1), {}); t = re.sub(r'<[^>]*>|\{[^}]*\}', '', m.group(3)); t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    for w in (re.sub(r'[^a-z]', '', x) for x in t.replace(',', '.').split('.')):
        r = VF.match(w)
        if r: c[(h.get('L', '?'), h.get('I', '?'))][len(r.group(2))] += 1
S = {'H': 'herbal', 'B': 'bath', 'S': 'stars', 'P': 'pharma', 'T': 'text', 'C': 'cosmo', 'A': 'astro', 'Z': 'zodiac'}
print('Currier lang | section | n | share of -ain (k=1) among k=1+2')
for (L, I), v in sorted(c.items()):
    n = v[1] + v[2]
    if n >= 40: print(f'  {L}  {S.get(I, I):8} {n:5}  ain {100 * v[1] / n:4.0f}%')
