"""Round 7: direct test of Timm & Schinner's self-citation idea. If a scribe makes new words by copying a recent word
and changing one letter, then for each word, its closest one-letter variant should appear NEARBY earlier in the text
(much closer than chance). Measure: median distance (in words) back to the most recent earlier one-letter variant,
real order vs shuffled order. Ratio < 1 = variants cluster near each other."""
import sys, pathlib, random, statistics
HERE = pathlib.Path(__file__).parent
r3 = open(HERE/'round3.py', encoding='utf-8').read()
ZL, TEXTS, RAWD = sys.argv[1:4]; sys.argv = ['x', ZL, TEXTS, RAWD, 'x']
exec(r3[:r3.index("C = {'VOYNICH'")])
def variants(w):
    out = set()
    for i in range(len(w)):
        out.add(w[:i] + w[i+1:])                       # deletion
    for i in range(len(w)+1): out.add(w[:i] + '*' + w[i:])  # insertion key
    for i in range(len(w)): out.add(w[:i] + '?' + w[i+1:])  # substitution key
    return out
def keys(w):  # keys under which w is findable as a one-letter variant
    ks = {w}
    for i in range(len(w)): ks.add(w[:i] + '?' + w[i+1:]); ks.add(w[:i] + '*' + w[i+1:])
    return ks
def med_dist(words):
    last = {}; ds = []
    for pos, w in enumerate(words):
        best = None
        for k in variants(w) | {w[:i] + '*' + w[i:] for i in range(len(w)+1)}:
            p = last.get(k)
            if p is not None and (best is None or p > best): best = p
        if best is not None: ds.append(pos - best)
        for k in keys(w) | {w[:i] + w[i+1:] for i in range(len(w))}:
            pass
        # register w under keys a later word would look up
        for i in range(len(w)):
            last[w[:i] + '?' + w[i+1:]] = pos; last[w[:i] + w[i+1:]] = pos
        for i in range(len(w)+1): last[w[:i] + '*' + w[i:]] = pos
    return statistics.median(ds) if ds else None, len(ds)/len(words)
def run(w):
    w = [x for x in w[:N] if len(x) > 2]; s = w[:]; random.Random(11).shuffle(s)
    (mr, fr), (ms, fs) = med_dist(w), med_dist(s)
    return mr, ms, round(mr/ms, 2)
C = {'VOYNICH': voynich_words(ZL), 'Hebrew (VA)': va_words('tanakh', 'mt'), 'Syriac': peshitta(), 'Talmud (VA)': va_words('talmud', 'talmud-he'),
     'Arabic Quran (VA)': va_words('quran', 'tanzil'), 'Latin Vulgate (VA)': va_words('bible', 'vulgate'), 'Latin herbals': wikisource(['De_viribus_herbarum.json', 'Hortulus.json']),
     'Czech 1613': vpl('ces1613'), 'Middle English': vpl('engWycliffe'), 'English KJV (VA)': va_words('bible', 'kjv'), 'Greek NT (VA)': va_words('bible', 'tisch')}
print('text'.ljust(20), 'median words back to nearest earlier 1-letter variant: real | shuffled | ratio')
for k, w in C.items():
    mr, ms, r = run(w); print(k.ljust(20), mr, '|', ms, '|', r)
