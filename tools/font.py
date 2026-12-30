"""English VWF: atlas for the 512x256 RGBA5551 page (file 1, texture ascii02) + metrics + preview.
Source font: Noto Sans JP (SIL OFL 1.1), as installed with Windows. usage: font.py  -> work/font/*"""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parents[1]
TTF = r'C:\Windows\Fonts\NotoSansJP-VF.ttf'
SIZE, WGHT, CELL, W, H = 20, 560, 24, 512, 256
BASE = 19                       # baseline row inside the 24px cell
EXTRA = '…—–“”‘’éèêëáàâäíîïóôöúûüçñÉνΖ°×·♪○△□'   # codes 0x80+
CHARS = [chr(c) for c in range(0x20, 0x7f)]+['\x7f']+list(EXTRA)
CODE = {c: 0x20+i for i, c in enumerate(CHARS)}
def font(size=SIZE, wght=WGHT):
    f = ImageFont.truetype(TTF, size); f.set_variation_by_axes([wght]); return f
def glyph(f, c):
    """-> (24xN RGBA uint8, advance) ; white fill, 1px dark outline, 1-bit alpha"""
    S = 4
    big = Image.new('L', (48*S, CELL*S)); d = ImageDraw.Draw(big)
    fb = font(SIZE*S); d.text((8*S, BASE*S), c, font=fb, fill=255, anchor='ls')
    cov = np.asarray(big.resize((48, CELL), Image.BOX)).astype(float)/255
    core = cov > .22
    p = np.pad(core, 1); out = np.zeros_like(p)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): out |= np.roll(np.roll(p, dy, 0), dx, 1)
    out = out[1:-1, 1:-1]
    val = np.where(core, np.clip(90+cov*190, 0, 255), 0).astype(np.uint8)
    a = np.zeros((CELL, 48, 4), np.uint8); a[..., :3] = val[..., None]; a[..., 3] = out*128
    xs = np.where(out.any(0))[0]; adv = fb.getlength(c)/S
    if len(xs) == 0: return a[:, :1], round(adv), 0
    x0, x1 = xs[0], xs[-1]+1
    return a[:, x0:x1], max(1, round(adv)), int(x0)-8
def build():
    f = font(); at = np.zeros((H, W, 4), np.uint8); met = {}; x = y = 0
    for c in CHARS:
        g, adv, xo = (np.zeros((CELL, 1, 4), np.uint8), 0, 0) if c == '\x7f' else glyph(f, c)
        w = g.shape[1] if g[..., 3].any() else 0
        if x+w+1 > W: x = 0; y += CELL
        if w: at[y:y+CELL, x:x+w] = g
        met[c] = dict(u=x, v=y, w=w, adv=adv, xo=xo); x += w+1
    assert y+CELL <= H
    return at, met
def table(met):
    """8-byte entries: u16 u, u16 v, u8 w, u8 adv, s8 xo, 0"""
    return b''.join(struct.pack('<HHBBbB', *(met[c][k] for k in ('u', 'v', 'w', 'adv', 'xo')), 0) for c in CHARS)
_met = None
def metrics():
    global _met
    if _met is None: _met = json.loads((ROOT/'work/font/metrics.json').read_text('utf8'))
    return _met
def width(s): m = metrics(); return sum(m[c]['adv'] for c in s)
def encode(s):
    out = bytearray()
    for c in s: out.append(10 if c == '\n' else CODE[c])
    return bytes(out)
def render(im, x, y, s):
    """paste text as the game draws it (x restarts at each newline, 24px lines)"""
    at = Image.open(ROOT/'work/font/atlas.png'); m = metrics(); cx = x
    for c in s:
        if c == '\n': cx = x; y += 24; continue
        g = m[c]
        if g['w']:
            t = at.crop((g['u'], g['v'], g['u']+g['w'], g['v']+CELL)); im.paste(t, (cx+g['xo'], y), t)
        cx += g['adv']
    return im
if __name__ == '__main__':
    at, met = build(); b = at.copy(); b[..., 3] = np.minimum(b[..., 3].astype(int)*2, 255)
    Image.fromarray(b, 'RGBA').save(ROOT/'work/font/atlas.png'); np.save(ROOT/'work/font/atlas.npy', at)
    (ROOT/'work/font/metrics.json').write_text(json.dumps(met, ensure_ascii=False), 'utf8')
    (ROOT/'work/font/table.bin').write_bytes(table(met)); print(len(CHARS), 'glyphs', len(table(met)), 'bytes')
