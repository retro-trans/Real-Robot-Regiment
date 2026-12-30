"""Persistent headless play session (one emulator, many commands).
playserve.py serve RUNDIR [IMAGE]    start (background); own card in RUNDIR/profile
playserve.py do RUNDIR CMD...        run commands, prints the sheet path and state
 CMD: N  wait+capture | N:btn+btn hold then release 10 (Nx: capture) | R*N:btn repeat | save=NAME load=NAME
      sheet=COLS,SCALE | peek=ADDR,LEN | poke=ADDR,HEX | cheat=NAME,ADDR,HEX (rewritten every 5 frames) | nocheat=NAME|all | quit
      who=SLOT (unit the player controls; -1 = last player slot) | god=1|0 (players keep full health, spirit) | weak=HP|0 (enemies above HP are cut to HP) | units (table)
      bot=FRAMES[,LX,LY]  auto-fight: walks to the nearest enemy and attacks, captures every dialogue box, LX,LY = stick when no enemy is left
      stick=N,LX,LY[,btn+btn]  | ram=FILE | full=NAME (last frame to RUNDIR/cap/NAME.png)"""
import sys, json, math, random, socket, time, struct, traceback
from pathlib import Path
from emu import *
from build import VERSION
UNIT, STRIDE = 0x1e56f0, 0x648      # unit array: +8 kind (0x10.. player, 0x2/3.. enemy), +0x54C x, +0x554 z, +0x574 health, +0x576 max, +0x578 spirit?
def units(g):
    r = []
    for i in range(30):
        a = UNIT+i*STRIDE; m = g.read_memory(a, 0x580); k = struct.unpack_from('<I', m, 8)[0]; x, z = struct.unpack_from('<f', m, 0x54c)[0], struct.unpack_from('<f', m, 0x554)[0]
        h, mx, sp, sm = struct.unpack_from('<4h', m, 0x574)
        if k: r.append((i, a, k, x, z, h, mx, sp, sm))
    return r
def boxed(im):    # dialogue box border present
    q = im.convert('RGB').getpixel; return all(max(abs(a-b) for a, b in zip(q(p), c)) < 22 for p, c in (((2, 420), (194, 200, 200)), ((637, 420), (200, 206, 206)), ((100, 477), (175, 176, 184)), ((500, 477), (175, 176, 184)), ((320, 355), (170, 173, 175))))
def ready(im):
    c = im.convert('RGB').crop((590, 430, 632, 472)); return sum(r > 70 and gr < 45 and b < 60 for r, gr, b in c.getdata()) > 40
