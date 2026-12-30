"""Redraws every Japanese texture in English. gfx.py [name-prefix...] writes before/after sheets to work/gfx/.
Fonts: Roboto Condensed Bold (Apache 2.0), Noto Serif JP and Noto Sans JP (SIL OFL 1.1)."""
import re, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import txd
import gfxtext as T
ROOT = Path(__file__).resolve().parents[1]; S = 4
RC, SERIF, SANS = str(ROOT/'tools/fonts/Roboto_Condensed-Bold.ttf'), str(ROOT/'tools/fonts/NotoSerifJP-VF.ttf'), r'C:\Windows\Fonts\NotoSansJP-VF.ttf'
WHITE, BLACK = (255, 255, 255), (0, 0, 0)
@lru_cache(None)
def font(p, px):
    f = ImageFont.truetype(p, px)
    if p == SERIF: f.set_variation_by_axes([900])
    if p == SANS: f.set_variation_by_axes([700])
    return f
SYM = '□△○×※ν'
def runs(s, p): return [(m.group(), SANS if m.group()[0] in SYM else p) for m in re.finditer(f'[{SYM}]+|[^{SYM}]+', s)]
def width(s, p, size): return sum(font(q, size*S).getlength(t)*(.86 if q == SANS and p == RC else 1) for t, q in runs(s, p))/S
def mask(size_wh, items):
    """coverage of text items [(text, fontpath, px, x, baseline, align, maxw, shear)] -> float array"""
    W, H = size_wh; out = np.zeros((H, W))
    for s, p, px, x, y, al, mw, sh in items:
        w = width(s, p, px); k = min(1, mw/w) if mw and w else 1
        big = Image.new('L', (int(w*S)+80*S, H*S)); d = ImageDraw.Draw(big); cx = 40*S
        for t, q in runs(s, p):
            z = int(px*S*(.86 if q == SANS and p == RC else 1)); d.text((cx, y*S), t, 255, font(q, z), anchor='ls', stroke_width=int(z*.028) if q == SANS and p == RC else 0); cx += font(q, z).getlength(t)
        x0 = x-(w*k if al == 'r' else w*k/2 if al == 'm' else 0)
        # output(x,y) <- input: undo squeeze, shift and slant around the baseline
        big = big.transform((W*S, H*S), Image.AFFINE, (1/k, sh/k, 40*S-x0*S/k-sh*y*S/k, 0, 1, 0), Image.BICUBIC)
        out = np.maximum(out, np.asarray(big.resize((W, H), Image.BOX)).astype(float)/255)
    return out
def fit(s, p, px, mw, floor=.78):
    """largest size <= px where the squeeze stays above floor"""
    while width(s, p, px)*floor > mw and px > 8: px -= .5
    return px
def grow(m, r):
    if r <= 0: return m
    im = Image.fromarray((np.clip(m*1.25, 0, 1)*255).astype(np.uint8)).resize((m.shape[1]*3, m.shape[0]*3), Image.BICUBIC)
    im = im.filter(ImageFilter.MaxFilter(2*round(r*3)+1)); return np.asarray(im.resize((m.shape[1], m.shape[0]), Image.BOX)).astype(float)/255
def paint(wh, items, fill=WHITE, line=BLACK, r=1.0):
    """text with outline on transparent -> uint8 RGBA (alpha 0..255)"""
    m = np.clip(mask(wh, items)*1.12, 0, 1); o = np.maximum(grow(m, r), m) if line else m
    f = np.zeros(m.shape+(3,))+np.array(fill, float) if not isinstance(fill, np.ndarray) else fill
    ln = np.array(line or fill, float); c = np.where(o[..., None] > 0, (f*m[..., None]+ln*(o-m)[..., None])/np.maximum(o, 1e-6)[..., None], ln)
    return np.dstack([np.clip(c, 0, 255), o*255]).astype(np.uint8)
