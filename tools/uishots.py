"""Capture reference UI screens of the current build into work/ui (labels drawn from work/ui/layout.json) and
the paired VWF check work/font/preview_vs_game.png. usage: uishots.py menu|mission ; needs states n_title, n_sel"""
import sys, json
from PIL import Image, ImageDraw
from emu import *
from build import VERSION
import font, script
UI = ROOT/'work/ui'
def go(g, s):
    im = None
    for c in s.split():
        if ':' in c: press(g, c)
        else: im = step(g, int(c))
    return im
def main(which):
    L = json.loads((UI/'layout.json').read_text('utf8')); shots = {}
    with Session(BIOS, ROOT/f'work/output/Real Robot Regiment (English v{VERSION}).bin') as g:
        if which == 'menu':
            g.load_state(statepath('n_title')); shots['title'] = go(g, '4:start 60'); shots['option'] = go(g, '4:right 40 4:circle 300')
            shots['memory_card'] = go(g, '4:down 30 4:down 30 4:circle 300 4:circle 60')
        else:
            g.load_state(statepath('n_sel')); shots['unit_select'] = go(g, '200 '+'4:right 15 4:circle 25 '*8)
            shots['mission_title'] = go(g, '4:circle 60 4:circle 700 30'); shots['mission_dialogue'] = go(g, '4:circle 40 '*3+'150')
            go(g, '4:circle 40 '*24); shots['pause'] = go(g, '300 4:start 60')
    for k, im in shots.items():
        im.save(UI/f'{k}.png'); d = ImageDraw.Draw(im)
        for n, e in enumerate(L.get(k, {}).get('elements', []), 1):
            x, y, w, h = e['rect']; d.rectangle((x, y, x+w, y+h), outline='red', width=2); d.text((x+3, max(0, y-11)), e['id'], fill='red', stroke_width=1, stroke_fill='white')
        im.save(UI/f'{k}_labels.png'); print(k, im.size)
if __name__ == '__main__': main(sys.argv[1])
