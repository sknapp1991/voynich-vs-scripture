# Voynich vs Verses Across (12-14, Zora with Skylar)

Question: does the Voynich text behave like scripture in any language Verses Across has?
Data: Voynich = ZL3b-n (Zandbergen, voynich.nu; same file Alex Bouchard's repo uses; third-party, local only, credit kept).
VA = read-only from Verses Across's local copies (1-3 versions per language; Chinese skipped; Gurmukhi tokenizing broke, ignore).
Same size for all: first 30,000 words. Run: python -I analyze.py <ZL> <texts> <catalog> <out>.

## Results (h2 = how unpredictable the next letter is; lower = more predictable)
- Voynich h2 2.19 (2.41 with EVA multi-letter glyphs ch/sh/cth/iin merged). All 20 scripture texts in 10 scripts: 3.09-3.63; Pali Tipitaka lowest at 2.81.
- Same word twice in a row: Voynich 0.81%; scripture 0.01-0.29%. Shuffled Voynich still 0.33%, so part is vocabulary, part is order.
- Neighbors one letter apart: Voynich 3.7% (4.8% merged) vs shuffled 1.6% vs scripture 0.3-1.7%. Similar words cluster next to each other.
- Top-10 words share: Voynich 12.6% = closest to Hebrew (13.3-14.4%) and Arabic (12.3%). European Bibles 21-33% (they have "and/the/of"; Semitic texts glue those onto words).
## Read
Letter-wise, it is not ordinary alphabetic writing of any of these 10 languages. Word-wise, its frequency profile looks Semitic-like (no small stand-alone function words). Neighbor-similarity is unlike any natural text tested.
Not new science: low h2 is known (Bennett 1976 etc). New-ish: one consistent run against the same scripture in 10 scripts.
Caveats: transcription conventions change h2; diacritics stripped; 30k-word samples; one or two versions per language.

## Round 2 (Skylar's ideas: Semitic root-and-marks; "verily verily" doubling) - round2.py, round2.json
- Word families (share of distinct words that have a sibling one letter shorter): Voynich 71% | Hebrew WITHOUT vowel marks 68% | Arabic Quran stripped 42% | Latin 19% | KJV 20% | Greek 16% | Hebrew WITH vowel marks 4%.
  Taking the marks off Hebrew collapses words into families; the Voynich already looks like that, at longer word length (5.0 vs 3.9).
  Where the extra letter sits: Voynich start 32 / middle 43 / end 25 (spread, middle-heavy); Hebrew-no-marks 43/34/24; Arabic 48/28/23; Latin & Greek end-heavy (suffix languages 59-67% end).
- Doubling, whole texts: scripture doubles LESS than random chance (0.02-0.11x) and the doubles are emphasis words: KJV "verily" x25, Greek "amen" x25, Latin "amen" x27, "heu" (alas) x16, "domine" (Lord, Lord) x11.
  Voynich doubles 2.5x MORE than random (78.8 per 10k words vs 1.8-8.9), across 97 different words, tracking common words (top-20 words = 19% of text, 47% of doubles). Not emphasis-style.
Caveat: deletion-sibling test favors short words and small alphabets; Hebrew-with-marks number partly reflects marks making forms unique.

## Round 3 - all languages, 15,000-word samples (round3.py, round3.json)
Downloads (research only, in ../corpora/raw, ~17 MB): eBible VPL zips (Coptic copbhc + copcnt, Czech Kralice 1613, Middle English Wycliffe; public domain),
Syriac Peshitta plain text (ETCBC/peshitta, MIT), Targum Onkelos via Sefaria API (Metsudah 2009, CC-BY-NC: research only, never republish text),
Latin herbals from la.wikisource (Macer Floridus De viribus herbarum, Walahfrid Hortulus, Pliny NH 20-26), Church Slavonic Elizabeth 1757 (CrossWire SWORD module).
- h2: Voynich 2.25; all 19 others 2.76 (Pali) to 4.02 (Ge'ez). Still alone.
- Word families: Voynich 68% | Semitic group 54-59% (Syriac, Onkelos, Talmud, Hebrew, Mishnah) | Arabic 37 | Ge'ez 31 | Coptic 25-32 | Slavic/Czech/MidEng 27-29 | Latin incl. herbals 17-18 | Greek 16 | Pali 12.
- Where the change sits: Semitic texts START-heavy (45-50%, prefixes); Latin/Greek/Slavic/Czech END-heavy (56-69%); Voynich MIDDLE-heavy (42%), closest to Hebrew WITH vowel marks (round 2: 24/51/25).
- Doubling vs random: Voynich 2.3x; Talmud 1.6x (only natural text above chance); Syriac 1.0; everything else below chance. Near-repeats: Voynich 4.4%, Talmud 2.8%, rest <=1.1%.
- Latin herbals (the Voynich's own genre/era): no doubles at all, end-heavy, 17% families. Word-level, the Voynich looks nothing like Latin herbals.
Read: family density is Semitic-like (even denser); change position looks like Semitic WITH its vowels written in; Talmud (Aramaic, formulaic) is the nearest natural neighbor on repetition. Letter predictability (h2) still matches nothing.
Hypothesis worth a proper test (speculative): a Semitic-type root system written with vowel-ish glyphs inside the word. Needs Alex's known-text-control approach before claiming anything.
- Follow-up test (Skylar's idea, made concrete): Hebrew with vowel points SPELLED OUT as letters -> h2 3.34, words 7.7 long, families 5%, start-heavy 57/19/24, no doubling. Does NOT reproduce the Voynich. The "middle-heavy like Hebrew-with-marks" link from round 2 was weak (that test deleted single marks) - retract it. Semitic-like family density stands; "Semitic with vowels written in" does not.

## Round 4 (round4_sections.py, round4_semitic_blends.py). New sources: eBible ydd, amh (copyrighted, redistributable; numbers only), heb (PD);
## ORACC saao/saa01 Neo-Assyrian letters (CC BY-SA, 'norm' forms); Maltese Wikipedia extracts (CC BY-SA). In ../corpora/raw.
- Sections at equal size (3,300 words): bath/biological section is the most formulaic (h2 1.81, top-10 words 23%, doubles 1.2%). Currier A vs B identical at equal size (h2 2.12 vs 2.13).
- Semitic WITH vowels written (Akkadian 19%, Maltese 18% families) look nothing like the Voynich. Semitic WITHOUT vowels does: Hebrew as written 59%, simulated older spelling (fewer vowel letters) 73% with change-position 39/40/21 vs Voynich 33/42/25.
  => the family pattern tracks vowel-less (abjad-style) writing, not "Semitic" by itself. Tension: Voynich words 4.9 long vs 3.5-4.0; but with EVA ch/sh/iin merged they are 4.2.
- Blends: Yiddish (German in Hebrew letters) behaves German (25%, end-heavy). Script shape doesn't make text Semitic-looking; structure does.
- Time drift: English 1380s->1611->modern: h2 3.03->3.11->3.17, families 28->19->19 (unstandardized medieval spelling creates families). Hebrew Biblical->Mishnaic->modern: 59->54->62.
Hypothesis to test next (still speculative): an abjad-style (vowel-less) writing of some language, with unstandardized medieval spelling, possibly verbose glyphs. Needs a known-text control.

## Round 5 - known-text controls (round5_controls.py, round5b_verbose.py). Distance to Voynich over 6 measures (lower = closer).
- As written: 7.7 (Czech 1613) to 8.8 (Latin herbals).
- A vowel-less: drops to 4.6-6.3. Reproduces families (68-77%) and near-repeats (Czech 4.4% = Voynich 4.4%).
- B loose spelling (Skylar's 'boneappleteeth'): moves the changes INTO the middle of words (48-62%); with vowel-less, middle 44-50% vs Voynich 42%.
- C shorthand (Skylar's 'YOLO' -> medieval -us=9 etc., my simple rules): almost no effect.
- Best: Czech 1613 vowel-less + loose + 30% two-glyph letters = 3.4. Middle English 3.9. (Language choice matters less than the writing method; do NOT claim Czech.)
- The wall: two-glyph letters fix h2 and word length but break the one-glyph families. No transform makes long words + very predictable letters + dense one-glyph families together.
  That combo is what Timm & Schinner's 'self-citation' idea predicts (scribe copies nearby words with small changes) - consistent with our doubles (2.3x random) and near-repeats. Also consistent with a writing system whose letters are built from interchangeable parts. Not decided.
- Skylar's 'love' idea (one broad word, many meanings, English vs Greek): distinct words per 30k: KJV 3,202 vs Greek NT 6,613 (Greek splits meanings). Voynich 7,158 = 'many words' group, but mostly near-copies (families). Hypothesis: the reverse of English 'love' - many spellings, maybe one meaning; context-shaped word forms. Untested.
- Round 6 (round6_context.py): neighbor link (last letter of word i -> first letter of word i+1, beyond shuffled): Voynich 4.2%; real texts 1.4 (Latin, Czech) to 4.9 (Coptic); KJV 4.5. Voynich is ordinary here. No sign of unusually context-shaped words at the boundary (coarse test).
- Round 7 (round7_selfcitation.py): median words back to the nearest earlier one-letter variant, real vs shuffled: Voynich 43 vs 66 (ratio 0.65). Real texts cluster MORE than that by topic (ratios 0.25 Talmud to 0.80 Latin herbals; most 0.37-0.48). So at this coarse level, Voynich variants are NOT unusually close together; the direct self-citation signal is not stronger than ordinary topic clustering. (Timm-Schinner copy source is often the line above; a line-aware test would be fairer.)

## Round 8 (round8_four_ideas.py, round8b_lineend.py). Real texts cut into 8-word lines / 94-word pages (Voynich averages) - they have no scribe line habits, so tests 1-2 compare against 'no line effect'.
1 Line-aware copying: twin (same or one-letter variant) in the line directly above vs 5-9 lines above: Voynich 22.7% vs 19.0% (ratio 1.19); real texts 1.06-2.05 (Latin herbals 1.18, KJV 1.17, Semitic 1.34-2.05). No special copy-from-line-above signal.
2 Line edges: line-first/line-last words differ from middle words by 8.0% / 14.2% in letter mix (real: <=3%); first words +0.37 letters longer, last -0.21 shorter.
  8b: line-final words are NOT cut-off common words (1.1% vs 0.9% mid-line). They end in EVA 'm' 16% of the time (rare mid-line); line-first words start y/d/t far more. First and last words are twice as varied (45% distinct vs 20%).
  => the LINE behaves like a unit with its own start and end forms (like a final-letter form, but per line). Not shorthand at line end.
3 Labels: 60% of label word tokens (47% of distinct) also appear in paragraphs; Macer's plant-name headings 33% (inflated by 'de'). Labels aren't a separate name vocabulary.
4 Page topic words (repeated words with >=60% of uses on one page): Voynich 2.2%; Latin herbals 2.1%; scripture 8-25%. Low like inflected Latin herbal; inconclusive.

## Round 9 (round9_spaces_entries.py)
A Are spaces real? Spaces removed, breaks guessed from letters alone (branching entropy, k=3), F1 vs written spaces: Voynich 58.4%; Hebrew 58.9, Arabic 58.9, Latin 61.9, Greek 63.1, KJV 74.1, Syriac 50.3, Czech 56.9, Middle English 71.2. Voynich spaces line up with letter-predicted breaks as well as Hebrew/Arabic do -> spaces behave like real word breaks.
B Lines as entries (same first word -> shared rest-of-line words vs random pairs): Voynich ratio 1.49; scripture verses 1.37-3.11 (Latin 1.57). No headword-entry signal beyond normal.
=> Dead end for 'line = word / entry'. What stands: line has its own start/end forms (round 8), spaces are real, Semitic-like vowel-less families, h2 unmatched. Next lead (later): test a proposed crib (e.g. Bax 2014 letter values) across the whole book.

## Rounds 10-11 (12-14). Alex already tested Bax's table (2026-11-18-bax: Nenufar f2v, Edera nigra f35v do not read) and zodiac ring vs label form (no link). Not repeated.
10 Zodiac labels (round10_zodiac.py): 298 labels on 12 pages, 246 distinct. Pages share 3.8% of label words vs 6.3% for random label sets. NOT recurring day numbers 1-30; behave like unique names (stars? saints' days?). Recurring few: otaly, oky, otal, okeey (4 pages).
11 Knaanic-like blend (round11_knaanic.py): Czech/Latin/German/English written Hebrew-style (consonants, o/u->v, i/y->j, initial aleph). Czech 5.31 vs plain vowel-less 4.64; longer words but fewer families. No improvement; h2 gap (~3.1 vs 2.25) remains for every simulation.
Next (proper study, later): plant-candidate cribs. For pages with debated IDs, list each candidate's medieval names (Latin/Italian/German/Czech/Hebrew/Arabic), test all candidates under one shared letter key across many pages at once, with Alex-style controls (a fake key on a known herbal) to measure false positives - short words fit almost anything.

## Round 12 - REAL Knaanic spelling (study 1; round12_knaanic_real.py, knaanic_extract.py, knaanic_words.json, round12.json)
Sources (open): Ulicna 2015 PhD thesis, Charles Univ. (dspace.cuni.cz 20.500.11956/72915; glosses re-read from the manuscripts of
Arugat ha-bosem c.1234, Mahzor of Nuremberg, Or Zarua c.1246); Pronk 2018 (Leiden, hdl 1887/3480011) spelling section. Local copies
in ../corpora/raw/knaanic (research only). The full modern edition (Blaha et al. 2015) and Kupfer & Lewicki 1956 are NOT open; not used.
How much survives: only scattered single-word glosses, 11th-13th c., inside Hebrew commentaries (plus a few coin legends). No running text.
This open set gives 59 clean Czech<->Hebrew pairs (~70 entries in the thesis's three works; the full edition has more, count not checked).
All 13th c., i.e. ~150+ years older than the Voynich vellum (1404-1438).
Learned rules (counts from 59 aligned pairs; my alignment table guides the matching, so counts are approximate):
- Knaanic is NOT vowel-less. o/u -> vav (44/44), e/ě/i/y -> yod (40/46), final -a -> aleph (21/22). Only MEDIAL a is dropped (20/22).
  So it is a 3-vowel-letter system (front = yod, back = vav, a = aleph at the end, nothing inside), not an abjad.
- Initial vowel gets an aleph in front (6/7: ot = אוט). v -> bet 9 / vav 7. c and č both tsade; š shin; ž shin or zayin;
  ch -> het; k -> qof (kaf once); t -> tet (tav once). Palatalization and vowel length never written (Pronk agrees).
- Check: learned rules reproduce held-out attested spellings exactly 38/59 (within one letter 53/59); round 11's guessed rules 13/59 (27/59).
Rerun of round 11 on Czech 1613 (15k words, diacritics kept), distance to Voynich (lower = closer):
  plain vowel-less 4.64 | round-11 guess 5.41 | REAL Knaanic 6.22 (mixed as observed 6.24; + loose 6.45) | as written 7.73.
  Real Knaanic: h2 3.07-3.18, families 43-50%, near-repeats 1.3% (Voynich 2.25 / 68% / 4.4%).
Read: the real rules write MORE vowels than my guess, so the Voynich match gets worse, not better. Knaanic as actually written is
not a model for the Voynich. Negative result; the Knaanic idea (Skylar's) is now tested with real rules and does not fit.
- Skylar's follow-up (12-14): Knaanic WITHOUT vowels = Czech squeezed into Hebrew's 22 consonant slots by the learned map
  (c/č -> tsade, ž -> shin, v -> bet, ch -> het, ...), vowels dropped. Czech 1613, 15k words:
  consonants only: dist 5.49, h2 3.18, 24 symbols (vowel-only words like 'a' left as-is) | + aleph for an initial vowel: dist 4.67, h2 3.17, 20 letters.
  Plain vowel-less Czech: 4.64, h2 3.24, 23 letters. Families 74-78%, near-repeats 5.0-6.2% (Voynich 68% / 4.4%).
  Read: a tie with plain vowel-less, not a win. Squeezing 23 letters into 20 lowers h2 by only 0.07; the gap to 2.25 is ~0.9.
  Merging sounds that are rarely confusable (c/č, s/š) removes little uncertainty; the next-letter guess in consonant strings stays hard.
  The h2 gap is still open: no letter-merging of this size closes it.

## Round 13 - zodiac labels vs saints' calendars and star names (study 2; round13_zodiac_names.py, round13.json)
Read first: Alex 2026-11-17-zodiac-paragraphs (labels are NOT copied at the start of star-section paragraphs; Fuchs 1542 shows
real herbals also don't copy captions literally). Not redone. Here: SHAPE only (letters differ, so no reading is attempted).
Lists: Voynich zodiac labels (298); saints as written in Grotefend's diocesan calendars of Prague, Olomouc, Passau (848 names, Latin
genitive; feast words removed); star names from Wikipedia 'List of Arabic star names' (200 Western/Latinized, 198 transliterated,
only 74 in Arabic script parsed). Controls: Voynich paragraph text, other Voynich labels, Vulgate, Quran. 200-token resamples x300.
'Name-list shift' = names minus ordinary text in the same script:
  start concentration (share with the most common first letter): zodiac labels +0.54 (77% start with o-: ot- 82, ok- 76);
    other Voynich labels +0.29; saints -0.04; Latinized stars +0.19; Arabic stars +0.66 (al-).
  shared first-3-letters: zodiac +0.19; saints +0.04; Latin stars +0.11; Arabic stars +0.44.  Length: all name lists are longer (+0.8 to +1.6).
  end concentration: saints +0.31 (genitive -i/-is); zodiac +0.08; stars ~0.
Read: the zodiac labels shift like a STAR-NAME list (a common start, longer words), not like a saints' calendar (common endings).
Part of it is a general Voynich label habit (other labels +0.29), but the zodiac labels show it nearly twice as strongly.
Check on 'o- = article like al-': taking o- off a zodiac label gives a word found in paragraph text 42% of the time, vs 36% for
ordinary o- words. No sign that o- is a separable article. So: shape is star-list-like; the o- is not shown to be an article.
Caveats: the Arabic-script list is small (74; its 'distinct' value is a resampling artifact); the star list is modern-curated
(Wikipedia), not one medieval manuscript list; calendars that write 'S.'/'sancti' before every name would also show a common start.

## Round 14 - plant cribs under ONE shared key, false positives first (study 3; round14_plant_cribs.py, round14.json, round14_minc4.json)
Read first: Alex 2026-11-18-bax (Bax's table does not read Nenufar f2v / Edera nigra f35v; his 1485 Gart calibration: a correct
partial key reads new names with 0 wrong letters). Not redone.
Data: plant_cribs.json (helper agent, read-only web): 127 herbal folios, 316 folio/candidate entries (Sherwood, Scott via voynichattacks,
Steve D. voynichbotany, Ethel Voynich + Petersen via voynich.nu, Tucker & Janick 2018, Bax 2014); 112 folios disputed.
WARNING: the medieval-names block (156 taxa; Latin/Italian/German/Czech/Hebrew/Arabic/Greek) is from the agent's recall, NOT checked
against Alphita / Circa instans / Gart / Klaret / Loew (verified=false). Czech is mostly modern; Hebrew thin. Treat as a first pass.
Method (generous on purpose): glyph units (ch, sh, cth, iin...) -> one consonant or silent, same everywhere, injective; a candidate name
fits if some word in the page's first 8 words STARTS with the name's consonant skeleton (>= 3 consonants); key searched to fit the
most pages (60 greedy restarts + 1,500 neighbourhood moves, same effort for every condition). 121 folios usable, ~12 names per folio.
Known-herbal control (Macer Floridus, 77 chapters, enciphered with a FAKE substitution key; 12 names per chapter):
  under the REAL key: true lists fit 39-40/77, wrong lists 3-5/77 -> the crib signal is really there.
  but the SEARCHED key: true lists 28/22/22 of 77 vs wrong lists 24/20/22 (three trials). The search does not find the real key;
  it finds other keys that fit wrong names about as well. (4 consonants: true 14/9/13, wrong 12/12/13.)
Voynich, searched key: REAL published candidates 14/121 (12%) vs candidates moved to WRONG pages 15, 14, 15, 10, 12/121.
  4 consonants: real 6/121 vs wrong 4-6/121. (Final deterministic numbers; see the correction line below.)
Read: the published plant IDs fit the Voynich pages NO better than IDs moved to the wrong pages. Negative.
Limits (say these every time): (1) even on a known, simply enciphered herbal this search cannot tell true names from wrong ones
when the key is unknown, so the method is weak; the real-key check shows the information exists but a key search drowns in false fits.
A null on the Voynich therefore rules out only an easy win, not every crib. (2) Names unverified. (3) Only simple substitution with
silent glyphs; no verbose cipher, abbreviation or anagram. (4) Window = first 8 words; the name may sit elsewhere (labels, later lines).
Lesson worth keeping: 'I found a key that makes N plant names fit' means nothing without the shuffled-pages number beside it.

## Round 16 - bath section + 'are ain/aiin/aiiin numbers?' (plan item 5 + Skylar's add-on; round16_bath_numbers.py)
Read first: Alex 2026-12-18-listes-et-nombres (Voynich is NOT a column table, NOT a formula list - repeated 3-word runs 2-4x chance
vs 20-40x in real Latin lists - and has NO line-start numbering), 2026-11-18-nombres-et-reperes (f49v margin digits 1-5; f57v
17-group wheel is periodic but not in the proposed order; zodiac figures don't repeat 30 fixed designations; label endings don't
behave decimally), 2026-11-18-bains-texte-clair (Pouzzoles bath scenes not matched). So recipe/formula structure is already tested
for the whole book; not redone. Here only Skylar's specific question: the i-count k in [prefix]a + i*k + n.
Control: Two Fifteenth-Century Cookery-Books (Austin 1888, EETS 91; Harleian 279 c.1430 / 4016 c.1450), Internet Archive OCR,
public domain, in ../corpora/raw/recipes. Roman numerals ij/iij/iiij = 73/64/29 (OCR noisy; 'j' alone excluded).
T1 value spread (share of [prefix]a+i*k+n words; k=0/1/2/3):
  herbal 15.0%: 3/16/79/2 | bath 13.2%: 1/52/45/2 | stars 18.4%: 1/35/62/2 | pharma 12.4%: 0/15/84/2.
  The bath section uses -ain (k=1) three times as often as the herbal. Probably the known Currier A/B difference (bath and stars are
  B), not counting; not checked against Currier labels here.
T2 'interchangeable slot' (does the next word depend on k?): k=1 vs k=2 ratio 1.24 (noise = 1). BUT the test has almost no power:
  two DIFFERENT Voynich words (chedy vs shedy, chedy vs qokeey) also give 1.02, and in the recipes numerals give 1.4 vs 1.8 for
  take/caste. Inconclusive; logged so no one reads it as evidence.
T3 counting line to line: 'next line's k = this k + 1' 16.4% vs 20.4% shuffled (LESS than chance). Same k as previous line 64.4%
  vs 56.1% shuffled, BUT shuffling lines only within each page gives 63.7%: the stickiness is page-level (each page has its own
  ain/aiin balance), not line-to-line counting. Recipes: +1 22.3% vs 20.4% (n=130, too small to say).
T4 position: k=1 and k=2 sit mid-line 74-82% like any word; k=0 (an/ar-type) leans line-end (40%). Recipe numerals also mid-line 80%.
Read: no counting behaviour. The i-count acts like a page-level spelling/dialect habit (ain-heavy bath and stars vs aiin-heavy
herbal and pharma), not like doses or a running count. Negative for 'numbers', with T2 honestly inconclusive.

## Round 17 - copy/translation of a known herbal? entry-length shape (plan item 8, Skylar's idea; round17_copy_shape.py)
Read first: Alex 2026-12-14-herbier-en-vers (no 18-line run keeps Macer's words-per-verse; a 10-line match on f84v/betony breaks on
repeated words) and 2026-12-14-manuscrits-apparentes (no page-sequence match with related illustrated herbals). Not redone.
Control: does a known translation keep entry lengths? Vulgate vs KJV chapter word counts: Spearman 0.98 (1326 chapters), still
0.97 with only 25 chapters (p 0.0002). So a translation keeps the length pattern strongly, even in small samples.
Voynich: 40 herbal pages whose published candidate is exactly one Macer Floridus chapter (from plant_cribs.json, disputed IDs):
words on page vs Macer verses in that chapter: Spearman 0.10, permutation p 0.27. No relation.
Also: Macer has one chapter per plant, but the candidate IDs put hellebore on 4 pages, aristolochia on 4, centaurea on 3.
Read: no sign the herbal is a translation of Macer's entries. Limits: the IDs are disputed (a wrong ID breaks the pairing), a
one-plant-per-page layout squeezes lengths (yet Voynich max/median 2.7 vs Macer 2.6, so not very squeezed), and only Macer is
open; the Tractatus de herbis / Circa instans families are the likelier sources and were not tested.
Skylar's 17 x 3 = 51 note: Alex's f57v wheel has 17 groups per quarter (68 total = 4 x 17); no 17/51 structure met in rounds 12-17.

## Round 18 - is zodiac o- an article like Arabic al-? (plan item 9; round18_article.py)
Read first: Alex 2026-11-18-carte-sept-etoiles (no common key reads al-Thurayya + al-Dabaran on the f68r3 labels, with or without
the article; the 15th-c. Samarkand al-Sufi copy writes the article in both). Not redone.
Test 'detachable': for a word-start S, share of distinct words starting with S whose remainder is also a word (both seen >= 2x).
  Arabic Quran: the article ٱل detaches 41% (rank 3 of 15 two-letter starts; median of others 21%). An article stands out.
  Latin Vulgate (real prefixes, not articles): ad 20%, in 13% (ranks 1 and 3; median 5%); con 7%, pro 3% (no standout).
  Voynich paragraphs: o- detaches 67% but ranks 9 of 11 (median of other one-glyph starts 84%; p, r, l, y 93-96%);
  ot 68%, ok 63% = exactly the median of two-glyph starts (63%). qo- likewise (71%, rank 8 of 17).
  In the Voynich almost ANY first glyph can be taken off and leave a word (the dense families of rounds 2-5). o- is not special.
Rates: o- starts 77% of zodiac labels, 52% of other labels, 14% of line-first and 21% of mid-line paragraph words.
  (Quran: 15% of running words carry the article; Arabic star names ~80% in the Wikipedia list.)
Read: o- is a LABEL habit (strongest on the zodiac), but it does not detach like an article. Round 13's star-list resemblance is a
shape resemblance only; the 'o- = al-' reading is not supported. Negative.

## Round 15 - EVOLVE a writing system (plan item 4, Zora's favorite; round15_evolve.py, round15.json, round15_log.txt)
Genetic search (24 genomes x 50 generations, 5 independent runs x 5 texts = 25 runs) over per-letter rules: keep / drop / merge into
another letter / split into letter + one of 4 marks / vary (itself or an alternate glyph, 50-50); plus keep-first-letter, a line-start
mark, a line-end mark. 8,000 words per text in 8-word lines. Fitness = round-5 distance + round-8 line-edge measures (8 measures).
Fit to half the Voynich pages (even), checked on the other half (odd). The two halves sit 0.3 apart.
As written: 7.4 (Hebrew) to 9.8 (KJV). Evolved: Hebrew 1.66-2.01, Latin 1.80-2.54, Czech 2.17-2.69, German 2.22-2.67, KJV 2.96-3.62.
Held-out half within 0.07 of the fitted half in every run (no overfitting at this level; the halves are similar, so a weak check).
h2 gap closed in these runs: every winner has h2 2.15-2.39 (fitted Voynich half 2.12; whole text 2.25) with families 57-78% and near-repeats 2.9-3.7% (Voynich 73% / 3.4%).
Round 5's wall (two-glyph letters fix h2 but break families) is crossed by COMBINING rules.
Do the runs converge? Yes, on the same KIND of system, in all 5 languages:
 - a line-END mark in 25/25 runs (matches the Voynich's distinct line-last words; round 8). A line-start mark only 4/25: line-first words stay ordinary
   (lf 2-4 vs Voynich 8) in 21 runs, and the 4 with a start mark overshoot (lf 12-13). The line-START effect is rarely chosen and not matched.
 - vowels almost never kept as-is (0% in 20/25 runs): dropped, merged, split or varied.
 - 26-53% of consonant letters DROPPED; 12-33% of letters SPLIT into letter + mark (verbose); 7-23% VARY (loose spelling).
 - keep-first-letter never chosen.
Cost of the fit (checked on each language's best run; results/round15_ambiguity.txt): 62-74% of output word tokens stand for more than one source word.
The Voynich-like profile is reachable only by throwing away information: a reader could not reliably recover the source.
Read: with today's 8 measures, 'Voynich-like' = heavy letter-dropping + verbose two-glyph letters + random variant glyphs + a
line-end form, in any of these languages (Hebrew easiest). Consistent with a lossy shorthand/abbreviation system or with
generated text; it does not choose between them. The line-START habit is still unexplained.
Caveats: 8 measures can be matched by many systems (not unique); 8,000-word samples; letters only (no syllables/words rules).

## Things made (12-14)
- Item 6 'Voynich scripture map': (private page, not public) (make_map_data.py, map_data.json, pages/scripture-map).
  28 texts x 15,000 words, 6 measures, PCA on z-scores: axis 1 = 42% (families, near-repeats, middle-change), axis 2 = 31% (h2 down =
  up, top-10 share). Voynich is the outlier; nearest text = Talmud; Semitic-letter and European clusters separate. Sanskrit Gita dropped
  (under 15,000 words).
- Item 7 'Listen to the Voynich': (private page, not public) (make_music.py, pages/listen). One rule for all:
  letter frequency rank -> C pentatonic note; word start adds a soft bass; 0.15 s per letter. Repeating 4-note runs over 3,000 letters:
  Voynich 58% | KJV 46 | Vulgate 34 | Quran 25 | Hebrew 24. (In the 24-second clips the Quran's opening refrains tie the Voynich, 14%.)
- Round 14 correction (same night): the script was not deterministic (Python's set order changes between runs), so earlier counts
  varied (Voynich real 11-14). Fixed (sorted). Deterministic run, 3 consonants: Macer searched key TRUE 28/22/22 vs FALSE 24/20/22;
  Voynich REAL 14/121 vs WRONG-page 15, 14, 15, 10, 12. Conclusion unchanged: real IDs inside the wrong-page range.
- Round 16b (round16b_currier.py): is the -ain excess just Currier B? Share of -ain among -ain + -aiin:
  A herbal 15%, A pharma 15% | B herbal 22%, B cosmo 20%, B text 26%, B stars 37%, B BATH 54%.
  Correction to round 16's guess: language B raises it a little (15 -> 22% in herbal pages), but the bath section is far above
  every other B section. The -ain excess is a BATH-section feature, not just Currier B. (Hand/scribe not separated here; Davis's
  five hands would be the next split.)

- Ambiguity yardstick (12-14, from Skylar's point that real language compresses and context decides): the Hebrew Bible written WITHOUT vowels (WLC, 266,087 words): 57% of running words could be read more than one way (15% of distinct forms). The evolved systems (round 15): 62-74% of running words, 15-26% of distinct forms. So their "lossiness" is close to a real, readable vowel-less script.

## Round 20 (round20_aiin.py) - Skylar: "if not numbers, what else could aiin be?" Four ideas, four tests.
1 Ending: 631 stems take -ain/-aiin; 65% of them also occur with other common Voynich endings (Latin -us 33%, -ibus 72%). Behaves like a productive ending/suffix slot. (Caveat: Voynich word families make many stem+ending combos exist anyway.)
2 Function word: daiin is on 93% of pages (Latin et 100%, English and 99%; topic words dominus 25%, lord 39%). Spread like a small common word ("and/of/the"), not a topic word. (The clumping index I printed is unreliable for rare words; ignore it.)
3 Filler: my "narrows the next word" measure is biased by sample size (Latin et came out 0.02 real vs 0.99 shuffled), so this test is INCONCLUSIVE. Deleting all -aiin words barely moves h2 (2.17 -> 2.20).
4 Flourish: -aiin rate is similar across the three scribe hands (14.1%, 14.4%, 18.5%) and slightly HIGHER at line start (18.2%) than line end (13.7%). Not a line-end pen habit.
=> Most consistent: -aiin as a grammatical ending, and daiin as a common function word. Filler not tested properly yet.
