"""Round 6 (Skylar's 'love' idea -> context-shaped words): does the END of one word predict the START of the next?
Score = how much knowing the last letter of word i cuts uncertainty about the first letter of word i+1 (%),
minus the same with word order shuffled (so it's only the real neighbor effect). 15k words each."""
import sys, pathlib, math, random, collections
HERE = pathlib.Path(__file__).parent
r3 = open(HERE/'round3.py', encoding='utf-8').read()
ZL, TEXTS, RAWD = sys.argv[1:4]; sys.argv = ['x', ZL, TEXTS, RAWD, 'x']
exec(r3[:r3.index("C = {'VOYNICH'")])
def H(c): n = sum(c.values()); return -sum(v/n*math.log2(v/n) for v in c.values())
def link(w):
    pairs = [(a[-1], b[0]) for a, b in zip(w, w[1:])]
    first = collections.Counter(b for _, b in pairs); joint = collections.Counter(pairs); last = collections.Counter(a for a, _ in pairs)
    mi = H(first) + H(last) - H(joint); return 100 * mi / H(first)
def score(w):
    w = w[:N]; s = w[:]; random.Random(5).shuffle(s); return round(link(w) - link(s), 1)
C = {'VOYNICH': voynich_words(ZL), 'Hebrew (VA)': va_words('tanakh', 'mt'), 'Syriac': peshitta(), 'Aramaic Onkelos': onkelos(),
     'Talmud (VA)': va_words('talmud', 'talmud-he'), 'Arabic Quran (VA)': va_words('quran', 'tanzil'), 'Latin Vulgate (VA)': va_words('bible', 'vulgate'),
     'Latin herbals': wikisource(['De_viribus_herbarum.json', 'Hortulus.json']), 'Greek NT (VA)': va_words('bible', 'tisch'),
     'Czech 1613': vpl('ces1613'), 'Middle English': vpl('engWycliffe'), 'English KJV (VA)': va_words('bible', 'kjv'), 'Coptic': vpl('copbhc')}
for k, w in C.items(): print(k.ljust(22), 'neighbor link (% beyond shuffled):', score(w))
