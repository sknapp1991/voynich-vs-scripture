"""Round 3 (12-14): all corpora, same tests, 15,000-word samples (the medieval Latin herbals are ~17k words).
New downloads live in ../corpora/raw (Coptic, Czech 1613, Middle English Wycliffe from eBible; Syriac Peshitta ETCBC (MIT);
Targum Onkelos via Sefaria (CC-BY-NC, research only); Latin herbals from la.wikisource; Church Slavonic 1757 from CrossWire).
VA texts read-only. Usage: python -I round3.py <ZL> <VA texts dir> <corpora/raw dir> <out.json>"""
import sys, json, re, math, random, unicodedata, collections, pathlib, zipfile, zlib, struct
ZL, TEXTS, RAW, OUT = sys.argv[1:5]
HERE = pathlib.Path(__file__).parent
src = open(HERE / 'analyze.py', encoding='utf-8').read().split('cat = json.load')[0]
sys.argv = ['x', ZL, TEXTS, 'x', OUT]; exec(src)
r2 = open(HERE / 'round2.py', encoding='utf-8').read()
exec(r2[r2.index('def families'):r2.index('res = {}')])
N = 15000
RAW = pathlib.Path(RAW)

def toks(text): return [w for w in re.findall(r'\w+', norm(text)) if not w.isdigit()]

def vpl(name):  # eBible verse-per-line: "GEN 1:1 text"
    z = zipfile.ZipFile(RAW / f'{name}_vpl.zip'); t = z.read(f'{name}_vpl.txt').decode('utf-8', 'replace')
    return toks(re.sub(r'^\S+ \d+:\d+\s*', '', t, flags=re.M))

def peshitta():
    out = []
    order = ['Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy']
    files = [RAW/'peshitta'/f'{b}.txt' for b in order] + sorted(p for p in (RAW/'peshitta').glob('*.txt') if p.stem not in order and p.name != 'urls.txt')
    for f in files: out += toks(re.sub(r'(?m)^(Chapter \d+|\d+)\s*', ' ', f.read_text(encoding='utf-8')))
    return out

def onkelos():
    out = []
    for b, n in (('Genesis', 50), ('Exodus', 40), ('Leviticus', 27), ('Numbers', 36), ('Deuteronomy', 34)):
        for i in range(1, n+1):
            d = json.load(open(RAW/'onkelos'/f'{b}_{i}.json', encoding='utf-8'))
            for v in d['versions'][0]['text']: out += toks(re.sub(r'<[^>]+>', ' ', v))
    return out

def wikisource(files):
    out = []
    for f in files:
        w = json.load(open(RAW/'latin-herbals'/f, encoding='utf-8'))['parse']['wikitext']
        w = re.sub(r'\{\{[^{}]*\}\}', ' ', w); w = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', w)
        w = re.sub(r'<[^>]+>|\'\'+|==+[^=]*==+', ' ', w)
        out += toks(w)
    return out

def sword_ztext(zipname):  # CrossWire zText: .bzs index (offset,size,usize) -> zlib blocks in .bzz
    z = zipfile.ZipFile(RAW / zipname); out = []
    base = [n for n in z.namelist() if n.endswith('ot.bzs')][0][:-6]
    for t in ('ot', 'nt'):
        idx = z.read(base + t + '.bzs'); data = z.read(base + t + '.bzz')
        for k in range(0, len(idx), 12):
            off, size, _ = struct.unpack('<III', idx[k:k+12])
            try: txt = zlib.decompress(data[off:off+size]).decode('utf-8', 'replace')
            except Exception: continue
            out += toks(re.sub(r'<[^>]+>', ' ', txt))
    return out

C = {'VOYNICH': voynich_words(ZL)}
C['Syriac | Peshitta (OT first)'] = peshitta()
C['Aramaic | Targum Onkelos (Torah)'] = onkelos()
C['Aramaic+Hebrew | Talmud (VA)'] = va_words('talmud', 'talmud-he')
C['Hebrew | Masoretic, no marks (VA)'] = va_words('tanakh', 'mt')
C['Hebrew | Mishnah (VA)'] = va_words('mishnah', 'mishnah-he')
C['Arabic | Quran (VA)'] = va_words('quran', 'tanzil')
C["Ge'ez | Meqabyan (VA)"] = va_words('meqabyan', 'geez-meq')
C["Ge'ez | Sinodos (VA)"] = va_words('sinodos', 'geez-sin')
C['Coptic | Bohairic NT'] = vpl('copbhc')
C['Coptic | NT (copcnt)'] = vpl('copcnt')
C['Latin | Vulgate (VA)'] = va_words('bible', 'vulgate')
C['Latin | medieval herbals (Macer, Walahfrid)'] = wikisource(['De_viribus_herbarum.json', 'Hortulus.json'])
C['Latin | Pliny plant books (NH 20-26)'] = wikisource([f for f in sorted(p.name for p in (RAW/'latin-herbals').glob('Naturalis*'))])
C['Czech | Kralice 1613'] = vpl('ces1613')
C['Middle English | Wycliffe'] = vpl('engWycliffe')
C['Church Slavonic | Elizabeth 1757'] = sword_ztext('CSlElizabeth.zip')
C['Sanskrit | Gita (VA)'] = va_words('gita', 'sanskrit')
C['Pali | Tipitaka (VA)'] = va_words('tipitaka', 'sc-pli')
C['Greek | Tischendorf NT (VA)'] = va_words('bible', 'tisch')
C['English | KJV (VA)'] = va_words('bible', 'kjv')

res = {}
for k, w in C.items():
    if len(w) < N: res[k] = dict(skipped=f'only {len(w)} words'); continue
    s = stats(w); s.update(families(w)); s['doubles_x_random'] = doubling(w).get('times_more_than_random')
    res[k] = s
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('corpus'.ljust(44), 'h2    len   top10  rep%  near%  sibling%  where(start/mid/end)  dbl-vs-random')
for k, s in res.items():
    if 'skipped' in s: print(k.ljust(44), s['skipped']); continue
    wh = s['where_the_extra_letter_sits']
    print(k.ljust(44), f"{s['h2']:.2f}  {s['mean_len']:.2f}  {s['top10_share']:.3f}  {s['repeat_pct']:.2f}  {s['near_repeat_pct']:.2f}  {s['pct_types_with_one_letter_shorter_sibling']:5}     {wh.get('start',0)}/{wh.get('middle',0)}/{wh.get('end',0)}            {s['doubles_x_random']}")
