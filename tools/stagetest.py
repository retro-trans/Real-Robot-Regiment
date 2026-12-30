"""Play the briefing of any stage: loads the title state, points the stage-0 overlay record at stage N, starts a new game.
stagetest.py N [captures] [presses between captures] -> work/emu/stgNN.png (debug aid, build under test only)"""
import sys, shutil, time
from emu import *
from build import VERSION
def main(n, caps=20, gap=3):
    img = ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin'; card = EMU/f'c_stg{n:02d}'; shutil.rmtree(card, ignore_errors=True); shutil.copytree(EMU/'cardA', card)
    shots = []; t = time.time()
    with Session(BIOS, img, storage=card) as g:
        g.load_state(statepath('n_title')); step(g, 2)
        rec = g.read_memory(0x1c5f50+16*n, 16); g.write_memory(0x1c5f50, rec)
        for c in ('4:start', '60', '4:circle', '90', '4:circle', '620'): press(g, c) if ':' in c else step(g, int(c))
        for i in range(caps):
            shots.append((str(i), step(g, 110)))
            for _ in range(gap): press(g, '3:circle'); step(g, 8)
            if time.time()-t > 75: break
    sheet(shots, EMU/f'stg{n:02d}.png', 5, .5); print(n, len(shots), f'{time.time()-t:.0f}s')
if __name__ == '__main__': main(*map(int, sys.argv[1:]))
