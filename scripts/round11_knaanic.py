"""Round 11: a historical blend. Jews of medieval Bohemia wrote Czech words in Hebrew letters ('Knaanic', Judeo-Czech):
consonants written, vowels mostly left out, some vowels shown with vav/yod (like o/u -> v, i/y -> j), a silent aleph
for a starting vowel. Simulate that spelling on real texts and score distance to the Voynich (same 6 measures as round 5).
Crude simulation, not real Knaanic (no long Knaanic text survives that we have)."""
import sys, pathlib
HERE = pathlib.Path(__file__).parent
src = open(HERE/'round5_controls.py', encoding='utf-8').read()
exec(src[:src.index("print('VOYNICH target")])
import unicodedata
def hebrew_style(w):
    out = []
    for i, c in enumerate(w):
        if c in 'aeiouy':
            if i == 0: out.append('A')            # aleph carrying a starting vowel
            elif c in 'ou': out.append('v')       # vav as o/u
            elif c in 'iy': out.append('j')       # yod as i
            # a, e dropped
        else: out.append(c)
    return ''.join(out) or w
print('VOYNICH target:', {k: vo[k] for k in KEYS})
for tn, words in TEXTS_.items():
    for vn, fn in (('as written', lambda w: w), ('vowel-less', novowel), ('Hebrew-style (Knaanic-like)', hebrew_style),
                   ('Hebrew-style + loose', lambda w: hebrew_style(loose(w)))):
        s = measure([fn(w) for w in words[:N]])
        print(tn.ljust(32), vn.ljust(30), f"dist {dist(s):5}  h2 {s['h2']:.2f}  len {s['mean_len']:.2f}  top10 {s['top10_share']:.3f}  near {s['near_repeat_pct']:.2f}  sib {s['sib']}  mid {s['mid']}")
