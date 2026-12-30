"""EE disassembly helper over the ELF and MWo3 overlays."""
import struct, sys, capstone
from pathlib import Path
R = Path(__file__).resolve().parents[1]/'work/source/disc'
MD = capstone.Cs(capstone.CS_ARCH_MIPS, capstone.CS_MODE_MIPS3 | capstone.CS_MODE_32 | capstone.CS_MODE_LITTLE_ENDIAN)
class Mod:
    def __init__(s, name):
        b = (R/name).read_bytes(); s.name = name
        if b[:4] == b'\x7fELF': s.base, s.off, s.size = 0x100000, 0xc80, 0xd8280
        else: _, s.id, s.base, s.tsize, s.dsize, s.bss = struct.unpack_from('<6I', b); s.off, s.size = 0, len(b)  # header is part of the image
        s.b = b[s.off:s.off+s.size]; s.end = s.base+len(s.b)
    def w(s, a): return struct.unpack_from('<I', s.b, a-s.base)[0]
    def cstr(s, a): o = a-s.base; return s.b[o:s.b.index(b'\0', o)]
    def dis(s, a, n):
        out = []
        for i in range(n):
            w = s.w(a+i*4); t = None if w >> 26 in (0x1c, 0x1e, 0x1f, 0x19, 0x1a, 0x1b, 0x36, 0x3e) or (w >> 26 == 0 and w & 63 in (0x14, 0x16, 0x17, 0x2c, 0x2d, 0x2f, 0x38, 0x3a, 0x3b, 0x3c, 0x3e, 0x3f)) else next(MD.disasm(struct.pack('<I', w), a+i*4), None)
            out.append(f'{a+i*4:08x} {w:08x} ' + (f'{t.mnemonic} {t.op_str}' if t else ee(w)))
        return out
RN = '0 at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
def ee(w):
    op = w >> 26; rs, rt, rd, sa = w >> 21 & 31, w >> 16 & 31, w >> 11 & 31, w >> 6 & 31; im = w & 0xffff; r = RN
    if im > 32767: im -= 65536
    n = {0x1e: 'lq', 0x1f: 'sq', 0x36: 'lqc2', 0x3e: 'sqc2', 0x1a: 'ldl', 0x1b: 'ldr'}.get(op)
    if n: return f'{n} ${r[rt]}, {im:#x}(${r[rs]})'
    if op == 0x19: return f'daddiu ${r[rt]}, ${r[rs]}, {im:#x}'
    if op == 0x1c and w & 63 == 0x28 and sa == 0x10: return f'move.q ${r[rd]}, ${r[rs]}'
    if op == 0:
        n = {0x38: 'dsll', 0x3a: 'dsrl', 0x3b: 'dsra', 0x3c: 'dsll32', 0x3e: 'dsrl32', 0x3f: 'dsra32'}.get(w & 63)
        if n: return f'{n} ${r[rd]}, ${r[rt]}, {sa}'
        n = {0x2c: 'dadd', 0x2d: 'daddu', 0x2f: 'dsubu', 0x14: 'dsllv', 0x16: 'dsrlv', 0x17: 'dsrav'}.get(w & 63)
        if n: return f'{n} ${r[rd]}, ${r[rs]}, ${r[rt]}'
    return f'.word op{op:x} fn{w&63:x} sa{sa:x} ${r[rs]} ${r[rt]} ${r[rd]}'
if __name__ == '__main__':
    m = Mod(sys.argv[1]); print('\n'.join(m.dis(int(sys.argv[2], 16), int(sys.argv[3]))))