def over(bg, fg):
    """composite text layer over an opaque/translucent RGBA (game alpha 0..128 in bg)"""
    a = fg[..., 3:].astype(float)/255; out = bg.astype(float); out[..., :3] = out[..., :3]*(1-a)+fg[..., :3]*a
    out[..., 3:] = out[..., 3:]*(1-a)+128*a; return out.astype(np.uint8)
def layer(fg): r = fg.copy(); r[..., 3] = (fg[..., 3].astype(int)*128+127)//255; return r
def rowmode(a, y0, y1, x0, x1, step=8):
    """flatten [y0:y1, x0:x1]: every row becomes its dominant colour (removes text from bars and boxes)"""
    a = a.copy(); rows = []
    for y in range(y0, y1):
        px = a[y, x0:x1]; ok = px[:, :3].min(1) < 185; px = px[ok] if ok.sum() > 4 else px
        q = px[:, :3].astype(int)//step; k = q[:, 0]*4096+q[:, 1]*64+q[:, 2]; v, n = np.unique(k, return_counts=True)
        rows.append(np.median(px[k == v[n.argmax()]], 0))
    rows = np.array(rows); e = np.pad(rows, ((2, 2), (0, 0)), mode='edge')
    a[y0:y1, x0:x1] = np.median(np.stack([e[j:j+len(rows)] for j in range(5)]), 0)[:, None]
    return a
def lines(s, x, y, px, pitch, p=RC, mw=None, al='l', sh=0): return [(t, p, fit(t, p, px, mw) if mw else px, x, y+i*pitch, al, mw, sh) for i, t in enumerate(s.split('\n'))]
def centered(s, wh, px, mw, p=RC, sh=0, al='m', x=None, two=None):
    """one or two lines, vertically centred by cap height"""
    n = s.count('\n')+1; px = px if n == 1 else (two or px*.62); z = min(fit(t, p, px, mw) for t in s.split('\n')); cap = z*.71; pitch = z*1.08
    top = (wh[1]-(cap+pitch*(n-1)))/2
    return [(t, p, z, wh[0]/2 if x is None else x, top+cap+i*pitch, al, mw, sh) for i, t in enumerate(s.split('\n'))]
# ---- one function per texture family: f(original RGBA, name, file) -> RGBA in game alpha, or None
def f_mc(a, n, i):
    k = n[5:]
    if k in ('n0', 'n1', 'y0', 'y1'):
        b = a.copy(); b[2:14, 8:56] = a[2:14, 7:8]; c = WHITE if k[1] == '1' else tuple(int(v) for v in a[2:14, 10:54, :3].reshape(-1, 3)[a[2:14, 10:54, :3].reshape(-1, 3).sum(1).argmax()])
        return over(b, paint((64, 16), [('YES' if k[0] == 'y' else 'NO', RC, 12, 32, 12.3, 'm', 44, 0)], c, None))
    if k not in T.MC: return None
    s = T.MC[k]; small = i == 4; px, pitch = (17, 24) if small else (21, 24)
    return layer(paint((512, 128), lines(s, 5, 17 if small else 18, px, pitch, mw=502)))
def f_copy(a, n, i):
    if n not in T.COPY: return None
    b = a.copy(); b[:, 44:] = a[1, 5]; dark = (40, 40, 40); m = paint((512, 32), [(T.COPY[n], SERIF, 22, 52, 24.5, 'l', 450, 0)], dark, None); return over(b, m)
def f_opt(a, n, i): return layer(paint((512, 64), lines(T.OPT[n], 5, 17, 18, 20, mw=500))) if n in T.OPT else None
def f_bgm(a, n, i):
    k = int(n[8:]); return layer(paint((512, 64), centered(T.BGM[k], (512, 64), 38, 496), r=1.6)) if k in T.BGM else None
