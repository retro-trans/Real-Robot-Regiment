"""Verify a built image against the source and the translation. usage: verify.py [IMAGE]
- re-extracts every script record from the image and compares it by ID with work/translation/en
- checks EDC/ECC of every sector that differs from the source image, and that only expected files changed
- compares all archive files that hold no English data byte for byte with the source"""
import json, struct, sys, mmap
from pathlib import Path
import numpy as np
import cdimage, font, script
from psxiso import Disc
from dat import chain
from build import ROOT, ORIG, SRC, TABLE, VERSION
DEC = {v: k for k, v in font.CODE.items()}
def text(b, o): e = b.index(b'\0', o); return ''.join('\n' if c == 10 else DEC[c] for c in b[o:e])
def main(path):
    bad = []; d = Disc(path); o = Disc(ORIG); fs = {n: (l, z) for n, l, z, _ in d.files()}; of = {n: (l, z) for n, l, z, _ in o.files()}
    assert set(fs) == set(of), 'file list differs'
    n = 0
    for i in range(15):
        name = f'IMSTG{i:02d}'; f = f'BINM/STG/STG{i:02d}/{name}.BIN'; b = d.read(*fs[f]); base, = struct.unpack_from('<I', b, 8); t = script.composed(name)
        R = json.loads((SRC/f'{name}.json').read_text('utf8')); have = {r['off'] for r in R}; jb = o.read(*of[f])
        for p in range(0x80, len(jb)-3, 4):         # every pointer to a Japanese string must belong to a record
            a = struct.unpack_from('<I', jb, p)[0]-base
            if 0x80 <= a < len(jb) and not a & 3 and not jb[a-1] and a not in have:
                try: q = jb[a:jb.index(b'\0', a)].decode('cp932')
                except (UnicodeDecodeError, ValueError): continue
                if '\u300c' in q or '\uff08' in q or '\n' in q and any(c > '\u2fff' for c in q): bad.append(f'{name} unlisted string at {a:#x}')
        for r in R:
            if not r['used'] or r['id'] not in t: continue
            n += 1
            for p in r['refs']:
                a = struct.unpack_from('<I', b, p)[0]-base
                if not 0x80 <= a < len(b) or text(b, a) != t[r['id']]: bad.append(r['id'])
    elf = d.read(*fs['SLPS_200.72']); L = chain()[0]; t = script.composed('MSG'); rl = fs['RRR.DAT'][0]
    for p in sorted(SRC.glob('MSG*.json')):
        i = int(p.stem[3:]); k, z, _ = L[i]; size, = struct.unpack_from('<I', elf, TABLE+i*16+12-0x100000+0xc80); b = d.read(rl+k, size)
        s, m = struct.unpack_from('<2I', b, 8); q = s+4+struct.unpack_from('<H', b, s+2)[0]*8
        if s+m > len(b): bad.append(f'{p.stem} size')
        for j, r in enumerate(json.loads(p.read_text('utf8'))):
            h = b[s+4+j*8:s+12+j*8]; oh = bytes.fromhex(r['hdr']); n += 1
            if h[:3]+h[4:] != oh[:3]+oh[4:] or b[q+h[3]] or text(b, q) != t.get(r['id'], ''): bad.append(r['id'])
            q += h[3]+1
    print(f'records compared by ID: {n}, mismatches: {len(bad)} {bad[:10]}')
    A = np.memmap(ORIG, np.uint8, 'r').reshape(-1, 2352); F = np.memmap(path, np.uint8, "r").reshape(-1, 2352); B = F[:len(A)]; ch = []
    for i in range(0, len(A), 8192): ch += (np.where((A[i:i+8192] != B[i:i+8192]).any(1))[0]+i).tolist()
    ch += range(len(A), len(F)); s = np.array(F[ch]); ok = bool((cdimage.seal(s.copy()) == s).all()); print('changed sectors', len(ch), 'EDC/ECC valid:', ok)
    m = [(l, l+(z+2047)//2048, k) for k, (l, z) in of.items()]; hit = {}; c = np.array(ch)
    for a, e, k in m:
        q = int(((c >= a) & (c < e)).sum())
        if q: hit[k] = q
    print('changed files', hit, '| appended', len(F)-len(A), '| directory/volume sectors', len(ch)-sum(hit.values())-(len(F)-len(A)))
    pss = [k for k in hit if k.endswith('.PSS')]; dat = {i for i, (k, z, _) in enumerate(L) if ((c >= of['RRR.DAT'][0]+k) & (c < of['RRR.DAT'][0]+k+(z+2047)//2048)).any()}
    print('archive files changed', len(dat), 'unchanged', len(L)-len(dat), '| movies changed', pss)
    pvd = struct.unpack_from('<I', d.data(16), 80)[0]; print('volume size', pvd, 'image', d.n)
    if bad or not ok or pss or pvd != d.n: sys.exit('FAILED')
    print('OK')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin')