def serve(rd, img):
    rd = Path(rd).resolve(); (rd/'cap').mkdir(parents=True, exist_ok=True); s = socket.socket(); s.bind(('127.0.0.1', 0)); s.listen(1)
    cheats, last, n, opt = {}, [None], 0, {'god': 0, 'weak': 0, 'who': -1, 'reach': 2.5, 'phi': 3.927, 'jit': 0, 'tn': len(list((rd/'cap').glob('talk*.png')))}; log = open(rd/'route.log', 'a', encoding='utf8')
    with Session(BIOS, img, storage=rd/'profile') as g:
        def assist():
            if not (opt['god'] or opt['weak']) or struct.unpack('<H', g.read_memory(0x1f1800, 2))[0] != 80: return
            for i, a, k, x, z, h, mx, sp, sm in units(g):
                if k >> 28 == 1 and opt['god'] and 0 < h < mx: g.write_memory(a+0x574, struct.pack('<h', mx))
                if k >> 28 != 1 and opt['weak'] and h > opt['weak']: g.write_memory(a+0x574, struct.pack('<h', opt['weak']))
        def bot(frames, idle, shots):
            t = 0; same = None; tick = 0; idlec = stay = 0
            while t < frames:
                im = last[0]
                if im and boxed(im):
                    for j in range(12):       # until the red prompt marker shows; one tap completes the typewriter
                        adv(12); t += 12
                        if ready(last[0]): break
                        if j == 0: adv(3, ['circle']); adv(6); t += 9
                    key = last[0].crop((8, 365, 560, 470)).tobytes()
                    if key != same: opt['tn'] += 1; last[0].save(rd/'cap'/f"talk{opt['tn']:03d}.png"); shots.append((f"talk{opt['tn']:03d}", last[0])); same = key
                    adv(4, ['circle']); adv(8); t += 12; continue
                now = struct.unpack('<H', g.read_memory(0x1f1800, 2))[0]
                if now in (23, 50): stay += 1
                if stay > 20: return                      # unit select needs a person
                if now != 80:        # scenes, movies, loading: watch, capture about every 2.5 s
                    adv(10); t += 10; idlec += 1
                    if idlec % 15 == 0 and max(last[0].convert('L').crop((0, 0, 400, 300)).getextrema()) > 30: shots.append(('scene', last[0]))
                    continue
                u = units(g); me = [q for q in u if q[2] >> 28 == 1]; foe = [q for q in u if q[2] >> 28 != 1 and q[5] > 0 and q[3]]; tick += 1
                lead = next((q for q in me if q[0] == opt['who']), me[-1] if me else None)
                if not foe or not lead:
                    adv(10, (), idle); t += 10; v = next((q for q in units(g) if lead and q[0] == lead[0]), None); idlec += 1
                    if v and idle != (127, 127) and math.hypot(v[3]-lead[3], v[4]-lead[4]) < .15: adv(4, ['square'], idle); adv(10); t += 14      # blocked: hit it (crates)
                    if idlec % 12 == 0: shots.append(('walk', last[0]))
                    continue
                f = min(foe, key=lambda q: (q[3]-lead[3])**2+(q[4]-lead[4])**2); dx, dz = f[3]-lead[3], f[4]-lead[4]; d = math.hypot(dx, dz)
                ang = opt['phi']-math.atan2(dz, dx)+opt['jit']; st = (int(127+127*math.cos(ang)), int(127-127*math.sin(ang)))     # world angle = phi - stick angle
                if d > opt['reach']:
                    adv(12, (), st); t += 12; v = next((q for q in units(g) if q[0] == lead[0]), lead); mx, mz = v[3]-lead[3], v[4]-lead[4]
                    if math.hypot(mx, mz) > .25: opt['phi'] = math.atan2(mz, mx)+ang; opt['jit'] = 0
                    else: opt['jit'] = random.uniform(-1.5, 1.5)
                else: adv(3, (), st); adv(4, ['square' if tick % 3 else 'circle']); adv(10); t += 17
        def adv(k, btn=(), left=(127, 127)):
            im = None
            while k > 0:
                q = min(k, 5 if cheats or opt['god'] or opt['weak'] else 600)
                assist()
                for a, v in cheats.values(): g.write_memory(a, v)
                im = g.step(q, btn, left)[0] or im; k -= q
            last[0] = im or last[0]; return last[0]
        (rd/'port').write_text(str(s.getsockname()[1])); print('ready', img, flush=True); log.write(f'--- {time.ctime()} {img}\n')
        while True:
            c, _ = s.accept(); f = c.makefile('rw', encoding='utf8'); cmds = json.loads(f.readline()); shots = []; out = []; cols, sc = 4, .5; stop = False
            try:
                for x in cmds:
                    if x == 'quit': stop = True; break
                    if x == 'units':
                        for i, a, k, *q in units(g): out.append(f'{i} {a:x} kind {k:08x} pos {q[0]:.1f},{q[1]:.1f} hp {q[2]}/{q[3]} {q[4:]}')
                        continue
                    if '=' in x:
                        k, v = x.split('=', 1)
                        if k == 'save': g.save_state(rd/'states'/(v+'.p2s'))
                        elif k == 'load': g.load_state(rd/'states'/(v+'.p2s'))
                        elif k == 'sheet': a, b = v.split(','); cols, sc = int(a), float(b)
                        elif k == 'peek': a, b = v.split(','); out.append(f'{a}: '+g.read_memory(int(a, 16), int(b, 0)).hex(' ', 4))
                        elif k == 'poke': a, b = v.split(','); g.write_memory(int(a, 16), bytes.fromhex(b))
                        elif k == 'cheat': m, a, b = v.split(','); cheats[m] = (int(a, 16), bytes.fromhex(b))
                        elif k in ('god', 'weak', 'who', 'reach'): opt[k] = int(v)
                        elif k == 'bot':
                            p = [int(q) for q in v.split(',')]; bot(p[0], tuple(p[1:3]) if len(p) > 2 else (127, 127), shots); shots.append((x, last[0]))
                        elif k == 'nocheat': cheats.clear() if v == 'all' else cheats.pop(v, 0)
                        elif k == 'ram': Path(v).write_bytes(g.read_memory(0, 32 << 20))
                        elif k == 'stick':
                            p = v.split(','); shots.append((x, adv(int(p[0]), p[3].split('+') if len(p) > 3 else (), (int(p[1]), int(p[2])))))
                        elif k == 'full': last[0].save(rd/'cap'/(v+'.png'))
                        else: raise ValueError(x)
                        continue
                    r, y = x.split('*') if '*' in x else (1, x)
                    for _ in range(int(r)):
                        if ':' in y:
                            t, b = y.replace('x', '').split(':'); adv(int(t), b.split('+')); im = adv(10)
                            if 'x' in y.split(':')[0]: shots.append((y, im))
                        else: shots.append((y, adv(int(y))))
            except Exception: out.append(traceback.format_exc()[-600:])
            n += 1; p = rd/'cap'/f'_sheet{n % 40:02d}.png'
            if shots and any(i for _, i in shots): sheet([q for q in shots if q[1]], p, min(cols, len(shots)), sc); out.append(str(p))
            h = lambda a, m='<H': struct.unpack(m, g.read_memory(a, struct.calcsize(m)))[0]
            if not stop: out.append(f'state {h(0x1f1800)} stage {h(0x1f1904)} part {h(0x1f1906)} route {h(0x1f196d, "B")}')
            log.write(' '.join(cmds)+'  -> '+out[-1]+'\n' if out else ' '.join(cmds)+'\n'); log.flush()
            f.write('\n'.join(out)); f.flush(); f.close(); c.close()
            if stop: (rd/'port').unlink(); return
def expand(c):    # client side macro: talk=N,WAIT
    if not c.startswith('talk='): return [c]
    n, w = c[5:].split(','); return ['4:circle', w]*int(n)
def do(rd, cmds):
    cmds = [y for c in cmds for y in expand(c)]
    c = socket.create_connection(('127.0.0.1', int((Path(rd)/'port').read_text())), 110); f = c.makefile('rw', encoding='utf8'); f.write(json.dumps(cmds)+'\n'); f.flush(); print(f.read())
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'serve': serve(a[1], a[2] if len(a) > 2 else ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin')
    else: do(a[1], a[2:])
