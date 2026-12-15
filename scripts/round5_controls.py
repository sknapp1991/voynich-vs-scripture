"""Round 5 (12-14): known-text controls for three ideas.
 A) vowel-less writing (abjad-style), B) loose phonetic spelling (Skylar's 'boneappleteeth'),
 C) medieval scribal shorthand (Skylar's 'YOLO'; -us -> 9, per/pro/con -> one sign, dropped m/n -> mark),
and combinations. Real texts: Latin Vulgate, Latin herbals, Czech 1613, Middle English, German 1912.
Score = distance to the Voynich across 6 measures (each scaled by the spread of all 20 real texts). Lower = closer.
Usage: python -I round5_controls.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, random, pathlib
ZL, TEXTS, RAWD = sys.argv[1:4]; HERE = pathlib.Path(__file__).parent
r3 = open(HERE / 'round3.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD, 'x']
exec(r3[:r3.index("C = {'VOYNICH'")])
rng = random.Random(7)
V = set('aeiouy')

def novowel(w):
    s = w[0] + ''.join(c for c in w[1:] if c not in V)
    return s or w
def loose(w):  # same word spelled differently each time, like an untrained writer
    s = w
    for a, b, p in (('ph', 'f', .5), ('c', 'k', .3), ('i', 'y', .3), ('y', 'i', .3), ('u', 'v', .3), ('v', 'u', .3), ('e', 'a', .1), ('ae', 'e', .6)):
        if a in s and rng.random() < p: s = s.replace(a, b, 1)
    if len(s) > 3 and rng.random() < .25:  # double or undouble a consonant
        i = rng.randrange(1, len(s) - 1)
        s = s[:i] + s[i] + s[i:] if s[i] not in V else s
    return s
def shorthand(w):
    s = w
    for a, b in (('con', 'C'), ('com', 'C'), ('per', 'P'), ('par', 'P'), ('pro', 'R'), ('prae', 'E'), ('quod', 'Q'), ('que', 'q')):
        if s.startswith(a): s = b + s[len(a):]
    for a, b in (('orum', '4'), ('arum', '4'), ('us', '9'), ('um', '~'), ('em', '~'), ('am', '~'), ('ur', '2'), ('is', '3'), ('ae', 'e')):
        if s.endswith(a) and len(s) > len(a) + 1: s = s[:-len(a)] + b; break
    s = re.sub(r'([aeiou])[mn](?=[bcdfgpqstv])', r'\1~', s)  # dropped nasal -> mark
    return s

TRANS = {'as written': lambda w: w, 'A vowel-less': novowel, 'B loose spelling': loose, 'C shorthand': shorthand,
         'A+B': lambda w: novowel(loose(w)), 'B+C': lambda w: loose(shorthand(w)), 'A+C': lambda w: novowel(shorthand(w)),
         'A+B+C': lambda w: novowel(loose(shorthand(w)))}
TEXTS_ = {'Latin Vulgate': va_words('bible', 'vulgate'),
          'Latin herbals (Macer+Walahfrid)': wikisource(['De_viribus_herbarum.json', 'Hortulus.json']),
          'Czech 1613': vpl('ces1613'), 'Middle English 1380s': vpl('engWycliffe'), 'German 1912': va_words('bible', 'luther1912')}
KEYS = ['h2', 'mean_len', 'top10_share', 'near_repeat_pct', 'sib', 'mid']
SPREAD = {'h2': 0.3, 'mean_len': 0.8, 'top10_share': 0.07, 'near_repeat_pct': 0.6, 'sib': 15, 'mid': 12}  # ~std across the 20 real texts
def measure(w):
    s = stats(w); f = families(w); s['sib'] = f['pct_types_with_one_letter_shorter_sibling']; s['mid'] = f['where_the_extra_letter_sits'].get('middle', 0)
    return s
vo = measure(voynich_words(ZL))
def dist(s): return round(sum(((s[k] - vo[k]) / SPREAD[k]) ** 2 for k in KEYS) ** .5, 2)
print('VOYNICH target:', {k: vo[k] for k in KEYS})
print('text'.ljust(32), 'version'.ljust(12), 'dist   h2    len   top10  near%  sib%  mid%')
best = []
for tn, words in TEXTS_.items():
    for vn, fn in TRANS.items():
        s = measure([fn(w) for w in words[:N]]); d = dist(s); best.append((d, tn, vn))
        print(tn.ljust(32), vn.ljust(12), f"{d:5}  {s['h2']:.2f}  {s['mean_len']:.2f}  {s['top10_share']:.3f}  {s['near_repeat_pct']:.2f}  {s['sib']:5}  {s['mid']}")
print('\nClosest 5:', sorted(best)[:5])