def f_bgr(a, n, i):
    b = rowmode(a, 2, 14, 12, 500); return over(b, paint((512, 16), [('D-pad: choose a track          ○ button: play / stop', RC, 12.5, 256, 12.4, 'm', 470, 0)], WHITE, None))
def f_ser(a, n, i):
    b = rowmode(a, 6, 58, 6, 250); return over(b, paint((256, 64), lines('D-pad left/right: adjust volume\n○ button: test volume', 14, 27, 17, 21, mw=228), WHITE, None))
def prologue():
    H = 768; t = T.PROLOGUE; p = (H-10)/len(t)
    return layer(paint((512, H), [(s, RC, 15, 256, 13+k*p, 'm', 500, 0) for k, s in enumerate(t) if s], WHITE, BLACK, 1))
@lru_cache(None)
def _pro(): return prologue()
def f_pro(a, n, i): k = int(n[1:])-1; return _pro()[k*256:k*256+256]
def f_enemy(a, n, i):
    k = int(n[5:]); return layer(paint((128, 16), [(T.ENEMY[k], RC, 14.5, 2, 12.6, 'l', 124, 0)])) if k in T.ENEMY else None
def f_stage(a, n, i):
    y = np.arange(64)[:, None]; t = np.clip((y-12)/40, 0, 1); hi, mid, lo = np.array([245, 250, 255.]), np.array([110, 170, 215.]), np.array([225, 235, 245.])
    g = np.where(t < .5, hi+(mid-hi)*(t*2), lo+(hi-lo)*((t-.5)*2)); g = np.broadcast_to(g[:, None, :], (64, 512, 3)).copy()
    s = T.STAGE[int(n[1:3])]; return layer(paint((512, 64), centered(s, (512, 64), 46, 490, SERIF), g, BLACK, 2.4))
def f_map(a, n, i):
    s = T.MAP[int(n[5:])]
    if not s: return None
    b = a.copy(); b[17:47, 17:239] = [1, 0, 0, 0]; m = mask((256, 64), centered(s, (256, 64), 30, 204)); m = np.clip(m*1.1, 0, 1)
    g = np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))).astype(float)/255; v = np.maximum(m, g*.55)[..., None]
    lay = np.concatenate([np.array([221, 49, 0])*np.clip(v*1.3, 0, 1), 82*v], 2); return np.maximum(b, lay.astype(np.uint8))
def slant(s, wh=(256, 64)): n = s.count('\n'); return layer(paint(wh, centered(s, wh, 42, 236, sh=.2, al='l', x=6, two=27), (232, 232, 232), BLACK, 1.8))
def f_place(a, n, i): k = int(n[6:]); return slant(T.PLACE[k]) if k in T.PLACE else None
def f_bnp(a, n, i): s = T.BNP[int(n[5:])]; return None if a.shape[:2] != (64, 256) else slant(s.replace('\n', ' ') if i == 252 else s)   # ranking rows have room for one line
def f_unit(a, n, i):
    """shown at half height: draw in 128x32 proportions, then stretch"""
    h = a.shape[0]; s = T.UNITS[int(n[6:])]; s = s if 'Zero' in s else s.replace('\n', ' '); W, H = 128*3, 32*3
    big = paint((W, H), centered(s, (W, H), 25*3, 122*3, two=15.5*3), WHITE, (0, 74, 173), 3.4)
    return layer(np.asarray(Image.fromarray(big, 'RGBA').resize((128, h), Image.LANCZOS)))
def f_pill(a, n, i):
    s = {'cs_ok': 'Deploy this team?', 'cs_pn_go': 'JOINING UNITS', 'cs_pn_su': 'SORTIE UNITS'}[n]; b = rowmode(a, 6, 26, 8, 120)
    return over(b, paint((128, 32), centered(s, (128, 32), 17, 108), WHITE, None))
