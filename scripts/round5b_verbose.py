"""Round 5b: what closes the last gap (letters too unpredictable, words too short)? Try 'verbose' writing:
some letters written with two strokes/glyphs (like EVA ch, sh, ii), on top of vowel-less + loose spelling."""
import sys, pathlib, random
HERE = pathlib.Path(__file__).parent
src = open(HERE/'round5_controls.py', encoding='utf-8').read()
exec(src[:src.index("print('VOYNICH target")])
def verbose_map(seed, share):
    r = random.Random(seed); letters = 'bcdfghjklmnpqrstvwxzřščžěťďňů'; tails = 'hiey'
    return {c: (c + r.choice(tails)) if r.random() < share else c for c in letters}
print('VOYNICH target:', {k: vo[k] for k in KEYS})
for tn in ('Czech 1613', 'German 1912', 'Latin Vulgate', 'Middle English 1380s'):
    words = TEXTS_[tn][:N]
    for share in (0.0, 0.3, 0.5, 0.7):
        m = verbose_map(3, share)
        w2 = [''.join(m.get(c, c) for c in novowel(loose(w))) for w in words]
        s = measure(w2)
        print(tn.ljust(22), f'vowel-less+loose, verbose {int(share*100)}%'.ljust(34), f"dist {dist(s):5}  h2 {s['h2']:.2f}  len {s['mean_len']:.2f}  top10 {s['top10_share']:.3f}  near {s['near_repeat_pct']:.2f}  sib {s['sib']}  mid {s['mid']}")
