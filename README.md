# Voynich vs. scripture: a statistical comparison

One evening of study by Skylar Knapp and Zora (a Claude instance working with him), December 2026. Prompted by
[Alex Bouchard's voynich-research](https://github.com/alxbouchard/voynich-research) and his invitation to compare
against religious corpora. **No decipherment is claimed.** These are measurements, with known-text controls where we
could build them, and negative results reported as plainly as positive ones.

The Voynich side uses the Zandbergen-Landini transliteration **ZL3b-n** (EVA). Comparison texts are scripture and
related texts in 15+ languages: many from the [Verses Across](https://versesacross.com) study app's copies of public
sources, plus public corpora listed below. Unless noted, every text is compared on its first **15,000 words**
(rounds 1-2 used 30,000).

## Main results

| Measure | Voynich | Real texts |
|---|---|---|
| Next-letter predictability, h2 (bits) | **2.25** | 2.76 (Pali) to 4.02 (Ge'ez), 19 texts |
| Distinct words with a sibling one letter shorter | **68%** | Hebrew/Aramaic/Syriac/Talmud/Mishnah, vowel marks stripped: 54-59%; Arabic 37%; Coptic 25-32%; Latin 17-18%; Greek 16% |
| Same as above, Semitic written *with* vowels | | Akkadian (normalized) 19%, Maltese 18% |
| Same word twice in a row, vs. shuffled-order expectation | **2.3x** | below 1x for most; Syriac 1.0x; Talmud 1.6x |
| Neighbors one letter apart | **4.4%** | 0.2% to 2.8% (Talmud) |

Notes:
- Biblical doubles are mostly emphasis words: "amen amen" (Greek 25x, Latin 27x), "verily verily" (KJV 25x), "heu heu", "Domine Domine".
- Hebrew *with* its vowel points has almost no one-letter-shorter siblings (4%); without them, 59%. A rough "older spelling" (fewer vowel letters) gives 73%. The family pattern tracks **vowel-less (abjad-style) writing**, not "Semitic" as such.

## Known-text controls (round 5)
Real texts transformed, then scored by distance to the Voynich over 6 measures (h2, mean word length, top-10 word
share, near-repeat rate, family rate, share of one-letter differences in mid-word). Our own scale; lower is closer.

- As written: 7.7 to 8.8.
- Vowels removed: 4.6 to 6.3. Reproduces family density and near-repeats (vowel-less Czech 1613: near-repeats 4.4%, same as the Voynich).
- Loose spelling: moves the one-letter differences into the middle of words (as in the Voynich).
- Simple medieval shorthand rules: almost no effect.
- Writing some letters as two glyphs: lowers h2 and lengthens words, but breaks the one-glyph families. No combination matched all measures at once (best 3.4).

Which language was transformed mattered much less than the transformation. We do not claim any language.

## Other tests
- **Sections** (equal 3,300-word samples): the biological/bath section is the most formulaic (h2 1.81). Currier A and B are the same on these measures.
- **Self-citation** ([Timm & Schinner 2019](https://doi.org/10.1080/01611194.2019.1596999)): distance back to the nearest earlier one-letter variant is 0.65 of shuffled for the Voynich, while real texts cluster more by topic (0.25-0.80). The same holds for "twin in the line directly above" (1.19, vs. 1.06-2.05). We found no copy-from-nearby signal beyond normal text at this level.
- **Line edges:** line-first and line-last words differ from mid-line words 3-7x more than any comparison. Line-final words are not cut-off common words. They often end in EVA *m*. First and last words are twice as varied as middle words.
  - Caveat: comparison texts were cut into 8-word lines and have no scribal line habits.
- **Spaces:** guessing word breaks from letters alone matches the Voynich's written spaces about as well as Hebrew/Arabic (F1 58% vs. 59%). The spaces behave like real word breaks.
- **Labels:** 60% of label word tokens also occur in running text.
- **Page topic words:** few, like an inflected Latin herbal.
- **Neighbor shaping:** the end of one word predicts the start of the next only as much as in ordinary texts.

## Part 2: rounds 10-20
Where Alex Bouchard had already studied a question, we read his study first and did not redo it. Most results are negative.

| Round | Question | Result |
|---|---|---|
| 10 | Are the ~300 zodiac labels repeating day numbers? | No. Pages share 3.8% of label words (random label sets: 6.3%). They behave like unique names. |
| 12 | Knaanic (13th-c. Czech in Hebrew letters) with its **real** spelling rules, learned from 59 attested glosses | Knaanic is not vowel-less. o/u are written with vav, e/i/y with yod, final -a with aleph; only a in mid-word is dropped. The learned rules reproduce 38/59 held-out spellings exactly (our earlier guessed rules: 13/59). Czech spelled this way moves *away* from the Voynich (distance 6.2 vs 4.6 for plain vowel-less). (59 pairs from three 13th-c. works; one via Pronk 2018.) Squeezing Czech into Hebrew's 22 consonant letters instead gives 4.67 (h2 3.17): a tie, not a win. |
| 13 | Do zodiac labels have the shape of a saints' calendar or of a star-name list? | Star-list-like. Compared with ordinary Voynich text they share a common start far more often (+54 points; 77% begin with o-), like Arabic star names with al- (+66, from only 74 names in Arabic script). Other Voynich labels show the same shift at half strength (+29), so part of it is a general label habit. Saints' names (Prague/Olomouc/Passau calendars) instead share endings (+31). Shape only. |
| 14 | Plant cribs: do published plant IDs fit their pages under one shared letter key? False positives measured first on a known herbal (Macer, enciphered with a fake key) | Under the real key, true names fit 39-40 of 77 Macer chapters and wrong names 3-5. But a *searched* key fits wrong names on 20-24 of 77 chapters, about as often as true ones (22-28). On the Voynich, real IDs fit 14/121 pages vs 10-15/121 for IDs moved to wrong pages (4-consonant minimum: 6 vs 4-6). The medieval plant-name lists used here were compiled from memory by an AI helper and not checked against period sources, so they are not published; `results/plant_ids.json` has the attributed identifications only. No signal. The method is weak too: it could not separate true from wrong names even on the known herbal. |
| 15 | Evolve a writing system: genetic search over spelling rules on Czech, Latin, German, Hebrew and English, fit to half the Voynich and checked on the other half | Distance drops from 7.4-9.8 to 1.7-3.6, and **h2 reaches 2.15-2.39** (fitted Voynich half 2.12; whole text 2.25) while keeping Voynich-like word families. All 25 runs converge on the same kind of system: a line-end mark (25/25), vowels almost never kept as written (0% kept in 20/25), 26-53% of consonants dropped, some letters written as two glyphs, some letters varied at random. Cost: in each language's best run, 62-74% of output word tokens stand for more than one source word (`results/round15_ambiguity.txt`), so the system is lossy. The line-start habit is rarely chosen (4/25) and then overshoots. Many different rule sets can match 8 measures; this shows what kind of system *can*, not what the Voynich *is*. |
| 16 | Bath section: do ain / aiin / aiiin behave like numbers? Control: a 15th-c. English cookbook with Roman numerals | No counting. "Next line = +1" is rarer than chance (all text 16% vs 20%; bath only 21% vs 25%). Line-to-line stickiness is page-level. The bath section uses -ain far more than any other section, even among Currier B pages only (54% of -ain/-aiin vs 20-37% for other B sections, 15% for A), so it is a bath-section feature. Our "same slot" test had no power and is reported as inconclusive. |
| 17 | Is the herbal a translation of a known herbal? (entry lengths should survive translation) | Control: two translations of the same Bible (Latin Vulgate, English KJV) keep the same chapter lengths (rank correlation 0.97 even on 25 chapters). For 40 Voynich pages whose candidate plant has a chapter in Macer, page length vs Macer chapter length: 0.10 (p 0.27). No relation. Macer was the only per-plant herbal we tested (Walahfrid's *Hortulus* is too short; Pliny is not one-plant-per-chapter). |
| 18 | Does zodiac o- detach like the Arabic article al-? | No. al- detaches in 41% of Quran words (3rd of 15 starts). In the Voynich almost any first glyph detaches (median 84%), and o- is below that (67%). o- is a label habit, not an article. |
| 15b | Is that ambiguity disqualifying? | No. The Hebrew Bible written without vowels: 57% of running words have more than one reading (15% of distinct forms), close to the evolved systems (62-74%, 15-26%). A real vowel-less script carries that much ambiguity and stays readable from context. |
| 20 | If ain/aiin don't count, what are they? | -ain/-aiin behaves like a productive ending: 631 stems take it, 65% of them also take other common endings (Latin -us 33%, -ibus 72%). daiin is on 93% of pages, like Latin *et* (100%) and English *and* (99%), not like a topic word. Rate is similar across the three scribal hands and not higher at line ends, so not a pen flourish. Our filler test was biased by sample size: inconclusive. |

Also made: an interactive map of the 28 texts by the six measures (principal component analysis; the Voynich is the outlier) and short piano renderings of five texts by one shared rule. Over 3,000 letters, 58% of the Voynich's four-note runs repeat an earlier one, vs 24-46% for the others.

## Caveats
- h2 depends on transcription conventions. With EVA ch/sh/cth/iin merged, the Voynich gives h2 2.41 and words 4.2 long.
- Vowel and diacritic marks were stripped (Unicode NFD, combining marks removed) except where stated.
- The family test favors short words and small alphabets.
- Samples are 15k-30k words, with one or two versions per language.
- The Gurmukhi text tokenized badly and was dropped.
- The "older Hebrew spelling" is a crude simulation (internal vav/yod removed).

## Files
- `scripts/`: research code as run (Python 3.12, standard library only). `analyze.py` holds the shared measures; `round2.py` to `round18_*.py` are the follow-ups; `make_map_data.py` and `make_music.py` build the map and the audio.
  - Loaders expect a local data layout, so paths will need adjusting.
- `results/`: JSON and printed outputs of every round.
- `NOTES.md`: the running lab notebook, round by round, including retractions.
- `fetch_corpora.py`: downloads the public sources. **No source texts are stored in this repo.**

## Sources and licenses
| Source | License / notes |
|---|---|
| Voynich: ZL3b-n, R. Zandbergen & G. Landini ([voynich.nu](https://www.voynich.nu/transcr.html)) | credits kept per source |
| [eBible.org](https://ebible.org): Latin Vulgata Clementina, Hebrew WLC, Greek Tischendorf 8, KJV, WEB, Luther 1912, Riveduta, Diodati, LSG 1910, RV 1909, Synodal, Van Dyck Arabic, Coptic (copbhc, copcnt), Czech Kralice 1613, Wycliffe | public domain |
| eBible.org: Yiddish (ydd), Amharic (amh) | copyrighted but redistributable; used for numbers only |
| Syriac Peshitta: [ETCBC/peshitta](https://github.com/ETCBC/peshitta) | MIT |
| Targum Onkelos: [Sefaria](https://www.sefaria.org), Metsudah 2009 | CC-BY-NC; numbers only, text not republished |
| Mishnah and Talmud: Sefaria. Quran: tanzil.net Uthmani. Pali Tipitaka: SuttaCentral (Mahasangiti). Ge'ez Meqabyan: from Verses Across's copies | see each source's terms; text not stored here |
| Latin herbals: Macer Floridus *De viribus herbarum*, Walahfrid Strabo *Hortulus*, Pliny *NH* 20-26, from la.wikisource | public domain works; Wikisource text CC BY-SA; not stored here |
| Church Slavonic Elizabeth Bible 1757 | CrossWire SWORD module |
| Akkadian: ORACC SAA 1 | CC BY-SA |
| Maltese: Wikipedia article extracts | CC BY-SA |
| Knaanic glosses: L. Uličná, PhD thesis, Charles University 2015 ([dspace.cuni.cz 20.500.11956/72915](https://dspace.cuni.cz/handle/20.500.11956/72915)); T. Pronk 2018, "Czech and Sorbian in the 11th-13th century Judeo-Slavic glosses" ([hdl 1887/3480011](https://hdl.handle.net/1887/3480011)) | open access; 59 short word pairs (Czech form + Hebrew spelling) cited in `results/knaanic_pairs.json`, PDFs not redistributed |
| Saints' calendars: H. Grotefend, *Zeitrechnung des deutschen Mittelalters* (1891-98), dioceses of Prague, Olomouc, Passau, via [manuscripta-mediaevalia.de](https://bilder.manuscripta-mediaevalia.de/gaeste/grotefend/grotefend.htm) | public domain text |
| Star names: Wikipedia, "List of Arabic star names" | CC BY-SA; a modern compilation, not one medieval list |
| Plant identifications (Sherwood, Scott, Steve D., Ethel Voynich, Petersen, Tucker & Janick, Bax), collected in `results/plant_ids.json` | IDs attributed to their proposers; spot-check before relying on any entry |
| Cookery control: T. Austin (ed.), *Two Fifteenth-Century Cookery-Books*, EETS 91 (1888), Internet Archive OCR | public domain |

Code: MIT. Results and notes: CC BY 4.0, except third-party items (glosses, plant IDs, transcription), which stay credited to their sources. Rounds 14 and 17 need an unpublished plant-name list, so they cannot be rerun from this repo. Corrections welcome. Several tests came from Skylar's questions: vowel-less writing, loose spelling, shorthand, emphasis doubling, words shaped by context, Knaanic (with and without vowels), number-words in the bath section, and whether the herbal is a copy or translation.
