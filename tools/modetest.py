"""Debug aid: redirect the NEW GAME handler (in emulator RAM only) to another screen.
modetest.py prolog|end|name|rank|post:STAGE:ROUTE OUT CMD... -> work/emu/OUT.png"""
import sys, shutil, struct
from emu import *
from build import VERSION
TARGET = {'post': 105, 'prolog': 0x14375c, 'end': 107, 'name': 300, 'rank': 0x14507c}   # handler address, or main state number (halfword 0x1F1800)
def main(mode, out, cmds, orig=False):
    mode, stage, route = (mode.split(':')+['', ''])[:3]    # post:STAGE:ROUTE = the scenes that lead into that stage
    img = ORIG if orig else ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin'; card = EMU/('c_'+out); shutil.rmtree(card, ignore_errors=True); shutil.copytree(EMU/'cardA', card); shots = []
    with Session(BIOS, img, storage=card) as g:
        g.load_state(statepath('title' if orig else 'n_title'))
        t = TARGET[mode]
        code = struct.pack('<2I', 2 << 26 | t >> 2, 0x24060001) if t > 0x100000 else struct.pack('<8I', 0x3c01001f, 0x24030000 | max(int(stage or 0)-1, 0), 0xa4231904,
            0x24030000 | int(route or 0), 0xa023196d, 0x24030000 | t, 2 << 26 | 0x1450cc >> 2, 0xa4231800)   # stage-1, route, state
        g.write_memory(0x1436dc, code)
        try:
            for c in ('4:start', '60', '4:circle', '90', '4:circle'): press(g, c) if ':' in c else step(g, int(c))
            if mode in ('end', 'post'): step(g, 200); g.write_memory(0x1f1804, b'\x20')      # the state before the credits enables drawing
            run(g, cmds, shots)
        finally: sheet(shots, EMU/(out+'.png'), 6, .4)
    print(mode, len(shots))
if __name__ == '__main__': o = '--orig' in sys.argv; a = [x for x in sys.argv[1:] if x != '--orig']; main(a[0], a[1], a[2:], o)
