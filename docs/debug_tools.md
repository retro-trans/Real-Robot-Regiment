# Debug tools
Run from the project folder with `py -3.11` and `PYTHONIOENCODING=utf8`. The emulator is the [headless PCSX2 fork](https://github.com/headless-emu/pcsx2); set `PCSX2_GSRUNNER` to its `pcsx2-gsrunner` folder: no window, no speaker output. All memory edits are in emulator RAM only.

| Command | Use |
| --- | --- |
| `tools/extract.py` | disc -> `work/source/script/*.json` (records with IDs, pointers) |
| `tools/script.py check` | missing records, glyphs, width (572 px), 3 lines, 196 characters |
| `tools/script.py show IMSTG05 10 20` | Japanese and English side by side |
| `tools/script.py unpack` | fresh clone: write the JSON translation out as editable `work/translation/en/*.txt` |
| `tools/terms.py` | glossary consistency |
| `tools/font.py` | rebuild font atlas and widths; preview in `work/font/preview.png` |
| `tools/gfx.py cs_ i_pan` | before/after sheets of textures by name prefix (`work/gfx/`) |
| `tools/build.py` | build `work/output/Real Robot Regiment (English vX).bin` |
| `tools/verify.py` | re-extract the build, compare every record by ID, check EDC/ECC, list changed files, fail if any pointed-to Japanese string in an overlay has no record |
| `tools/package.sh` | needs xdelta3 (`XDELTA3_EXE` = its path): make the xdelta, apply it to the clean source, compare with the build |
| `tools/strip_jp.py` | write the English-only JSON; run before every commit |
| `tools/emu.py -i IMAGE --card DIR -l STATE -o OUT.png CMD...` | `120` = wait frames, `4:circle` = hold a button 4 frames |
| `tools/stagetest.py 7` | briefing of any stage |
| `tools/modetest.py prolog\|end\|name\|rank\|post:8:1 OUT CMD...` | prologue, credits, name entry, ranking, scenes leading into a stage by route |
| `tools/missiontest.py 8 0 40` | start any mission. Mission 1 hangs this way on the original disc too (its fixed units are missing) |
| `tools/playserve.py serve RUNDIR [IMAGE]` | keep one emulator open for a playtest (run in the background). Uses RUNDIR/profile as its memory card |
| `tools/playserve.py do RUNDIR CMD...` | send it commands and get a contact sheet: `4:circle 60` press and wait, `bot=1500` fight and read dialogue (saves every box as `cap/talkNNN.png`), `god=1 weak=20` easy wins, `save=` / `load=`, `units`, `full=NAME`. Full list at the top of the file |
| `tools/uishots.py menu\|mission` | reference screens in `work/ui`; labels come from `layout.json` |

## States (`work/emu/*.p2s`, made with 0.1.0: recreate before using `stagetest`, `modetest` or `missiontest` on later builds)
`n_title` title screen after a fresh boot; `n_sel` unit select of stage 0 loading; `title`, `o_sel` the same on the original disc; `ch1c` shortly before the first route choice. `cardA` is a blank card, `cardB` holds a system save.
**A state keeps the old executable and tables in RAM. After every build, recreate `n_title` and `n_sel` from a fresh boot before trusting a test.**

## From a line on screen to its record
Search the English in `work/translation/en/*.txt`; the ID is `Sxx.nnnn` (overlay IMSTGxx) or `Mfff.nn` (archive file fff). Edit it there, run `script.py check`, `build.py`, `verify.py`.

## Font check
`work/font/preview_vs_game.png` shows `font.render` output (left) beside the same lines in the game (right). Repeat after any font change.
