"""RenderWare 3.0.4 PS2 texture dictionary reader/writer (raw, unswizzled as stored)."""
import struct
import numpy as np
from PIL import Image
def chunks(b, o, end):
    while o+12 <= end:
        t, s, v = struct.unpack_from('<3I', b, o)
        if v != 0x304 or o+12+s > end+3: return
        yield t, o+12, s
        o += 12+s
class Tex:
    """name, w, h, depth, fmt, pix/pal absolute offsets"""
def textures(b, o=0, end=None):
    end = end or len(b); out = []
    for t, p, s in chunks(b, o, end):
        if t == 0x16: out += textures(b, p, p+s)
        elif t == 0x15:
            c = list(chunks(b, p, p+s)); x = Tex()
            x.name = b[c[1][1]:c[1][1]+c[1][2]].split(b'\0')[0].decode('ascii', 'replace')
            x.mask = b[c[2][1]:c[2][1]+c[2][2]].split(b'\0')[0].decode('ascii', 'replace')
            sub = list(chunks(b, c[3][1], c[3][1]+c[3][2])); h = sub[0][1]
            x.w, x.h, x.depth, x.fmt = struct.unpack_from('<4I', b, h)
            x.hdr = struct.unpack_from('<16I', b, h); x.off = sub[1][1]; x.size = sub[1][2]; x.chunk = p-12; x.csize = s+12
            out.append(x)
    return out
def clut_unswizzle(p):
    q = p.copy()
    for i in range(0, 256, 32): q[i+8:i+16], q[i+16:i+24] = p[i+16:i+24].copy(), p[i+8:i+16].copy()
    return q
def decode(b, x):
    d = np.frombuffer(b, np.uint8, x.w*x.h*x.depth//8, x.off)
    if x.depth == 32: a = d.reshape(x.h, x.w, 4).copy()
    elif x.depth == 16:
        v = d.view('<u2').astype(np.uint32).reshape(x.h, x.w)
        a = np.stack([(v & 31)*255//31, (v >> 5 & 31)*255//31, (v >> 10 & 31)*255//31, (v >> 15)*128], -1).astype(np.uint8)
    elif x.depth == 8:
        n = x.hdr[13]  # palette bytes follow pixels
        pal = np.frombuffer(b, np.uint8, n, x.off+x.hdr[12])
        if n == 1024: pal = pal.reshape(256, 4)
        else:
            v = pal.view('<u2').astype(np.uint32); pal = np.stack([(v & 31)*255//31, (v >> 5 & 31)*255//31, (v >> 10 & 31)*255//31, (v >> 15)*128], -1).astype(np.uint8)
        a = clut_unswizzle(pal)[d.reshape(x.h, x.w)]
    return a
def png(a):
    a = a.copy(); a[..., 3] = np.minimum(a[..., 3].astype(int)*2, 255); return Image.fromarray(a, 'RGBA')
if __name__ == '__main__':
    import sys; from dat import D, chain
    seen = {}
    for i, (k, z, r) in enumerate(chain()[0]):
        b = D[k*2048:k*2048+z]
        if b[:4] != b'\x16\0\0\0': continue
        for x in textures(b):
            key = (x.depth, hex(x.fmt)); seen.setdefault(key, []).append((i, x.name, x.w, x.h, x.size, [hex(v) for v in x.hdr[4:]]))
    for k, v in seen.items(): print(k, len(v)); print(*v[:3], sep='\n')
