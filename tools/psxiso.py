"""Mode2/2352 disc helpers: list / extract files (raw sector access). usage: psxiso.py list|extract BIN [outdir]"""
import sys, os, struct
SEC = 2352
class Disc:
    def __init__(s, path): s.f = open(path, 'rb'); s.n = os.path.getsize(path)//SEC
    def raw(s, l): s.f.seek(l*SEC); return s.f.read(SEC)
    def data(s, l): return s.raw(l)[24:24+2048]
    def read(s, l, size):
        return b''.join(s.data(l+i) for i in range((size+2047)//2048))[:size]
    def files(s):
        pvd = s.data(16); assert pvd[1:6] == b'CD001'
        l, = struct.unpack_from('<I', pvd, 158); z, = struct.unpack_from('<I', pvd, 166)
        yield from s._dir(l, z, '')
    def _dir(s, l, z, p):
        d = s.read(l, z); o = 0; subs = []
        while o < len(d):
            n = d[o]
            if n == 0: o = (o//2048+1)*2048; continue
            e, sz = struct.unpack_from('<I', d, o+2)[0], struct.unpack_from('<I', d, o+10)[0]
            fl = d[o+25]; nl = d[o+32]; nm = d[o+33:o+33+nl]; xa = d[o+33+nl+(1-nl%2):o+n]
            attr = struct.unpack_from('>H', xa, 4)[0] if len(xa) >= 14 else 0
            if nm not in (b'\0', b'\1'):
                nm = nm.decode('ascii').split(';')[0]
                if fl & 2: subs.append((e, sz, p+nm+'/'))
                else: yield p+nm, e, sz, attr
            o += n
        for a in subs: yield from s._dir(*a)
if __name__ == '__main__':
    d = Disc(sys.argv[2])
    if sys.argv[1] == 'list':
        print(d.data(16)[8:72], d.n)
    for nm, l, z, a in d.files():
        print(f'{l:7d} {z:10d} {a:04x} {nm}')
        if sys.argv[1] == 'extract' and not a & 0x3000:
            o = os.path.join(sys.argv[3], nm); os.makedirs(os.path.dirname(o), exist_ok=True)
            open(o, 'wb').write(d.read(l, z))
