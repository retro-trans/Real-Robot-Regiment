# Coverage, build 0.8.0
The disc image of 0.8.0 is byte for byte the same as 0.1.1, so the tests of 0.1.1 below apply to it.

## Translation
| Category | In scope | Done |
| --- | --- | --- |
| Briefing and story records (IMSTG00-14) and mission messages (archive files 268-313) | 4,981 | 4,981 |
| Textures with Japanese text | 331 | 331 |
| Movies | 12 reviewed | 5 with speech, 14 subtitles; 7 have no intelligible speech or text |

Every record was translated, then accuracy and editorial reviewed. The build was re-extracted: 5,089 records (including blanks) match by ID, and no script string on the disc is without a record.
Kept on purpose: title logo (already bilingual), "???" location titles, art that was already English, voices.

## Playtest (headless PCSX2)
Checked in game
- Boot, title, options, sound menu, memory card format, save, and load after a fresh boot
- New game, stage 0 briefing, unit select, stage 0 combat and tutorials, pause menu, command charts
- Dialogue from all 15 briefing overlays; several post-battle scenes read to the end; both route choices with cursor
- Missions 0 and 2-14 start (title, HUD, enemy names); dialogue seen in 0, 8 and 14; continue and game over
- Free mode, ranking, prologue, cast and staff credits
- All five subtitled movies in sync; skip during a cue
- Stages 0, 1 and 2 cleared through normal play with cheats for easy wins, including boss events, results, auto-save, the continue and game over path, name entry and load after a cold boot (the full report and its screenshots are kept locally, not in git)

Scenes and missions after stage 2 were reached with debug jumps on build 0.1.0, not by normal play (the start of the stage 4 briefing was reached normally).

Not checked in game
- Stages 3 and 5-14 by normal progression, with their in-mission dialogue and boss events
- The restored short lines in stages 7 and 9 (S07.0410, S09.0345)
- Two-player play, results in Free mode
- Real PS2 hardware

## Wording to recheck
Meaning or speaker is ambiguous in the source: S01.0085, S01.0189-0190, S01.0374, S01.0475, S02.0091, S02.0165, S04.0182, S04.0369, S05.0224, S05.0264, S05.0354, S05.0358, S05.0391, S06.0024, S06.0220, S07.0092 (New Zealand treated as a source typo), S07.0399, S08.0069, S08.0155, S08.0435, S09.0162, S10.0048, S11.0081, S11.0114, S12.0134, S13.0144, S14.0094, S14.0179-0180, M269.09-10, M272.10, M273.12, M276.04, M280.19, M306.11, M307.02, M310.11, M311.02.
Staff names are readings of kanji without furigana; several are best guesses (Koji Asuna, Susumu Nakamoto, Tsuyoshi Sasaki, Takeshi Otabe, Masaru Ueno, Takeshi Odera, Tsuchita Goga). Enemy spellings that are guesses: Dorome, Bado, Saki, Gildeen, Zwarth.
