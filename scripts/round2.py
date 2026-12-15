"""Round 2 (Skylar's two ideas, 12-14):
A) Semitic-style word families: do small changes (one letter) make families of words, and WHERE in the word
   does the change sit (start / middle / end)? Hebrew tested twice: with vowel marks (jots and tittles) and without.
B) Doubling as emphasis ("verily verily"): are doubled words a few special words (emphasis) or spread across
   ordinary common words in proportion to how common they are (mechanical)?
Read-only on VA. Usage: python -I round2.py <ZL> <texts dir> <out.json>"""
import sys, json, re, collections, unicodedata, pathlib
src = open(pathlib.Path(__file__).with_name('analyze.py'), encoding='utf-8').read().split('cat = json.load')[0]
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], 'x', sys.argv[3]]
exec(src)  # gives voynich_words, va_words, N, TEXTS, ZL, OUT

def va_words_marks(work, version):  # keep vowel points / combining marks
    d = pathlib.Path(TEXTS) / work / version; words = []
    for f in sorted(d.rglob('*.json'), key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', str(p))]):
        j = json.load(open(f, encoding='utf-8'))
        for v in j.get('verses', []):
            t = unicodedata.normalize('NFC', v.get('t', ''))
            t = re.sub(r'[֑-ֽ֯׀׃׆]', '', t)  # drop cantillation + punctuation marks, keep vowels
            words += [w for w in re.findall(r'[\wְ-ׇ]+', t) if not w.isdigit()]
        if len(words) > N * 2: break
    return words

def families(words):
    w = words[:N]; vocab = collections.Counter(w); types = list(vocab)
    S = set(types); pos = collections.Counter(); with_nb = 0; nbs = 0
    for t in types:
        found = 0
        for i in range(len(t)):  # one-letter deletions/substitutions via wildcard keys is heavy; use deletion neighbors
            d = t[:i] + t[i+1:]
            if d in S and d != t:
                found += 1; rel = i / max(1, len(t)-1)
                pos['start' if rel < .25 else 'end' if rel > .75 else 'middle'] += 1
        if found: with_nb += 1; nbs += found
    tot = sum(pos.values()) or 1
    return dict(types=len(types), pct_types_with_one_letter_shorter_sibling=round(100*with_nb/len(types), 1),
                where_the_extra_letter_sits={k: round(100*v/tot) for k, v in pos.items()})

def doubling(words):
    w = words[:N]; c = collections.Counter(w)
    dbl = collections.Counter(a for a, b in zip(w, w[1:]) if a == b)
    n = sum(dbl.values())
    if not n: return dict(doubles=0)
    top5 = sum(v for _, v in dbl.most_common(5))
    # expected doubles if order were random: sum p^2 * (N-1)
    exp = sum((v/len(w))**2 for v in c.values()) * (len(w)-1)
    return dict(doubles=n, distinct_doubled_words=len(dbl), top5_share_pct=round(100*top5/n),
                times_more_than_random=round(n/exp, 1), top=[f"{k} x{v}" for k, v in dbl.most_common(8)])

res = {}
corp = {'VOYNICH': voynich_words(ZL),
        'Hebrew MT, no vowel marks': va_words('tanakh', 'mt'),
        'Hebrew MT, WITH vowel marks': va_words_marks('tanakh', 'mt'),
        'Arabic Quran (marks stripped)': va_words('quran', 'tanzil'),
        'Latin Vulgate': va_words('bible', 'vulgate'),
        'Greek NT (Tischendorf)': va_words('bible', 'tisch'),
        'English KJV': va_words('bible', 'kjv')}
for k, w in corp.items():
    res[k] = dict(families=families(w), doubling=doubling(w))
json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for k, r in res.items():
    f, d = r['families'], r['doubling']
    print(k.ljust(30), 'sibling%', f['pct_types_with_one_letter_shorter_sibling'], 'where', f['where_the_extra_letter_sits'],
          '| doubles', d.get('doubles'), 'distinct', d.get('distinct_doubled_words'), 'top5%', d.get('top5_share_pct'),
          'xRandom', d.get('times_more_than_random'))
    print('   top doubled:', ', '.join(d.get('top', [])).encode('ascii', 'backslashreplace').decode()[:160])
