"""Round 18 (plan item 9): does o- in the zodiac labels behave like an ARTICLE (Arabic al-)?
Read first: Alex 2026-11-18-carte-sept-etoiles (no single key reads al-Thurayya / al-Dabaran on the f68r3 seven-star labels, with or
without the article). Not redone. Here a script-free test of 'detachable prefix':
 an article can be taken off and the rest is still a word of the language. So for each word-start S, measure
 DETACH(S) = share of distinct words starting with S whose remainder (S removed) is also a word in the text.
 An article should detach far more often than other starts of the same length. Control: Arabic Quran, S = 'ال' vs other 2-letter starts;
 Latin Vulgate prefix 'in'/'con' vs others (real prefixes but not articles). Voynich: S = 'o' vs other 1-glyph starts, plus 'qo'.
Also: o- rate in zodiac labels vs labels elsewhere vs line-first and mid-line paragraph words; al- rate in Arabic star names.
Usage: python -I round18_article.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, collections, pathlib, io, contextlib
sys.stdout.reconfigure(encoding='utf-8')
HERE = pathlib.Path(__file__).parent
ZL, TEXTS, RAWD = sys.argv[1:4]
r3 = open(HERE / 'round3.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD, 'x']; __file__ = str(HERE / 'round3.py')
exec(r3[:r3.index("C = {'VOYNICH'")])
sys.argv = ['x', ZL]
r10 = open(HERE / 'round10_zodiac.py', encoding='utf-8').read()
with contextlib.redirect_stdout(io.StringIO()): exec(r10[:r10.index('def overlap')])
zl = [w for v in pages.values() for w in v]
r8 = open(HERE / 'round8_four_ideas.py', encoding='utf-8').read()
exec(r8[r8.index('def clean'):r8.index('vlines =')])
vlines = [l for p in pages.values() for l in p]
para = [w for l in vlines for w in l]

def detach_table(words, starts):
    V = collections.Counter(words); T = [t for t in V if V[t] >= 2]; S = set(T)
    out = {}
    for s in starts:
        ws = [t for t in T if t.startswith(s) and len(t) > len(s) + 1]
        if len(ws) >= 25: out[s] = (round(100 * sum(1 for t in ws if t[len(s):] in S) / len(ws)), len(ws))
    return out
def show(name, tab, mark):
    others = [v[0] for k, v in tab.items() if k not in mark]
    print(f'{name}:  ' + '  '.join(f'{k}:{v[0]}%' for k, v in sorted(tab.items(), key=lambda x: -x[1][0])[:14]))
    for m in mark:
        if m in tab:
            rank = 1 + sum(1 for o in others if o > tab[m][0])
            print(f'   -> {m!r}: {tab[m][0]}% (n={tab[m][1]}), rank {rank} of {len(others) + 1}; median of other starts {sorted(others)[len(others) // 2]}%')
quran = va_words('quran', 'tanzil')
q2 = collections.Counter(t[:2] for t in set(quran) if len(t) > 3)
show('ARABIC Quran, 2-letter starts', detach_table(quran, [s for s, _ in q2.most_common(30)]), ['ٱل', 'ال'])
vul = va_words('bible', 'vulgate')
v2 = collections.Counter(t[:2] for t in set(vul) if len(t) > 3); v3 = collections.Counter(t[:3] for t in set(vul) if len(t) > 4)
show('LATIN Vulgate, 2-letter starts', detach_table(vul, [s for s, _ in v2.most_common(30)]), ['in', 'ad', 're'])
show('LATIN Vulgate, 3-letter starts', detach_table(vul, [s for s, _ in v3.most_common(30)]), ['con', 'per', 'pro'])
v1 = collections.Counter(t[:1] for t in set(para) if len(t) > 2); vv2 = collections.Counter(t[:2] for t in set(para) if len(t) > 3)
show('VOYNICH paragraphs, 1-glyph starts', detach_table(para, [s for s, _ in v1.most_common(20)]), ['o', 'q'])
show('VOYNICH paragraphs, 2-glyph starts', detach_table(para, [s for s, _ in vv2.most_common(30)]), ['qo', 'ot', 'ok'])
print('\no- rate: zodiac labels {:.0f}% | other labels {:.0f}% | paragraph line-first {:.0f}% | paragraph mid-line {:.0f}%'.format(
    100 * sum(w.startswith('o') for w in zl) / len(zl), 100 * sum(w.startswith('o') for w in other_labels) / len(other_labels),
    100 * sum(l[0].startswith('o') for l in vlines) / len(vlines), 100 * sum(w.startswith('o') for l in vlines for w in l[1:-1]) / sum(max(0, len(l) - 2) for l in vlines)))
print('al- rate: Quran words {:.0f}%'.format(100 * sum(w.startswith(('ال', 'ٱل')) for w in quran) / len(quran)))
