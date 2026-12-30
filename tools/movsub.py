"""Movie subtitle overlay. Draws cues from work/translation/en/subtitles/movies.en.json into each decoded
RGBA32 frame (16x16 macroblock columns) right before the player queues it for display.
Hooks: 0x152D04 (open movie -> remember which), 0x156744 (frame ready). Lives behind the VWF code."""
import json, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from vwf import asm, LIMIT
import font
ROOT = Path(__file__).resolve().parents[1]
CUES = ROOT/'work/translation/en/subtitles/movies.en.json'
NAMES = ['RRR_OP', 'EVT_03', 'EVT_06', 'EVT_08', 'EVT_09', 'EVT_13', 'EVT_16', 'EVT_19', 'EVT_20', 'EVT_21', 'EVT_24', 'EVT_25']
TABLE = 0x1c5980; OPEN_CALL, OPEN = 0x152d04, 0x153360; READY_CALL, READY = 0x156744, 0x156ab0
ROWS, TOP, FPS, SPACE = 22, 390, 30, 7
def glyph(ch):
    f = font.font(21, 660); w = max(1, round(f.getlength(ch))); im = Image.new('L', (w+4, 40)); ImageDraw.Draw(im).text((2, 4), ch, 255, f)
    a = np.asarray(im); x = np.where(a.max(0) > 110)[0]; im = im.crop((x[0], 0, x[-1]+1, 40))
    if im.width > 16: im = im.resize((16, 40), Image.LANCZOS)
    a = np.asarray(im) > 120
    if ch in 'i!?':      # keep the dot visibly apart (two clear rows)
        r = a.any(1); y = np.where(r)[0]; gap = [k for k in range(y[0], y[-1]) if not r[k]]
        k = gap[0] if gap else (y[0]+3 if ch == 'i' else y[-1]-3); a = a.copy()
        if ch == 'i': a[k+1 if gap else k] = a[k] = False; a[k+len(gap)] = False
        else: a[k] = a[k-1] = False
    return a
