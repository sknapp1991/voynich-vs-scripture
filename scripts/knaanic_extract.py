"""Study 12a: pull the Old Czech (Knaanic) gloss entries out of Uličná's Charles University thesis (2015, open access,
dspace.cuni.cz handle 20.500.11956/72915), section 6 (glosses read from the MANUSCRIPTS of Arugat ha-bosem,
Mahzor of Nuremberg and Or Zarua, 13th c.). Entry header shape: "<czech headword(s)> <hebrew spelling(s)> <meaning>. <ms>".
Usage: python -I knaanic_extract.py <thesis_u8.txt> <out.json>"""
import sys, re, json
src, out = sys.argv[1:3]
t = open(src, encoding='utf-8').read()
pages = t.split('=====PAGE ')
WORK = [(58, 94, 'Arugat ha-bosem (Avraham ben Azriel, Bohemia, c. 1234)'),
        (94, 101, 'Mahzor of Nuremberg commentary (13th c.)'),
        (101, 156, 'Or Zarua (Yitzhak ben Moshe of Vienna, 13th c.)')]
HEB = r'[֐-׿יִ-ﭏ]'
CZ = r'[a-záčďéěíňóřšťúůýžäöüǒ]'
SRC = re.compile(r'(Vatikán|Frankfurt|Amsterdam|London|Maḥzor|Oxford|Parma|Cincinnati|Petrohrad|Mnichov|Paříž|Hamburk|ed\. )')
head = re.compile(rf'^((?:{CZ}+(?:/{CZ}+)?)(?:,\s*{CZ}+)*)\s+((?:{HEB}|[\s,\[\]\'"״׳])+?)\s+(.*)$')
entries = []
GRAM = re.compile(r'^(pl|du|sg|gen|nom|acc|dat|ind|pres|inf|imp|ipf|aor|part|adj|adv|1|2|3)\.?$', re.I)
for a, b, work in WORK:
    lines = [x.strip() for x in '\n'.join(pages[a:b]).split('\n')]
    for i, l in enumerate(lines):
        if not re.match(rf'^{CZ}', l): continue
        fh = re.search(HEB, l)
        if not fh or fh.start() > 90: continue
        ctx = l + ' ' + ' '.join(lines[i+1:i+3])
        if not re.search(r'fol\. \d', ctx[:260]) or not SRC.search(ctx[:260]): continue
        pre = l[:fh.start()]
        rest = l[fh.start():]
        # hebrew run: hebrew letters/points, spaces, commas, brackets until a latin letter appears
        mh = re.match(rf'((?:{HEB}|[\s,\[\]\'"\u05f3\u05f4])+)', rest)
        heb = mh.group(1); meaning = rest[len(heb):].split('. ')[0][:60]
        pre = re.split(r'(Vatikán|Frankfurt|Amsterdam|London|Maḥzor|Oxford|ed\.|fol\.|norimberský|\)|;)', pre)[0]
        if re.search(r'(překládající|nazývá|rašiho|které|harkavy|kupfer|urbach)', pre.lower()): continue
        cz = [w for w in re.findall(rf'{CZ}+(?:/{CZ}+)?', pre.lower()) if not GRAM.match(w)]
        if not cz or len(cz) > 5 or len(pre) > 70: continue
        hforms = [x.strip() for x in re.split(r'[,\s\[\]]+', heb) if re.search('[\u05d0-\u05ea]', x)]
        entries.append(dict(czech=cz, hebrew=hforms, meaning=meaning.strip(), work=work, century='13th',
                            source='Ulicna 2015 thesis (Charles Univ.), read from manuscripts'))
# dedupe same headword+work
seen, uniq = set(), []
for e in entries:
    k = (e['czech'][0], e['work'][:5])
    if k in seen: continue
    seen.add(k); uniq.append(e)
json.dump(uniq, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(entries), 'header lines ->', len(uniq), 'entries')
