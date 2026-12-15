"""Round 8b: Skylar's shorthand idea at line ends. Scribes squeezed/abbreviated words at the end of a line.
If so, line-final words should more often look like a CUT-OFF version of a common word (a strict prefix of a word
that appears mid-line), and use their own endings. Compare line-final vs line-first vs mid-line words."""
import sys, re, collections, pathlib
HERE = pathlib.Path(__file__).parent
src = open(HERE/'round8_four_ideas.py', encoding='utf-8').read()
exec(src[:src.index("def chunk")])
mid = collections.Counter(w for l in vlines if len(l) >= 3 for w in l[1:-1])
common = {w for w, c in mid.items() if c >= 5}
prefixes = collections.Counter()
for w in common:
    for i in range(2, len(w)): prefixes[w[:i]] += 1
def cut_rate(ws):
    ws = [w for w in ws if len(w) >= 2]; return round(100*sum(1 for w in ws if w not in common and prefixes[w] > 0)/len(ws), 1)
first = [l[0] for l in vlines if len(l) >= 3]; last = [l[-1] for l in vlines if len(l) >= 3]; middle = [w for l in vlines if len(l) >= 3 for w in l[1:-1]]
print('share that look like a cut-off common word: first', cut_rate(first), '| middle', cut_rate(middle), '| last', cut_rate(last))
def ends(ws): c = collections.Counter(w[-1] for w in ws); n = len(ws); return {k: round(100*v/n) for k, v in c.most_common(6)}
def starts(ws): c = collections.Counter(w[0] for w in ws); n = len(ws); return {k: round(100*v/n) for k, v in c.most_common(6)}
print('last-letter of line-final words', ends(last)); print('last-letter of middle words    ', ends(middle))
print('first-letter of line-first words', starts(first)); print('first-letter of middle words    ', starts(middle))
print('distinct-word share: first', round(len(set(first))/len(first),2), 'middle', round(len(set(middle))/len(middle),2), 'last', round(len(set(last))/len(last),2))
