"""Start any mission directly: changes the stage number while the unit select screen loads (emulator RAM only).
missiontest.py STAGE [ROUTE] [captures] -> work/emu/misNN_R.png ; needs state n_sel (stage 0, unit select just loading)"""
import sys, struct, time
from emu import *
from build import VERSION
def main(n, route=0, caps=18):
    S = []; t = time.time(); st = lambda: struct.unpack('<H', g.read_memory(0x1f1800, 2))[0]
    with Session(BIOS, ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin') as g:
        g.load_state(statepath('n_sel')); g.write_memory(0x1f1904, struct.pack('<H', n)); g.write_memory(0x1f196d, bytes([route]))
        S.append((f'sel st{st()}', step(g, 200)))
        for i in range(8): press(g, '4:right'); step(g, 15); press(g, '4:circle'); im = step(g, 25)
        S.append((f'picked st{st()}', im)); press(g, '4:circle'); step(g, 60); S.append((f'st{st()}', step(g, 600)))
        for i in range(caps):
            S.append((f'{i} st{st()}', step(g, 70))); press(g, '4:circle'); step(g, 12)
            if time.time()-t > 70: break
    sheet(S, EMU/f'mis{n:02d}_{route}.png', 7, .4); print(n, route, len(S), f'{time.time()-t:.0f}s')
if __name__ == '__main__': main(*map(int, sys.argv[1:]))
