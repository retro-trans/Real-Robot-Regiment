"""RRR.DAT file index: {?, ptr, sector, size} records embedded in ELF / overlays."""
import struct, mmap, collections
from ee import Mod, R
def mods(): return ['SLPS_200.72']+sorted(str(p.relative_to(R)).replace('\\', '/') for p in R.glob('BINM/**/*.BIN'))
_f = open(R/'RRR.DAT', 'rb'); D = mmap.mmap(_f.fileno(), 0, access=mmap.ACCESS_READ)
def index():
    """-> {sector: (size, [(module, va of record)])}"""
    ent = collections.defaultdict(lambda: [set(), []]); n = len(D)
    for name in mods():
        m = Mod(name); b = m.b
        for i in range(0, len(b)-15, 4):
            a, p, s, z = struct.unpack_from('<4I', b, i)
            if a == 0 and p == 0 and z > 64 and s*2048+z <= n and (s or z) and s < n//2048:
                ent[s][0].add(z); ent[s][1].append((name, m.base+i))
    return ent
def chain():
    """contiguous file list from sector 0 -> [(sector, size, refs)]"""
    e = index(); n = len(D)//2048; best = {n: []}
    for k in sorted(e, reverse=True):
        for z in e[k][0]:
            nx = k+(z+2047)//2048
            if nx in best and (k not in best or len(best[nx])+1 > len(best[k])): best[k] = [(k, z)]+best[nx]
    return [(k, z, [r for r in e[k][1]]) for k, z in best.get(0, [])], best
if __name__ == '__main__':
    c, best = chain()
    if not c: print('no full chain; longest starts', sorted((-len(v), k) for k, v in best.items())[:5])
    for i, (k, z, r) in enumerate(c): print(i, k, z, D[k*2048:k*2048+12].hex(' ', 4), r[0], len(r))