def f_namepl(a, n, i):
    """20 rows of 12.8 px, drawn row by row with filtering: the two pixel lines at every row edge must stay empty or they show in the next name"""
    edge = lambda k: int(np.floor(k*12.8-.5))                       # edge(k), edge(k)+1 are sampled by both rows
    o = paint((128, 256), [(s.replace('\n', ' '), RC, 10.4, 2, edge(k)+10, 'l', 124, 0) for k, s in enumerate(T.UNITS)], r=.8)
    for k in range(1, 20): o[edge(k):edge(k)+2, :, 3] = 0
    return layer(o)
def f_spirit(a, n, i): return layer(paint((64, 16), [('SPIRIT UP', RC, 14, 32, 12.6, 'm', 60, 0)]))
def f_title(a, n, i): return over(np.full_like(a, 0)+np.array([0, 0, 0, a[0, 0, 3]], np.uint8), paint((128, 32), centered('STAFF' if n == 'staff' else 'CAST', (128, 32), 30, 120), WHITE, None))
def f_logo(a, n, i):
    b = a.copy(); b[40:122] = a[0, 0]; h, c = {'rogo02': ('Planning and Sales', 'Banpresto Co., Ltd.'), 'rogo01': ('Production', 'WAVEDGE Co., Ltd.')}[n]
    return over(b, paint((256, 256), [(h, RC, 18, 128, 65, 'm', 240, 0), (c, RC, 25, 128, 109, 'm', 240, 0)], WHITE, None))
def rule(a):
    """rows of the long horizontal rules in a credits texture"""
    w = a[..., :3].min(2) > 45; r = [y for y in range(a.shape[0]) if w[y].sum() > 190]; return [y for k, y in enumerate(r) if k == 0 or y-r[k-1] > 3]
def f_staff(a, n, i):
    ys = rule(a); sec = T.STAFF[int(n[2:4])]; assert len(ys) == len(sec), (n, ys); right = int(n[2:4]) >= 8
    b = np.zeros_like(a); b[..., 3] = a[..., 3].max() if a[0, 0, 3] else 0; its = []; im = Image.new('L', (256*S, 256*S)); d = ImageDraw.Draw(im)
    for k, (y, (h, names)) in enumerate(zip(ys, sec)):
        x = 60 if right else 10; mw = 244-x; end = ys[k+1]-20 if k+1 < len(ys) else 256; pitch = min(27, (end-y-6)/len(names))
        d.rectangle((0 if right else 8*S, y*S, 246*S if right else 255*S, y*S+S+1), 235); c = 242 if right else 8; d.ellipse(((c-3)*S, (y-2.5)*S, (c+3)*S, (y+3.5)*S), 255)
        its.append((h, RC, fit(h, RC, 16, mw), x, y-5, 'l', mw, 0)); its += [(t, RC, 22, x, y+24+j*pitch, 'l', mw, 0) for j, t in enumerate(names)]
    m = np.maximum(mask((256, 256), its), np.asarray(im.resize((256, 256), Image.BOX)).astype(float)/255); b[..., :3] = (np.clip(m*1.1, 0, 1)*255)[..., None]
    if not a[0, 0, 3]: b[..., 3] = 0
    if b[..., 3].max() == 0: b[..., 3] = (m > .2)*128
    return b
def f_cast(a, n, i):
    if n not in T.CAST: return None
    who, by = T.CAST[n]; y = rule(a)[0]; w = a[..., :3].min(2) > 90; names = np.where(w[y+6:].any(0))[0]; x = max(4, int(names[0])); b = a.copy(); op = a[0, 0, 3] > 0
    b[:] = [0, 0, 0, 128 if op else 0]; b[y:y+2] = a[y:y+2, 120:121]; im = Image.new('L', (256*S, 64*S)); d = ImageDraw.Draw(im); c = 250 if n[-1] == '0' else 14
    d.ellipse(((c-3)*S, (y-2.5)*S, (c+3)*S, (y+3.5)*S), 255); im = np.asarray(im.resize((256, 64), Image.BOX)); b[im > 90] = [255, 255, 255, 128]
    fg = paint((256, 64), [(who, RC, 19, x, y-6, 'l', 250-x, 0), (by, RC, 25, x, y+27, 'l', 250-x, 0)], WHITE, None if op else BLACK); return over(b, fg) if op else np.where(fg[..., 3:] > 100, layer(fg), b)
