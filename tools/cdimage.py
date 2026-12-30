"""Vectorised Mode2/Form1 sector writer (EDC + ECC P/Q) for a raw 2352 image."""
import numpy as np
F = np.array([(i << 1) ^ (0x11d if i & 0x80 else 0) for i in range(256)], np.uint8)
B = np.zeros(256, np.uint8)
for i in range(256): B[i ^ int(F[i])] = i
T = np.zeros(256, np.uint32)
for i in range(256):
    e = i
    for _ in range(8): e = (e >> 1) ^ (0xD8018001 if e & 1 else 0)
    T[i] = e
def _ecc(src, major, minor, mm, mi):
    n = major*minor; idx = (np.arange(major) >> 1)*mm+(np.arange(major) & 1)
    a = np.zeros((len(src), major), np.uint8); b = a.copy()
    for _ in range(minor):
        t = src[:, idx]; idx = idx+mi; idx = np.where(idx >= n, idx-n, idx)
        a = F[a ^ t]; b ^= t
    a = B[F[a] ^ b]
    return np.concatenate([a, a ^ b], 1)
def seal(s):
    """s: (N,2352) uint8 array of form-1 sectors with header/subheader/data set; recompute EDC/ECC"""
    e = np.zeros(len(s), np.uint32)
    for i in range(0x10, 0x818): e = (e >> 8) ^ T[(e ^ s[:, i]) & 255]
    for i in range(4): s[:, 0x818+i] = (e >> (8*i)) & 255
    hdr = s[:, 12:16].copy(); s[:, 12:16] = 0
    s[:, 0x81c:0x81c+172] = _ecc(s[:, 12:], 86, 24, 2, 86)
    s[:, 0x8c8:0x8c8+104] = _ecc(s[:, 12:], 52, 43, 86, 88)
    s[:, 12:16] = hdr
    return s
def bcd(v): return v//10*16+v % 10
def fresh(lba, data, sub=b'\0\0\x08\0'):
    """build new sectors at lba from user data"""
    n = (len(data)+2047)//2048; s = np.zeros((n, 2352), np.uint8); s[:, 1:11] = 255
    for i in range(n):
        a = lba+i+150; s[i, 12:16] = bcd(a//4500), bcd(a//75 % 60), bcd(a % 75), 2
    s[:, 16:20] = s[:, 20:24] = np.frombuffer(sub, np.uint8)
    d = np.frombuffer(data.ljust(n*2048, b'\0'), np.uint8).reshape(n, 2048); s[:, 24:2072] = d
    s[-1, 18] = s[-1, 22] = 0x89
    return seal(s)
def patch(f, lba, data):
    """overwrite user data of existing sectors, touching only those that change -> count"""
    n = (len(data)+2047)//2048; f.seek(lba*2352); s = np.frombuffer(f.read(n*2352), np.uint8).reshape(n, 2352).copy()
    old = s[:, 24:2072].tobytes(); new = data+old[len(data):]; new = np.frombuffer(new, np.uint8).reshape(n, 2048)
    ch = np.where((s[:, 24:2072] != new).any(1))[0]
    if len(ch) == 0: return 0
    t = s[ch]; t[:, 24:2072] = new[ch]; assert not (t[:, 18] & 0x20).any(), 'form 2'
    t = seal(t)
    for i, k in enumerate(ch): f.seek((lba+int(k))*2352); f.write(t[i].tobytes())
    return len(ch)
if __name__ == '__main__':  # self-test: re-seal original sectors
    import sys; f = open(sys.argv[1], 'rb'); f.seek(44*2352); s = np.frombuffer(f.read(2352*300), np.uint8).reshape(-1, 2352)
    print('roundtrip', (seal(s.copy()) == s).all(), s[0, 16:24].tolist(), s[-1, 16:24].tolist())
    q = fresh(44, s[:, 24:2072].tobytes()); print('fresh', (q[:-1] == s[:-1]).all())
