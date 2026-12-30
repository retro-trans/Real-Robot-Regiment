"""VWF patch for SLPS_200.72: replaces the SJIS layout switch (0x14B070..0x14C03F) with an ASCII
counter + proportional draw loop + metrics table. No memory outside the original function is used."""
import struct
from pathlib import Path
import keystone
ROOT = Path(__file__).resolve().parents[1]
LAYOUT, LIMIT, HOOK, DONE = 0x14b070, 0x14c040, 0x14c4f4, 0x14c7a0
ks = keystone.Ks(keystone.KS_ARCH_MIPS, keystone.KS_MODE_MIPS32 | keystone.KS_MODE_LITTLE_ENDIAN)
def asm(src, addr):
    code, n = ks.asm('.set noreorder\n.set noat\n'+src, addr); return bytes(code)
COUNT = """
move $v0, $zero
c1: lbu $v1, 0($a0)
nop
nop
nop
nop
addiu $a0, $a0, 1
bnez $v1, c1  
addiu $v0, $v0, 1
jr $ra
srl $v0, $v0, 1
"""   # returns ceil(len/2): the typewriter reveals two letters per tick, so 198 letters fit its <100 limit
def draw(table, base):
    return f"""
lw $s1, 8($s0)
lb $s2, 12($s0)
sll $s2, $s2, 1
lh $s3, 0($s0)
lh $s4, 2($s0)
sb $zero, 13($s0)
lui $s6, {table >> 16:#x}
ori $s6, $s6, {table & 0xffff:#x}
loop: blez $s2, done
nop
lbu $v0, 0($s1)
beqz $v0, done
addiu $s1, $s1, 1
addiu $s2, $s2, -1
addiu $v1, $zero, 10
bne $v0, $v1, notnl
addiu $v0, $v0, -0x20
lh $s3, 0($s0)
b loop
addiu $s4, $s4, 12
notnl: bltz $v0, loop
sll $v0, $v0, 3
addu $s5, $s6, $v0
lbu $a0, 4($s5)
beqz $a0, adv
lb $a1, 6($s5)
addu $a1, $a1, $s3
mtc1 $a1, $f0
cvt.s.w $f0, $f0
swc1 $f0, 0x8c($sp)
mtc1 $s4, $f0
cvt.s.w $f0, $f0
swc1 $f0, 0x90($sp)
mtc1 $a0, $f1
cvt.s.w $f1, $f1
swc1 $f1, 0x94($sp)
lui $v1, 0x4140
sw $v1, 0x98($sp)
lui $v1, 0x3b00
mtc1 $v1, $f4
lhu $a1, 0($s5)
mtc1 $a1, $f2
cvt.s.w $f2, $f2
add.s $f3, $f2, $f1
mul.s $f2, $f2, $f4
mul.s $f3, $f3, $f4
lhu $a1, 2($s5)
addiu $a2, $a1, 24
sll $a1, $a1, 1
sll $a2, $a2, 1
mtc1 $a1, $f0
cvt.s.w $f0, $f0
mul.s $f0, $f0, $f4
mtc1 $a2, $f1
cvt.s.w $f1, $f1
mul.s $f1, $f1, $f4
swc1 $f2, 0xa0($sp)
swc1 $f0, 0xa4($sp)
swc1 $f2, 0xa8($sp)
swc1 $f1, 0xac($sp)
swc1 $f3, 0xb0($sp)
swc1 $f0, 0xb4($sp)
swc1 $f3, 0xb8($sp)
swc1 $f1, 0xbc($sp)
lui $v1, 0x1e
lw $v1, 0x2ff4($v1)
sw $v1, 0x80($sp)
lui $v1, 0x3dcc
ori $v1, $v1, 0xcccd
sw $v1, 0x84($sp)
lw $v1, 0xfc($sp)
sw $v1, 0x88($sp)
addiu $v1, $zero, 1
sw $v1, 0x9c($sp)
sw $v1, 0xc0($sp)
sh $v1, 0xc4($sp)
sh $v1, 0xc6($sp)
sh $v1, 0xca($sp)
addiu $v1, $zero, 3
sh $v1, 0xc8($sp)
jal 0x12bd90
addiu $a0, $sp, 0x80
adv: lbu $a0, 5($s5)
b loop
addu $s3, $s3, $a0
done: j {DONE:#x}
nop
"""
def patches():
    """-> [(va, bytes)]"""
    tab = (ROOT/'work/font/table.bin').read_bytes()
    c = asm(COUNT, LAYOUT); d0 = LAYOUT+len(c); d0 = (d0+15) & ~15
    n = len(asm(draw(0x140000, 0), d0)); t = (d0+n+15) & ~15
    d = asm(draw(t, 0), d0); assert len(d) == n and t+len(tab) <= LIMIT, hex(t+len(tab))
    blob = c.ljust(d0-LAYOUT, b'\0')+d.ljust(t-d0, b'\0')+tab
    return [(LAYOUT, blob.ljust(LIMIT-LAYOUT, b'\0')), (HOOK, asm(f'j {d0:#x}\nnop', HOOK))]
def apply(elf):
    for va, b in patches(): o = va-0x100000+0xc80; elf[o:o+len(b)] = b
if __name__ == '__main__':
    import sys; sys.path.insert(0, str(ROOT/'tools'))
    from ee import MD, ee
    for va, b in patches():
        print(hex(va), len(b))
        for i in range(0, min(len(b), 480), 4):
            w = struct.unpack_from('<I', b, i)[0]; t = next(MD.disasm(b[i:i+4], va+i), None); print(f'{va+i:x}', f'{t.mnemonic} {t.op_str}' if t else ee(w))