def text_on(b, items, col=WHITE, shadow=True):
    wh = (b.shape[1], b.shape[0]); fg = paint(wh, items, col, None)
    if shadow: sh = np.roll(np.roll(fg, 1, 0), 1, 1); sh[..., :3] = 0; sh[..., 3] = sh[..., 3]*.55; b = over(b, sh)
    return over(b, fg)
def bars(a):
    """move bars of a command chart: [(y0, y1, x0)]"""
    q = a[..., :3].astype(int); blue = (q[..., 2]-q[..., 0] > 90) & (q[..., 2] > 110); org = (q[..., 0] > 200) & (q[..., 2] < 90) & (q[..., 1] > 110) & (q[..., 1] < 190)
    m = blue | org; r = []
    for y in range(109, 350, 24):
        t = m[y+1:y+3]
        if t[:, 200:256].mean() < .5: break
        r.append((y, y+18, 81 if y < 145 else 33 if t[:, 44:78].mean() > .5 else 81 if t[:, 90:108].mean() > .5 else 113))
    return r
def f_chart(a, n, i):
    k = int(n[2:]); mv, sp, trig, shoot = T.CC[k]; b = rowmode(a, 56, 90, 92, 262); bs = bars(a); assert len(bs) == len(mv)+2, (n, len(bs), len(mv)+2, bs)
    dark = (30, 30, 30); w1 = []; g = []
    w1.append((T.UNITS[k].replace('\n', ' '), RC, fit(T.UNITS[k].replace('\n', ' '), RC, 30, 164), 92, 83, 'l', 164, 0))
    for (y0, y1, x0), (inp, move) in zip(bs, [('×', 'Guard'), ('×+□', 'Quick Escape')]+mv):
        b = rowmode(b, y0, y1, x0+5, 259); b[y0+4:y1-4, x0+2:x0+6] = b[y0+4:y1-4, 100+x0:101+x0]; b[y0+4:y1-4, 258:263] = b[y0+4:y1-4, 100+x0:101+x0]; c = (y0+y1)/2+5.4; wi = width(inp, RC, 15); wm = width(move, RC, 15.5); room = 255-x0-8
        if x0 > 70: w1 += [(inp, RC, 15, x0+8, c, 'l', 34, 0), (move, RC, 15.5, x0+44, c, 'l', 255-x0-46, 0)]
        else:
            col = 92 if wi < 84-x0 else x0+16+wi; q = min(1, room/(col-x0-8+wm)); s = max(.74, q); col = x0+8+(col-x0-8)*q if q < 1 else col
            w1 += [(inp, RC, 15, x0+8, c, 'l', col-x0-16, 0), (move, RC, 15.5, col, c, 'l', 256-col, 0)]
    # right column
    for y0, y1, x0, x1 in ((89, 106, 309, 430), (113, 130, 309, 430), (137, 184, 312, 474), (160, 184, 288, 474), (194, 306, 348, 474), (218, 306, 288, 474), (198, 217, 313, 326)): b = rowmode(b, y0, y1, x0, x1)
    w1 += [('Ride Change', RC, 15, 311, 103, 'l', 118, 0), ('Formation (uses 20 Spirit)', RC, 15, 311, 126.5, 'l', 119, 0), ('Special Attack (uses 150 Spirit)', RC, 15.5, 313, 156, 'l', 160, 0), (sp, RC, 16.5, 302, 177, 'l', 170, 0),
           ('+', RC, 15, 319.5, 213, 'm', 12, 0), ('Regiment Attack (needs 50 Spirit)', RC, 14.5, 348, 213, 'l', 127, 0), ('Regiment Trigger', RC, 15.5, 294, 234, 'l', 175, 0), (trig, RC, 15.5, 304, 253, 'l', 168, 0), ('Regiment Shoot', RC, 15.5, 294, 275, 'l', 175, 0), (shoot, RC, 15.5, 304, 294, 'l', 168, 0)]
    b[320:388, 327:472] = b[318, 400]
    for y, s in ((335, 'Usable at any Spirit level'), (358, 'Requires 75 Spirit or more'), (381, 'Requires 150 Spirit or more')): g.append((s, RC, 15.5, 330, y-.5, 'l', 142, 0))
    b = rowmode(b, 449, 488, 40, 474); w1 += [("Press left/right on the D-pad to view other units' command charts.", RC, 16, 257, 467, 'm', 440, 0), ('Press the × button to return to the pause menu.', RC, 16, 257, 485, 'm', 440, 0)]
    im = Image.fromarray(b[..., :3]); d = ImageDraw.Draw(im); d.rounded_rectangle((279, 65, 443, 81), 6, (250, 250, 250)); d.rounded_rectangle((34, 372, 262, 390), 7, (250, 250, 250)); b = np.dstack([np.asarray(im), b[..., 3]])
    g += [('※ Buttons shown are the default settings.', RC, 13.5, 361, 77.5, 'm', 156, 0), ('"+": press together     "·": press after the previous button', RC, 13.5, 148, 385.5, 'm', 220, 0)]
    return text_on(text_on(b, w1), g, dark, False)
