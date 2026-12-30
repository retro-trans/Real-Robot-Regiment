"""Build the English image. usage: build.py [--quick] ; reads work/translation/en/*.json, work/gfx/*.png"""
import json, re, struct, sys, shutil, hashlib
from pathlib import Path
import numpy as np
import cdimage, font, vwf
from psxiso import Disc
from dat import D, chain
from ee import R, Mod
ROOT = Path(__file__).resolve().parents[1]; EN = ROOT/'work/translation/en'; SRC = ROOT/'work/source/script'
ORIG = ROOT/'Real Robot Regiment (Japan).bin'; TABLE = 0x1c2c70
VERSION = (ROOT/'VERSION').read_text().strip()
SLOT_END = 0x4ca800-0x487f80
log = []
def tr(name): import script; return script.composed(name)
def overlay(i):
    m = Mod(f'BINM/STG/STG{i:02d}/IMSTG{i:02d}.BIN'); b = bytearray(m.b); t = tr(f'IMSTG{i:02d}')
    rec = [r for r in json.loads((SRC/f'IMSTG{i:02d}.json').read_text('utf8')) if r['used']]
    todo = [(r, font.encode(t[r['id']])+b'\0') for r in rec if t.get(r['id'])]
    if not todo: return None
    spans = sorted((r['off'], (r['off']+r['size']+8) & ~7) for r, _ in todo); free = []
    for a, z in spans:
        if free and free[-1][1] >= a: free[-1][1] = max(z, free[-1][1])
        else: free.append([a, z])
    for a, z in spans: b[a:min(z, len(b))] = bytes(min(z, len(b))-a)
    for r, s in sorted(todo, key=lambda x: -len(x[1])):
        n = (len(s)+3) & ~3
        for f in free:
            if f[1]-f[0] >= n and f[0]+n <= len(m.b): o = f[0]; f[0] += n; break
        else: o = (len(b)+15) & ~15; b.extend(bytes(o+n-len(b)))
        b[o:o+len(s)] = s
        for p in r['refs']: struct.pack_into('<I', b, p, m.base+o)
    if len(b) > len(m.b): b.extend(bytes(-len(b) % 128)); log.append(f'{m.name} grew {len(m.b):#x}->{len(b):#x}')
    assert len(b) <= SLOT_END
    return bytes(b)
def message(idx, raw):
    t = tr('MSG'); rec = json.loads((SRC/f'MSG{idx}.json').read_text('utf8'))
    if not any(t.get(r['id']) for r in rec): return None
    o, = struct.unpack_from('<I', raw, 8); n = len(rec); out = bytearray(raw[o:o+4]); body = b''
    for r in rec:
        s = font.encode(t[r['id']]) if t.get(r['id']) else b''
        assert len(s) < 256, r['id']; h = bytearray.fromhex(r['hdr']); h[3] = len(s); out += h; body += s+b'\0'
    out += body+bytes(8)          # empty kanji list
    return raw[:12]+struct.pack('<I', len(out))+raw[16:o]+bytes(out)
def movsub_start(elf):
    """first free 16-byte boundary after the VWF block"""
    o = vwf.LIMIT-0x100000+0xc80
    while elf[o-1] == 0: o -= 1
    return ((o-0xc80+0x100000)+31) & ~15
def main():
    elf = bytearray((R/'SLPS_200.72').read_bytes()); vwf.apply(elf)
    import movsub; log.append(movsub.apply(elf, movsub_start(elf)))
    files = chain()[0]; new = {}
    # font page
    raw = bytearray(D[files[1][0]*2048:files[1][0]*2048+files[1][1]])
    import txd
    x = [x for x in txd.textures(raw) if x.name == 'ascii02'][0]
    a = np.load(ROOT/'work/font/atlas.npy').astype(np.uint16)
    v = (a[..., 0] >> 3) | (a[..., 1] >> 3) << 5 | (a[..., 2] >> 3) << 10 | np.where(a[..., 3] > 0, 0x8000, 0).astype(np.uint16)
    raw[x.off:x.off+x.w*x.h*2] = v.astype('<u2').tobytes(); new[1] = bytes(raw)
    for p in sorted(SRC.glob('MSG*.json')):
        i = int(p.stem[3:]); r = message(i, D[files[i][0]*2048:files[i][0]*2048+files[i][1]])
        if r: new[i] = r
    import gfx; log.append(f'{gfx.apply(new, files, D)} textures redrawn')
    for i, b in new.items():
        k, z, _ = files[i]; cap = (z+2047)//2048*2048
        assert len(b) <= cap, f'archive file {i} grew past its sectors: {len(b)} > {cap}'
        if len(b) > z: struct.pack_into('<I', elf, TABLE+i*16+12-0x100000+0xc80, len(b))
        if len(b) < cap: new[i] = b.ljust(cap, b'\0')
    out = ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin'
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists() or '--quick' not in sys.argv: shutil.copyfile(ORIG, out)
    disc = Disc(ORIG); fs = {n: (l, z) for n, l, z, _ in disc.files()}; ch = 0; end = disc.n
    ov = {f'BINM/STG/STG{i:02d}/IMSTG{i:02d}.BIN': overlay(i) for i in range(15)}
    with open(out, 'r+b') as f:
        f.truncate(disc.n*2352)
        ch += cdimage.patch(f, fs['SLPS_200.72'][0], bytes(elf))
        base = fs['RRR.DAT'][0]
        for i, b in new.items(): ch += cdimage.patch(f, base+files[i][0], b)
        for n, b in ov.items():
            if b is None: continue
            l, z = fs[n]; cap = (z+2047)//2048*2048
            if len(b) > cap:   # append behind the last sector and point the directory record there
                s = cdimage.fresh(end, b); f.seek(end*2352); f.write(s.tobytes()); log.append(f'{n} moved to sector {end}')
                ch += dirsize(f, disc, n, len(b), end)+len(s); end += len(s); continue
            ch += cdimage.patch(f, l, b.ljust(cap, b'\0'))
            if len(b) != z: ch += dirsize(f, disc, n, len(b))
        if end != disc.n:
            f.seek(16*2352+24); v = bytearray(f.read(2048)); struct.pack_into('<I', v, 80, end); struct.pack_into('>I', v, 84, end)
            ch += cdimage.patch(f, 16, bytes(v))
    out.with_suffix('.cue').write_text(f'FILE "{out.name}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
    print('\n'.join(log)); print('changed sectors', ch, out.name)
def dirsize(f, disc, name, size, lba=None):
    """update a directory record's size (and sector)"""
    d, z = struct.unpack_from('<I', disc.data(16), 158)[0], struct.unpack_from('<I', disc.data(16), 166)[0]
    parts = name.split('/')
    for q, part in enumerate(parts):
        b = disc.read(d, z); o = 0
        while True:
            n = b[o]
            if n == 0: o = (o//2048+1)*2048; continue
            if b[o+33:o+33+b[o+32]].decode('latin1').split(';')[0] == part: break
            o += n
        if q == len(parts)-1:
            f.seek((d+o//2048)*2352+24); s = bytearray(f.read(2048)); struct.pack_into('<I', s, o % 2048+10, size); struct.pack_into('>I', s, o % 2048+14, size)
            if lba: struct.pack_into('<I', s, o % 2048+2, lba); struct.pack_into('>I', s, o % 2048+6, lba)
            return cdimage.patch(f, d+o//2048, bytes(s))
        d, z = struct.unpack_from('<I', b, o+2)[0], struct.unpack_from('<I', b, o+10)[0]
if __name__ == '__main__': main()
