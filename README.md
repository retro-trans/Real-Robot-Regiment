# Real Robot Regiment — translation project

An English translation of **Real Robot Regiment** (PlayStation 2, Banpresto, 2001), and the tools it is built with.
It supports the original Japanese release, **SLPS-20072** (disc version 1.02).

## Contribute

The whole script is translated, but no human has proofread it yet, and only the first three stages have been played through in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Real-Robot-Regiment/releases/tag/v0.8.0)**, the first public version. It covers:

- All story, briefing, tutorial and in-mission dialogue: 4,981 lines.
- Text in 331 pictures: menus, help, stage and location titles, unit and enemy names, command charts, results, rankings and credits.
- English subtitles in the five movies with speech, 14 in total. The voices stay in Japanese.
- A proportional English font.

### Apply

The easiest way is [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, click
**Refresh catalog**, select your Japanese `.bin` or a CHD of it, choose **Latest** and click **Patch**. Or patch it yourself:

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation 2 (CD) | Original (SLPS-20072) | Japanese disc as one raw `.bin` (2352 bytes per sector) | `Real-Robot-Regiment-English-v0.8.0.xdelta` |

The patch refuses a disc that does not match. Your Japanese `.bin` must have these values:

| | |
| --- | --- |
| Size | 668,654,784 bytes |
| SHA-1 | `daf0a672bde6fb282b9e8ca37feeb158e08d1f73` |
| MD5 | `d4141a78207e1fc913655b36172078cb` |
| SHA-256 | `a625334e3be0c720bae736a0774ad39dd081b5bc3e15abfa2bfd2986e6c4dbc2` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Real Robot Regiment (Japan).bin" Real-Robot-Regiment-English-v0.8.0.xdelta "Real Robot Regiment (English v0.8.0).bin"

The result must have the SHA-1 `7fd969776ed9c3efe6a9f4664b2acc4ec8d6829b`. If your emulator wants a `.cue`, put the one from the release next to it.

**Start the patched game from a cold boot.** Emulator save states from the Japanese disc keep the old program in memory. Memory card saves
made with the patch work. Saves made with the Japanese version have not been tested, so back up your memory card.

## Check the translation

With your own disc extracted (the first two commands [below](#translate-it)), this prints the Japanese beside our English:

```sh
python tools/script.py show IMSTG02 0 40     # stage 2 story, lines 0 to 39 (IMSTG00 to IMSTG14)
python tools/script.py show MSG 0 40         # dialogue during missions
```

The English is stored by record ID. The Japanese script is not in this repository.

## Translate it

To fix a line, or to take the game into another language, start with **[docs/translation_brief.md](docs/translation_brief.md)**.

Put `Real Robot Regiment (Japan).bin` in this folder, then:

```sh
python tools/psxiso.py extract "Real Robot Regiment (Japan).bin" work/source/disc   # extract the disc
python tools/extract.py                                                             # export the text
python tools/script.py unpack                                                       # write the English as .txt files
#   ... edit work/translation/en/*.txt, one "ID|English" per line ...
python tools/script.py check                                                        # check width, length and letters
python tools/build.py                                                               # build the disc in work/output
python tools/verify.py                                                              # read the disc back and check it
bash tools/package.sh                                                               # make the xdelta patch
python tools/strip_jp.py                                                            # update the JSON files before a commit
```

With no edits, this gives exactly the v0.8.0 disc above. The font has Latin letters and common Western European accents. Other
alphabets need new letters in `tools/font.py`.

## What is here

| Path | Contents |
| --- | --- |
| [docs/translation_brief.md](docs/translation_brief.md) | **start here**: how to edit lines, format rules, style and terms |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, and shortcuts for testing scenes |
| [docs/tech_notes.md](docs/tech_notes.md) | how the disc, text, font, pictures and movies work |
| [docs/coverage.md](docs/coverage.md) | what is translated, what has been tested, and doubtful wording |
| [tools/](tools) | extraction, build, checking, patch and playtest tools |
| [work/translation/en/](work/translation/en) | the English translation and movie subtitles |
| [work/glossary/](work/glossary) | names and terms |
| [work/font/](work/font) | the English game font |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [BASE_RULES.md](BASE_RULES.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

They are tested with Python 3.11 on Windows 11:

```sh
pip install numpy pillow capstone keystone-engine
```

- `build.py` draws some text with the Noto Sans JP font that comes with Windows 11 (`C:\Windows\Fonts\NotoSansJP-VF.ttf`).
- `package.sh` needs [xdelta3](https://github.com/jmacd/xdelta) on the PATH, or its location in `XDELTA3_EXE`.
- The tools read the Japanese disc image and never change it. The patched copy goes to `work/output`.
- The playtest tools (`emu.py`, `playserve.py`, `stagetest.py`, `modetest.py`, `missiontest.py`, `uishots.py`) also need a PS2 BIOS and the
  [headless PCSX2 fork](https://github.com/headless-emu/pcsx2). You do not need them to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game that belongs to Banpresto (now Bandai Namco) and the owners of the series in it. This
repository has no disc image and no Japanese script. You need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The translation is machine-produced
and then edited by machine passes.

Fonts, all under the [SIL Open Font License 1.1](tools/fonts/OFL.txt): Noto Sans JP and Noto Serif JP by Adobe, and Roboto Condensed by The
Roboto Project Authors.

## Status

| | |
| --- | --- |
| Translation | 4,981 of 4,981 lines, 331 of 331 pictures, all 12 movies reviewed |
| Human proofreading | not started. The script has had machine passes for accuracy, editing and proofreading |
| Playtesting | partial, in PCSX2 only |

**Played in English:** stages 0, 1 and 2 to the end, with cheats to win the fights, plus the opening of stage 4. Also the options, saving and
loading, results, continue, game over, and the Free Mode stage and unit select screens.

**Seen with test shortcuts only:** briefings of the later stages, the start of missions 3 to 14, and the credits.

**Not played yet:** stages 3 and 5 to 14 in normal play, two-player, a stage in Free Mode, and anything on a real PlayStation 2. On a real
console, check the subtitled movies and the stage briefings first.

**Doubtful wording:** about 40 ambiguous lines, and some staff and enemy names that are best guesses. They are listed in
[docs/coverage.md](docs/coverage.md#wording-to-recheck).

[CHANGELOG.md](CHANGELOG.md) lists every version.
