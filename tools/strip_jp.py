"""Write the committable English-only copies: work/translation/en/json/<NAME>.en.json = {id: text}.
Run before every commit. Fails if any Japanese script text is left in a file that would be committed."""
import json, re, sys
from pathlib import Path
import script
OUT = script.EN/'json'; JP = re.compile('[ぁ-んァ-ヶ一-龠]')
OUT.mkdir(exist_ok=True); n = 0
for k in script.names():
    t = script.load(k); n += len(t); (OUT/f'{k}.en.json').write_text(json.dumps(t, ensure_ascii=False, indent=0), 'utf8')
bad = [str(p) for p in [*script.EN.rglob('*.json'), *script.EN.glob('*.txt')] if JP.search(p.read_text('utf8'))]
print(n, 'records written to', OUT); sys.exit(f'Japanese text in {bad}' if bad else 0)
