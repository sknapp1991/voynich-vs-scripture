"""Download the public texts used in this study into ./corpora (nothing here is redistributed in the repo).
Each source keeps its own license; see README. Run: python fetch_corpora.py"""
import json, pathlib, urllib.request, urllib.parse, time
OUT = pathlib.Path(__file__).parent / 'corpora'; RAW = OUT / 'raw'; RAW.mkdir(parents=True, exist_ok=True)
def get(url, dest):
    dest = pathlib.Path(dest)
    if dest.exists(): return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'voynich-vs-scripture research script'})
    dest.write_bytes(urllib.request.urlopen(req, timeout=60).read()); time.sleep(0.3)

# Voynich: Zandbergen-Landini transliteration ZL3b (IVTFF, EVA)
get('https://www.voynich.nu/data/ZL3b-n.txt', OUT / 'ZL3b-n.txt')
# eBible.org verse-per-line packages
for i in ['copbhc', 'copcnt', 'ces1613', 'engWycliffe', 'ydd', 'amh', 'heb',
          'hebwlc', 'latVUC', 'grc-tisch', 'eng-kjv', 'eng-web', 'arb-vd', 'deu1912']:
    try: get(f'https://ebible.org/Scriptures/{i}_vpl.zip', RAW / f'{i}_vpl.zip')
    except Exception as e: print('skip', i, e)
# Syriac Peshitta, ETCBC (MIT)
api = 'https://api.github.com/repos/ETCBC/peshitta/contents/plain/0.2'
for f in json.load(urllib.request.urlopen(api)):
    get(f['download_url'], RAW / 'peshitta' / f['name'])
# Targum Onkelos via Sefaria (Metsudah 2009, CC-BY-NC: research use, do not republish the text)
for b, n in (('Genesis', 50), ('Exodus', 40), ('Leviticus', 27), ('Numbers', 36), ('Deuteronomy', 34)):
    for c in range(1, n + 1):
        get(f'https://www.sefaria.org/api/v3/texts/Onkelos_{b}.{c}', RAW / 'onkelos' / f'{b}_{c}.json')
# Latin herbals and Pliny's plant books, la.wikisource (wikitext)
for t in ['De viribus herbarum', 'Hortulus'] + [f'Naturalis Historia/Liber {x}' for x in ('XX', 'XXI', 'XXII', 'XXIV', 'XXV', 'XXVI')]:
    q = urllib.parse.quote(t)
    get(f'https://la.wikisource.org/w/api.php?action=parse&page={q}&prop=wikitext&format=json&formatversion=2',
        RAW / 'latin-herbals' / (t.replace('/', '_').replace(' ', '_') + '.json'))
# Church Slavonic Elizabeth Bible 1757 (CrossWire SWORD module)
get('https://crosswire.org/ftpmirror/pub/sword/packages/rawzip/CSlElizabeth.zip', RAW / 'CSlElizabeth.zip')
# Akkadian: ORACC SAA 1 (Neo-Assyrian letters), CC BY-SA
get('https://oracc.museum.upenn.edu/json/saao-saa01.zip', RAW / 'oracc-saa01.zip')
print('done. Quran (tanzil.net), Pali (SuttaCentral) and Mishnah/Talmud (Sefaria) were read from the Verses Across app\'s copies; see README for their public sources.')