RULES = [(r'opmc_(m\d\d|[ny][01])$', f_mc), (r'copy\d$', f_copy), (r'optmes\d\d$', f_opt), (r'opsm_bgn\d\d$', f_bgm), (r'opsm_bgr$', f_bgr), (r'opsm_ser$', f_ser), (r'p0[123]$', f_pro), (r'enpnl\d\d$', f_enemy), (r's\d\dpnl$', f_stage),
 (r'i_tp_\d\d$', f_map), (r'i_pan_\d\d$', f_place), (r'b_np_\d\d$', f_bnp), (r'cs_np_\d\d$', f_unit), (r'cs_(ok|pn_go|pn_su)$', f_pill), (r'namepl$', f_namepl), (r'pnl10$', f_spirit), (r'(staff|cast)$', f_title), (r'rogo0[12]$', f_logo), (r'st\d\d_n$', f_staff), (r'ca\d\dn\d\d$', f_cast), (r'cc\d\d$', f_chart)]
def store(raw, x, a):
    if x.depth == 32: raw[x.off:x.off+x.w*x.h*4] = a.astype(np.uint8).tobytes()
    elif x.depth == 16:
        v = np.minimum((a[..., :3].astype(np.uint16)+4) >> 3, 31); v = v[..., 0] | v[..., 1] << 5 | v[..., 2] << 10 | np.where(a[..., 3] >= 50, 0x8000, 0).astype(np.uint16)
        raw[x.off:x.off+x.w*x.h*2] = v.astype('<u2').tobytes()
    else:      # 8 bit + palette: requantise, palette stored in the console's swizzled order
        im = Image.fromarray(a[..., :3].astype(np.uint8)).quantize(256, Image.MEDIANCUT, dither=Image.NONE); q = np.zeros((256, 4), np.uint8)
        c = np.array(im.getpalette(), np.uint8).reshape(-1, 3); q[:len(c), :3] = c; q[:, 3] = 128; assert a[..., 3].min() > 0
        raw[x.off:x.off+x.w*x.h] = np.asarray(im).astype(np.uint8).tobytes(); n = x.hdr[13]; o = x.off+x.hdr[12]; q = txd.clut_unswizzle(q)
        if n == 512: v = (q[:, :3].astype(np.uint16)+4 >> 3).clip(0, 31); q = (v[:, 0] | v[:, 1] << 5 | v[:, 2] << 10 | 0x8000).astype('<u2')
        assert len(q.tobytes()) == n; raw[o:o+n] = q.tobytes()
