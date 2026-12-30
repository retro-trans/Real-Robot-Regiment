# Technical notes (SLPS-20072, VER 1.02, PS2 CD, single MODE2/2352 track)
Source: `Real Robot Regiment (Japan).bin` md5 d4141a78207e1fc913655b36172078cb, sha1 daf0a672bde6fb282b9e8ca37feeb158e08d1f73. Read-only.

## Files
- `SLPS_200.72` ELF: file offset 0xC80 = VA 0x100000 (size 0xD8280), stripped. `BINM/**.BIN` = Metrowerks "MWo3" overlays; the 0x80 header is part of the image, VA = header[2] + file offset.
  Slots: 0x224080 (game/menus), 0x484D00 (stgXX/pdXX), 0x487F80..0x4CA800 (SxxAyy / IMSTGxx). IMSTG overlays have bss 0, so they may grow up to the slot end.
- `RRR.DAT`: 721 contiguous files; table at VA 0x1C2C70 (entry of file 0), 16 bytes each {0, ptr, sector, size} (`tools/dat.py`). Loader 0x133440.
- Textures: RenderWare 3.0.4 TXD, plain RGBA32 / RGBA5551 / a few CLUT8 (`tools/txd.py`). PNG dump of all textures: `work/source/tex/<file>_<n>_<name>.png`, sheets `work/source/gal/`.
- `MOV/*.PSS` 12 movies.

## Text system
- Draw call 0x14C040(a0 auto-advance time, a1 x, a2 y (field lines), a3 string). Briefing x=0x18 y=0xAB; missions x=0xD y=0xAA (GAME.BIN 0x22999C). Per-frame task 0x14C120: s0=obj+0x1C: +0 x, +2 y, +8 str, +0xC shown count (signed byte), +0xD drawn count (>=100 ends typing).
- Sprite struct for 0x12BD90: +0 tex, +4 z 0.1, +8 rgba, +C x, +10 y, +14 w, +18 h (field), +1C 1, +20 UVx4, +40 1, +44/46 h 1, +48 h 3, +4A h 1.
- Original: SJIS switch 0x14B070 -> glyph buffer 0x21BA40 (128 max), 21px pitch, 27 per line. Font pages: 0 symbols (ascii01), 1 kana (ascii02 512x256), 2 per-stage kanji. Tex ptrs 0x1E2FF0/F4/F8.
- Patch (`tools/vwf.py`): 0x14B070..0x14C03F replaced by ASCII counter + proportional draw loop + metrics; kana page replaced by English atlas (`tools/font.py`, Noto Sans JP, SIL OFL 1.1). Typewriter = 2 letters/frame, max 198 letters.
- EE short-loop bug: keep loops > 6 instructions.
- Briefings: compiled scenes, strings referenced by pointer words in IMSTGxx data. Missions: RRR.DAT files 268..313 = {16, txdsize, textoff, textsize}, TXD (kanji page), then {02 01, u16 n, n*8 records (byte 2 = portrait id, byte 3 = length), strings NUL separated, u8 kanjilen + 3, kanji list}.

## Emulator
`tools/emu.py` (headless PCSX2, needs the .bin, not .cue). States in work/emu: t1 title before menu, t2 loading of stage 0 briefing, d1 first briefing line.

## Image text to translate (RRR.DAT file.texture)
1 font; 3,4,8 memory card messages; 10 option help; 12 BGM titles + sound help; 13 prologue p01-p03; 80-125 enemy names; 126-138 stage name panels; 139 map labels; 251 staff roll; 252 ranking stage names; 254 result unit names; 255.28 "Spirit UP"; 265 stage/unit names, sortie panels; 464-517 i_pan_XX location titles; 518-537 command charts cc00-19; 0,6,253 logo (keep Japanese title art or add nothing: already has REAL ROBOT REGIMENT).

## Main state machine
Halfword 0x1F1800 = state: 1 opening, 11/12 title, 20 briefing, 23 unit select, 25/70 cutscene or movie, 73 mission load, 80 mission, 105 scenes after a battle, 107 credits, 200 continue, 300 name entry. 0x1F1904 stage, 0x1F1906 part, 0x1F196D route, 0x1F1804 bit 0x10 drawing off / 0x20 on. Handler of the title menu choice: 0x1436DC. Overlay table 0x1C5A40 (IMSTG00 record 0x1C5F50).

## Movies and subtitles (`tools/movsub.py`)
Player 0x152BF0, per-frame decode 0x1565A0. The call at 0x156744 is hooked; the hook blends pre-rendered lines into the decoded RGBA32 640x448 frame (16x16 tiles, column order) through uncached writes. Cue table and glyphs share the freed layout function area (86 bytes left). Movie files are untouched. Skipping a movie during a cue returns to the title normally.

## Disc layout
IMSTG01-14 no longer fit their sectors and moved behind the original end of the disc (sector 284292 on). Directory records and the volume size are updated. Enlarged archive files stay inside their own last sector; only the size in the table changes.

## Script strings in overlays
Strings of 16 bytes and more are 16-byte aligned, shorter ones (such as a lone "......") only 8-byte aligned. Records found in the 8-byte pass come last, so older IDs did not change. When the build frees Japanese text it must stop at the next 8-byte boundary, or it overwrites the following short string.
The game itself uses two left margins for briefing text (about 15 and 27 px); the original disc does the same.

## Units in a mission
Array 0x1E56F0, stride 0x648, 30 slots: +8 kind (0x10000000 player, 0x2x/0x3x enemy), +0x54C x, +0x554 z, +0x574 health, +0x576 max, +0x578/57A shield. Score 0x1F18F8.

## Result name list
Texture 254 `namepl` holds 20 names at a 12.8 px pitch, so the rows do not start on whole pixels. Leave the two rows at each boundary transparent, or the name below shows as specks.

## Choice menus
The cursor sprite sits at a fixed x. Options are part of the string and need a 10-space indent (40 px).

## Graphics
`tools/gfx.py` redraws by texture name, text in `tools/gfxtext.py`. `cs_np` unit names are shown at half height. `cc19` is an 8-bit palette texture. i_pan 43, 49 and 51 are "???" and stay.

## Real hardware: not tested
- Code and data stay inside the memory of functions and overlays the game already owned; no extra RAM is used.
- Subtitles add CPU work during movies (about one text line per frame, uncached). Headless PCSX2 shows no desync, but its timing is not exact. First thing to check on a console.
- A 190-letter box draws up to 190 sprites, more than the original 128. No slowdown seen in PCSX2.
- The image is 496 sectors longer than the original (about 63:17 instead of 63:11), still well within a 74-minute CD.
