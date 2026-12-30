"""Script text handling: load `id|text` files, add speaker names, wrap by pixels, check, export JSON.
usage: script.py check [NAME...]   validate    |  show NAME [from to]  JP/EN side by side  |  unpack  JSON -> editable .txt
`load` uses work/translation/en/<NAME>*.txt when present, else json/<NAME>.en.json.
Text rules: ASCII + font.EXTRA; `/` is NOT a break; use `\\n` only to force a line break."""
import json, re, sys
from functools import lru_cache
from pathlib import Path
import font
ROOT = Path(__file__).resolve().parents[1]; EN = ROOT/'work/translation/en'; SRC = ROOT/'work/source/script'
SPK = json.loads((ROOT/'work/glossary/speakers.json').read_text('utf8'))
MAXW, MAXL, MAXC = 572, 3, 196
def source(name):
    """{id: jp} of records to translate"""
    fs = sorted(SRC.glob('MSG*.json')) if name == 'MSG' else [SRC/f'{name}.json']; o = {}
    for f in fs:
        for r in json.loads(f.read_text('utf8')):
            if r.get('used', True): o[r['id']] = r['jp'].replace('^n', '\n').replace('\n ', '\n')
    return o
def load(name):
    o = {}; fs = sorted(EN.glob(name+'*.txt')); js = EN/'json'/f'{name}.en.json'
    if not fs and js.exists(): return json.loads(js.read_text('utf8'))      # fresh clone: only the JSON copies are in git
    for p in fs:
        for ln, l in enumerate(p.read_text('utf8').splitlines(), 1):
            if not l.strip() or l.startswith('#'): continue
            i, _, t = l.partition('|'); assert _, f'{p.name}:{ln} no separator'
            assert i.strip() not in o, f'{p.name}:{ln} duplicate {i}'
            o[i.strip()] = t.strip()
    return o
def norm(t):
    t = t.replace('…', '...').replace('“', '"').replace('”', '"').replace('’', "'").replace('‘', "'")
    return re.sub(r'(?<!^)(?<!\\n)(?<! ) {2,}', ' ', t)   # keep indents (choice menus)
def wrap(t):
    """balanced wrap: fewest lines, then least raggedness"""
    out = []
    for para in t.split('\\n'):
        w = para.split(' '); n = len(w)
        @lru_cache(None)
        def best(i):
            if i == n: return (0, 0, ())
            r = None
            for j in range(i+1, n+1):
                pw = font.width(' '.join(w[i:j]))
                if pw > MAXW and j > i+1: break
                l, c, rest = best(j); k = (l+1, c+(MAXW-pw)**2, (' '.join(w[i:j]),)+rest)
                if r is None or k[:2] < r[:2]: r = k
            return r
        out += best(0)[2]
    return out
def compose(jp, t):
    n = jp.split('\n')[0]; return '\n'.join([SPK[n]]+wrap(norm(t)))
def problems(i, jp, t):
    e = []; t = norm(t)
    bad = {c for c in t.replace('\\n', '') if c not in font.CODE or c == '\x7f'}
    if bad: return [f'characters not in font: {bad}']
    if jp.split('\n')[0] not in SPK: return ['unknown speaker '+jp.split('\n')[0]]
    ls = wrap(t)
    if len(ls) > MAXL: e.append(f'{len(ls)} lines (max {MAXL}): {sum(map(font.width, ls))}px')
    if any(font.width(l) > MAXW for l in ls): e.append('word wider than box')
    n = len(compose(jp, t))
    if n > MAXC: e.append(f'{n} characters incl. name (max {MAXC})')
    mixed = '「' in jp and '（' in jp
    if not mixed and '「' in jp and t.startswith('('): e.append('source is speech, not thought')
    if not mixed and '（' in jp.split('\n', 1)[-1][:1] and not (t.startswith('(') and t.endswith(')')): e.append('source is a thought: wrap in ( )')
    return e
def blank(jp): return not jp.replace('\u3000', '').strip()
def names(): return [f'IMSTG{i:02d}' for i in range(15)]+['MSG']
def check(sel, quiet=False):
    bad = 0; tot = done = 0
    for n in sel:
        s = source(n); t = load(n); need = [i for i in s if not blank(s[i])]; miss = [i for i in need if not t.get(i)]
        for i in t:
            if i not in s: print(n, i, 'unknown id'); bad += 1
        for i in need:
            if t.get(i):
                for e in problems(i, s[i], t[i]): bad += 1; print(i, e, '|', t[i])
        tot += len(need); done += len(need)-len(miss)
        if not quiet: print(f'{n}: {len(need)-len(miss)}/{len(need)}'+(f' missing {miss[:6]}...' if miss and len(miss) < len(need) else ''))
    print(f'{done}/{tot} translated, {bad} problems'); return bad
def composed(name):
    s = source(name); t = load(name); return {i: (' ' if blank(s[i]) else compose(s[i], t[i])) for i in s if blank(s[i]) or t.get(i)}
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    if sys.argv[1] == 'unpack':      # never over existing .txt files
        for n in names():
            if not list(EN.glob(n+'*.txt')): (EN/f'{n}.txt').write_text(''.join(f'{i}|{t}\n' for i, t in load(n).items()), 'utf8'); print(n)
        sys.exit()
    if sys.argv[1] == 'check': sys.exit(check(sys.argv[2:] or names()) > 0)
    n = sys.argv[2]; s = source(n); t = load(n); ks = list(s); a, b = (int(x) for x in (sys.argv[3:5] or (0, 9999)))
    for i in ks[a:b]: print(i, s[i].replace('\n', '／')); (i in t) and print('      ', t[i])
