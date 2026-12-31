# Changelog

## 0.8.0 - 2026-12-31
First public release. The disc image is the same as 0.1.1 (md5 `88ccd3910ef37b154691b88eb48d4b1c`, sha256 `480a32b4d244fdc74a21c5902e152980d0eb755de22304a8b5482f3b4a7a1414`).

- The patch file is now named `Real-Robot-Regiment-English-v0.8.0.xdelta`.
- Added to Retro Trans Automatic.
- Added README, licenses and social preview image.
- A fresh clone can now be built: `script.py` reads the JSON translation when the `.txt` working files are absent, `script.py unpack` recreates them, and `build.py` creates its output folder. Checked from a clean copy: same image md5 as 0.1.1.
- `package.sh` takes the xdelta3 path from `XDELTA3_EXE`. The old name `XDELTA` broke it, because xdelta3 reads that variable itself.

## 0.1.1 - 2026-12-30
Fixes from the first playtest (three stages through normal play). Image md5 `88ccd3910ef37b154691b88eb48d4b1c`.

- Four short lines were missing (stages 2, 4, 7 and 9). In stage 2 a stray "plane." showed in place of a silent "......". The extractor had skipped strings under 16 bytes. Total is now 4,981 records.
- Defeat count lists after a stage no longer show dark specks above some unit names.
- 20 lines that opened with a bare "!" or "!?" now open with "...!" or "...!?".
- `verify.py` now fails if any script string on the disc has no record.
- Disc layout: all briefing files except stage 0 now sit behind the original end of the disc. The image is 496 sectors longer than the original (0.1.0: 238), still within a 74-minute CD. Not tested on a real console.

## 0.1.0 - 2026-12-30
First complete English build. For SLPS-20072 (VER 1.02), image md5 `d4141a78207e1fc913655b36172078cb`.

- Story, briefings, in-mission dialogue and tutorials: all 4,977 records translated and reviewed.
- Proportional English font in every dialogue box, two letters per typewriter tick.
- 331 textures redrawn: memory card messages, option help, BGM titles, prologue, stage and location titles, map labels, unit and enemy names, command charts, ranking, results, cast and staff credits.
- Timed subtitles for the five movies with speech (14 lines), drawn by the game during playback. The movie files are unchanged.
- The Japanese title logo is kept because it already includes "REAL ROBOT REGIMENT".

Fixed before release of this build
- Archive table: the new size of 17 enlarged message files was written to the following file's entry (table base was one entry too high).