def build(base):
    cues = json.loads(CUES.read_text('utf8')); chars = sorted({c for v in cues.values() for *_, t in v for c in t} - {' '})
    g = {c: glyph(c) for c in chars}; y0 = min(np.where(a.any(1))[0][0] for a in g.values()); y1 = max(np.where(a.any(1))[0][-1] for a in g.values())
    assert y1-y0 < ROWS, (y0, y1)
    gl = struct.pack(f'<{ROWS+1}H', SPACE, *[0]*ROWS)
    for c in chars:
        a = g[c][y0:y0+ROWS]; gl += struct.pack(f'<{ROWS+1}H', a.shape[1]+2, *[sum(0x8000 >> i for i in range(a.shape[1]) if r[i]) for r in a])
    code = {' ': 1, **{c: i+2 for i, c in enumerate(chars)}}; strs = b''; rec = []
    for n, v in cues.items():
        last = 0
        for s, e, t in v:
            assert last <= s < e, (n, s); last = e
            w = sum(SPACE if c == ' ' else g[c].shape[1]+2 for c in t); assert w < 580, t
            rec.append((NAMES.index(n), round(s*FPS), round(e*FPS), (640-w)//2, len(strs))); strs += bytes(code[c] for c in t)+b'\0'
    n = len(asm(source(0x140000, 0x140000, 0x140000, 0x140000), base)); cur = (base+n+3) & ~3; ct = cur+4; st = ct+10*(len(rec)+1); gt = (st+len(strs)+1) & ~1
    out = asm(source(cur, ct, st, gt-2*ROWS-2), base).ljust(cur-base, b'\0')+struct.pack('<i', -1)
    out += b''.join(struct.pack('<5H', *r) for r in rec)+b'\xff'*10+strs; out = out.ljust(gt-base, b'\0')+gl
    return out, len(rec), cur
def la(r, a): return f'lui ${r}, {a >> 16:#x}\nori ${r}, ${r}, {a & 0xffff:#x}\n'
def source(cur, ct, st, gt):
    return f"""
{la('v1', TABLE)}
subu $v1, $a0, $v1
sra $v1, $v1, 4
{la('v0', cur)}
j {OPEN:#x}
sw $v1, 0($v0)
{la('v0', cur)}
lw $t0, 0($v0)
lw $t1, 8($fp)
{la('t2', ct-10)}
find: addiu $t2, $t2, 10
lhu $v0, 0($t2)
lhu $v1, 2($t2)
lhu $a1, 4($t2)
ori $a2, $zero, 0xffff
beq $v0, $a2, out
nop
bne $v0, $t0, find
slt $v1, $t1, $v1
bnez $v1, find
slt $a1, $t1, $a1
beqz $a1, find
nop
lw $a2, 0($a0)
lw $v0, 8($a0)
sll $v0, $v0, 3
addu $a2, $a2, $v0
lw $a2, 0($a2)
lui $v0, 0x2000
or $a2, $a2, $v0
lui $a3, 0x8000
ori $t0, $zero, 0
pass: sltiu $v0, $t0, 8
bnez $v0, black
addiu $v1, $t0, 0
lui $a3, 0x80f0
ori $a3, $a3, 0xf0f0
addiu $v1, $zero, 4
b go
nop
black: sltiu $v0, $t0, 4
bnez $v0, go
nop
addiu $v1, $v1, 1
go: ori $v0, $zero, 3
divu $zero, $v1, $v0
lhu $t7, 6($t2)
lhu $t6, 8($t2)
{la('v0', st)}
addu $t6, $t6, $v0
mfhi $v0
mflo $v1
addu $t7, $t7, $v0
addiu $t7, $t7, -1
addiu $t5, $v1, {TOP-1}
char: lbu $t8, 0($t6)
beqz $t8, next
addiu $t6, $t6, 1
addiu $t9, $zero, {2*ROWS+2}
multu $t8, $t9
mflo $t9
{la('v0', gt)}
addu $t9, $t9, $v0
sll $t3, $t5, 6
addu $t3, $t3, $a2
ori $t4, $zero, {ROWS}
lhu $t8, 0($t9)
row: lhu $v0, 2($t9)
move $v1, $t7
bit: beqz $v0, rowend
andi $a1, $v0, 0x8000
beqz $a1, skip
sra $a1, $v1, 4
sll $at, $a1, 3
subu $a1, $at, $a1
sll $a1, $a1, 12
andi $at, $v1, 15
sll $at, $at, 2
addu $a1, $a1, $at
addu $a1, $a1, $t3
sw $a3, 0($a1)
skip: sll $v0, $v0, 1
andi $v0, $v0, 0xffff
b bit
addiu $v1, $v1, 1
rowend: addiu $t4, $t4, -1
addiu $t3, $t3, 64
bnez $t4, row
addiu $t9, $t9, 2
b char
addu $t7, $t7, $t8
next: addiu $t0, $t0, 1
sltiu $v0, $t0, 9
bnez $v0, pass
nop
out: j {READY:#x}
nop
"""
def apply(elf, start):
    o = lambda a: a-0x100000+0xc80
    blob, n, cur = build(start); assert start+len(blob) <= LIMIT, f'subtitles overflow by {start+len(blob)-LIMIT}'
    assert not any(elf[o(start):o(start)+len(blob)]); elf[o(start):o(start)+len(blob)] = blob
    ready = start+32
    for call, old, new in ((OPEN_CALL, OPEN, start), (READY_CALL, READY, ready)):
        assert struct.unpack_from('<I', elf, o(call))[0] == 3 << 26 | old >> 2; struct.pack_into('<I', elf, o(call), 3 << 26 | new >> 2)
    return f'subtitles: {n} cues, {len(blob)} bytes, {LIMIT-start-len(blob)} free'
