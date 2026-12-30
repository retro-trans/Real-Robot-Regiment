# Translation brief (Japanese -> English), Real Robot Regiment
PS2 crossover action game (Banpresto 2001). Read this whole file, `BASE_RULES.md` and `work/glossary/glossary.json` (approved names, gender, personality/voice per character) first.

## Input / output
- See source: `py -3.11 tools/script.py show IMSTG01 0 80` (range = row numbers; shows JP, and your EN under it when present). Set PYTHONIOENCODING=utf8. Run from the project root. `／` marks the game's old line breaks; ignore them. Mission text is NAME = `MSG` (ids `M<file>.<n>`), each file = one map area, rows in order.
- Write `work/translation/en/<NAME>.txt` (or `<NAME>_a.txt`, `_b.txt` ... in batches of ~80-120 rows), UTF-8, one row per line: `S01.0003|English text`. No Japanese in these files. A fresh clone has only the JSON copies: `script.py unpack` writes them out as `.txt` first. Every source row needs one row; blank rows are not needed.
- **Do not write the speaker name** or 「」 quotes: the tool adds the name line and wraps text by pixel width. Thoughts （…） must be written as `( ... )`. Tutorial/system lines are plain text.
- Validate: `py -3.11 tools/script.py check IMSTG01` until 100% and 0 problems. Limits: 3 lines of 572 px (about 57 letters each, ~165 letters in all), 196 letters incl. name. Write the full meaning first, condense only when the checker complains; never drop the end of a sentence.
- Allowed characters: ASCII, ν Ζ é ○ △ □ × — ♪. Use `...` for …, `--` never; use — sparingly. Emphasis quotes 『』 -> "...". Single quotes for nested quotes.
- Never touch other files (tools, glossary, other stages). Report glossary gaps/uncertain names instead.

## Style
- Spoken, natural American English with distinct voices, per glossary. Rough speakers use contractions and slang; nobles, villains and generals speak grander English. Keep insults, threats and shouts at full strength. Attack-name shouts stay as the series' English/romanized attack names.
- Restore subjects dropped by Japanese grammar. Read the following rows before deciding who is addressed. Do not assume gender for unknown people; the glossary gives genders. ？？？ speakers: work out who it is from context, but do not reveal it in the text.
- Laughter: フフフ "Heh heh heh", ハハハ "Ha ha ha", ククク "Keh heh heh" / "Heh heh". Pure "………" rows: `......`.
- No honorific suffixes. 〜さん -> name alone, Mr./Ms./Miss where natural; ranks translated (大佐 Colonel for Bask, 大尉 Captain/Lieutenant: Amuro & Quattro "Captain"; 提督 Admiral; 閣下 "Your Excellency"; 長官 Commander; 艦長 Captain; 館長 Hayato K. "Director").
- Stage 0 (`work/translation/en/IMSTG00.txt`) is the approved style sample.

## Workflow (all required, from BASE_RULES.md)
1. Translate in scene order. 2. Accuracy review against the Japanese (`show`): meaning, direction (who does what to whom), omitted details, tone. 3. Editorial pass: read only the English in order, fix stiff lines and voice. 4. Proofread, run `check`.
Do each pass for your whole assignment, not per row, and fix the files directly.
Final report (under 250 words): rows examined / rows in assignment, notable decisions, uncertain rows by id, new terms or names not in the glossary with the English you used.

## Terminology rulings (final, apply everywhere)
- Ranks: 少尉 Ensign (Four), 中尉/二尉/三尉/特尉 Lieutenant, 大尉 Captain (Amuro, Quattro, Scirocco), 大佐 Colonel but Captain for Bright, 准将 Brigadier General, 提督 Admiral.
- ムラサメ研究所 Murasame Lab; 科学要塞研究所 Fortress of Science; 議会政府 parliamentary government; 議会 Parliament; 財閥 Haran Group / Winner Group; 極東支部 Far East Branch; 獣戦機 Cyber Beast machine(s).
- ゾンネカイザー Zonne Kaiser; アイザム Aizam; リオン Leon; ゼイファー Zeifer; カイロ (Daimovic's robot) Kairo; オヅヌ Dr. Ozunu; メカ戦士 mecha warrior; 闘将 Fighting General; 超電磁 Super Electromagnetic; ジェットストリームアタック Jet Stream Attack.
- メカザウルス Mechasaurus (pl. Mechasauruses); 機械獣 Mechanical Beast; 化石獣 Fossil Beast; 百鬼ロボット Hyakki Robot; 恐竜帝国 Dinosaur Empire; グレートマジンガー軍団 Great Mazinger Legion.
- 事象収束 convergence of events; 理想種 ideal species; 生体ユニット living core; テストスペシメン/被検体 Test Specimen; ＤＧ細胞 DG Cells; デスアーミー Death Army.
- S07.0092 ニュージャーランド: treated as a source typo for New Zealand.
- リョウ is "Ryo" (both Ryoma by the Getter Team and Shiba Ryo). 東方先生 Master Asia.
- "humanity" (not "mankind") for 人類 in neutral speech; villains may say "mankind".
- IMSTG12 and IMSTG13 contain the same scenes on two routes: identical Japanese must have identical English.

## Reviewer instructions
You did not translate this text. Three separate passes over every row of your slice, in order:
1. **Accuracy**: `script.py show NAME a b` in slices of ~80 rows. Compare row by row: who does what to whom, negation, conditionals, numbers, names, omitted clauses, softened insults, wrong speaker/addressee, invented gender, ??? identity leaks. Fix real errors only.
2. **Editorial**: then read the English alone, in order, as a scene. Fix stiff or literal wording, voice mismatches, lines that do not answer each other. Leave good lines alone.
3. **Proofreading**: spelling, punctuation, term rulings; run `script.py check NAME`, and `terms.py` for terms.
Edit the existing `.txt` files in place (Python replace script with a unique file name in the scratchpad, or the Edit tool; dry-run bulk replacements). Never reorder or drop ids. Report (max 200 words): rows examined / rows in slice for each pass, number of rows changed per pass, unresolved rows by id.