def textures(files, D, sel=()):
    for i, (k, z, _) in enumerate(files):
        b = D[k*2048:k*2048+z]
        if b[:4] != b'\x16\0\0\0': continue
        for x in txd.textures(b):
            f = next((f for p, f in RULES if re.match(p, x.name)), None)
            if f and (not sel or x.name.startswith(sel)):
                a = txd.decode(b, x); r = f(a, x.name, i)
                if r is not None: assert r.shape == a.shape, x.name; yield i, x, a, r
def _one(job):
    i, name, a = job; f = next(f for p, f in RULES if re.match(p, name)); return f(a, name, i)
def apply(new, files, D):
    """draw everything (6 processes) and cache by tool, text and source texture"""
    import hashlib
    from concurrent.futures import ProcessPoolExecutor
    tag = b''.join((ROOT/'tools'/n).read_bytes() for n in ('gfx.py', 'gfxtext.py', 'txd.py')); cache = ROOT/'work/gfx/cache'; cache.mkdir(parents=True, exist_ok=True); jobs = []; done = []; keep = set()
    for i, (k, z, _) in enumerate(files):
        b = D[k*2048:k*2048+z]
        if b[:4] != b'\x16\0\0\0': continue
        for x in txd.textures(b):
            if any(re.match(p, x.name) for p, _ in RULES):
                a = txd.decode(b, x); c = cache/(hashlib.sha1(tag+x.name.encode()+bytes([i == 4, i == 252])+a.tobytes()).hexdigest()+'.npy'); keep.add(c.name)
                if c.exists(): done.append((i, x, np.load(c)))
                else: jobs.append((i, x, a, c))
    if jobs:
        for old in cache.glob('*.npy'):
            if old.name not in keep: old.unlink()
        with ProcessPoolExecutor(6) as ex:
            for (i, x, a, c), r in zip(jobs, ex.map(_one, [(i, x.name, a) for i, x, a, _ in jobs], chunksize=4)): r = np.zeros(0, np.uint8) if r is None else r; np.save(c, r); done.append((i, x, r))
    n = 0
    for i, x, r in done:
        if not r.size: continue
        if not isinstance(new.get(i), bytearray): new[i] = bytearray(new.get(i) or D[files[i][0]*2048:files[i][0]*2048+files[i][1]])
        store(new[i], x, r); n += 1
    return n
if __name__ == '__main__':
    from dat import D, chain
    out = ROOT/'work/gfx'; out.mkdir(exist_ok=True); sel = tuple(sys.argv[1:]); L = []; seen = set()
    for i, x, a, r in textures(chain()[0], D, sel):
        k = (x.name, i == 4)
        if k in seen: continue
        seen.add(k); L.append((x.name, a, r))
    w = max(a.shape[1] for _, a, _ in L)+6; two = w < 300; cols = (4 if w < 140 else 2) if two else 1; W = cols*w*2; rows = []; y = 0; cx = 0; hh = 0; pos = []
    for n, a, r in L:
        if cx == cols: cx = 0; y += hh+12; hh = 0
        pos.append((cx*w*2, y)); hh = max(hh, a.shape[0]); cx += 1
    im = Image.new('RGBA', (W, y+hh+12), (70, 70, 110, 255)); d = ImageDraw.Draw(im)
    for (n, a, r), (px, py) in zip(L, pos): d.text((px, py), n, 'yellow'); im.alpha_composite(txd.png(a), (px, py+11)); im.alpha_composite(txd.png(r), (px+w, py+11))
    im.convert('RGB').save(out/('_'.join(sel or ('all',))+'.png')); print(len(L), 'textures', im.size)
