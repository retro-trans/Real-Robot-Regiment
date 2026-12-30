"""Terminology audit: for a Japanese term list every English line that lacks the approved word.
terms.py            audit all rules in work/glossary/terms.json ; terms.py find JP  -> JP/EN pairs"""
import json, re, sys
import script
ROOT = script.ROOT if hasattr(script, 'ROOT') else None
def rows():
    from pathlib import Path
    src = Path(__file__).resolve().parents[1]/'work/source/script'
    for p in sorted(src.glob('*.json')):
        name = 'MSG' if p.stem.startswith('MSG') else p.stem
        t = script.load(name)
        for r in json.loads(p.read_text('utf8')):
            if r['id'] in t: yield r['id'], r['jp'], t[r['id']]
if __name__ == '__main__':
    from pathlib import Path
    if sys.argv[1:2] == ['find']:
        for i, j, e in rows():
            if re.search(sys.argv[2], j.replace('\n', '').replace('\u3000', '')): print(i, re.sub(r'\s+', ' ', j), '\n    ->', e)
    else:
        for jp, en in json.loads((Path(__file__).resolve().parents[1]/'work/glossary/terms.json').read_text('utf8')).items():
            bad = [(i, e) for i, j, e in rows() if re.search(jp, re.sub(r'\s', '', j).split('「', 1)[-1]) and not re.search(en, e, re.I)]
            if bad: print(f'## {jp} !~ {en}: {len(bad)}'); [print('  ', i, e[:150]) for i, e in bad[:12]]
