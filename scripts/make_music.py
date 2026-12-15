"""Plan item 7: 'Listen to it'. Turn the opening of each text into a short piano-like melody with ONE rule for all scripts:
each text's letters are ranked by how common they are IN THAT TEXT; rank -> a note of the C major pentatonic scale climbing from
middle C (most common letter = lowest note). A space = a short breath; the first letter of each word also sounds an octave lower,
softly (a bass line). Same tempo, same length, same synthesis for every text. So the tune shows the text's letter PATTERNS, not its
sounds. The Voynich's predictable letters should come out loop-like.
Stdlib only (wave + math). Writes ../pages/listen/<name>.wav and ../pages/listen/tunes.json.
Usage: python -I make_music.py <ZL> <VA texts> <corpora/raw>"""
import sys, re, json, math, wave, struct, collections, pathlib, random
sys.stdout.reconfigure(encoding='utf-8')
HERE = pathlib.Path(__file__).parent; LISTEN = HERE.parent / 'pages' / 'listen'; LISTEN.mkdir(parents=True, exist_ok=True)
ZL, TEXTS, RAWD = sys.argv[1:4]
r3 = open(HERE / 'round3.py', encoding='utf-8').read()
sys.argv = ['x', ZL, TEXTS, RAWD, 'x']; __file__ = str(HERE / 'round3.py')
exec(r3[:r3.index("C = {'VOYNICH'")])
SR = 22050; STEP = 0.15; SECONDS = 24
PENTA = [0, 2, 4, 7, 9]
def freq(rank):  # rank 0 = middle C
    octave, deg = divmod(rank, 5); return 261.63 * 2 ** ((PENTA[deg] + 12 * octave) / 12)
def piano(f, dur, amp):
    n = int(SR * dur); out = []
    for i in range(n):
        t = i / SR; env = min(1, t / 0.008) * math.exp(-t * 3.2)
        out.append(amp * env * (math.sin(2 * math.pi * f * t) + .45 * math.sin(4 * math.pi * f * t) + .18 * math.sin(6 * math.pi * f * t) + .06 * math.sin(8 * math.pi * f * t)))
    return out
TEXTS_ = {'Voynich manuscript (f1r, EVA)': voynich_words(ZL), 'Hebrew Bible (Genesis, no vowel marks)': va_words('tanakh', 'mt'),
          'Arabic Quran (opening, marks stripped)': va_words('quran', 'tanzil'), 'Latin Vulgate (Genesis)': va_words('bible', 'vulgate'),
          'English KJV (Genesis)': va_words('bible', 'kjv')}
meta = []
for name, words in TEXTS_.items():
    rank = {c: i for i, (c, _) in enumerate(collections.Counter(''.join(words[:15000])).most_common())}
    events, t = [], 0.0  # (time, rank, is_word_start)
    for w in words:
        for j, c in enumerate(w):
            events.append((t, rank[c], j == 0)); t += STEP
        t += STEP * 0.6
        if t > SECONDS - 1.5: break
    buf = [0.0] * int(SR * SECONDS)
    for (t0, rk, ws) in events:
        notes = [(freq(min(rk, 14)), 0.26)] + ([(freq(min(rk, 14)) / 2, 0.16)] if ws else [])
        for f, a in notes:
            seg = piano(f, 1.4, a); s = int(t0 * SR)
            for i, v in enumerate(seg):
                if s + i < len(buf): buf[s + i] += v
    # small room: two feedback echoes
    for d, g in ((int(SR * .11), .22), (int(SR * .23), .14)):
        for i in range(d, len(buf)): buf[i] += g * buf[i - d]
    peak = max(abs(x) for x in buf) or 1
    fade = int(SR * 1.2)
    for i in range(fade): buf[-1 - i] *= i / fade
    slug = re.sub(r'[^a-z]+', '-', name.lower().split('(')[0]).strip('-')
    with wave.open(str(LISTEN / f'{slug}.wav'), 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(b''.join(struct.pack('<h', int(32000 * 0.9 * x / peak)) for x in buf))
    seq = [rk for _, rk, _ in events]
    # loop-likeness: share of 4-note patterns that already occurred earlier in this clip
    grams = [tuple(seq[i:i + 4]) for i in range(len(seq) - 3)]; seen = set(); rep = 0
    for g in grams: rep += g in seen; seen.add(g)
    long = [rank[c] for c in ''.join(words)[:3000]]; lg = [tuple(long[i:i + 4]) for i in range(len(long) - 3)]; ls = set(); lr = 0
    for g in lg: lr += g in ls; ls.add(g)
    meta.append(dict(name=name, file=f'{slug}.wav', notes=len(seq), repeat4=round(100 * rep / max(1, len(grams))), repeat4_3000=round(100 * lr / len(lg)),
                     seq=seq[:160], times=[round(t0, 3) for t0, _, _ in events][:160], starts=[ws for _, _, ws in events][:160], words=[w for w in words[:60]][:40]))
    print(name, len(seq), 'notes, repeated 4-note patterns', meta[-1]['repeat4'], '% in clip,', meta[-1]['repeat4_3000'], '% over 3000 letters', flush=True)
json.dump(meta, open(LISTEN / 'tunes.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
