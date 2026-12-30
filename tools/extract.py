"""Export script records. work/source/script/{IMSTGxx,MSGxxx}.json : [{id, name, jp, refs, used, off}]
IMSTG = briefing overlays (pointer words); MSG = in-mission messages inside RRR.DAT (file index)."""
import json, re, struct
from ee import Mod, R
from dat import D, chain
OUT = R.parents[0]/'script'
JP = re.compile('[ぁ-んァ-ヶ一-龠]')
def code_refs(m, n):
    """addresses of data words loaded by code through lui/lw pairs"""
    s = set(); lui = {}
    for a in range(m.base+0x80, m.base+n, 4):
        w = m.w(a); op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff; im -= 65536*(im > 32767)
        if op == 15: lui[rt] = (w & 0xffff) << 16
        elif op in (9, 35) and rs in lui: s.add(lui[rs]+im)
    return s
def overlay(i):
    m = Mod(f'BINM/STG/STG{i:02d}/IMSTG{i:02d}.BIN'); used = code_refs(m, m.tsize); rec = {}
    for al, a in [(16, a) for a in range(m.base+0x80, m.end-3, 4)]+[(8, a) for a in range(m.base+0x80, m.end-3, 4)]:
        v = m.w(a)      # strings under 16 bytes are only 8-aligned: second pass, so the older record IDs keep their numbers
        if not (m.base+0x80 <= v < m.end) or v % al or (al == 8 and not v & 15) or m.b[v-m.base-1]: continue
        raw = m.cstr(v)
        try: s = raw.decode('cp932')
        except UnicodeDecodeError: continue
        if len(raw) >= 2 and all(c == '\n' or c >= ' ' for c in s) and (JP.search(s) or '…' in s or '「' in s or '\u3000' in s):
            rec.setdefault(v, []).append(a)
    out = []
    for k, (v, refs) in enumerate(rec.items()):
        s = m.cstr(v).decode('cp932')
        out.append(dict(id=f'S{i:02d}.{k:04d}', off=v-m.base, size=len(m.cstr(v)), refs=[r-m.base for r in refs], used=any(r in used for r in refs), jp=s))
    return out
def msgfile(idx, k, z):
    b = D[k*2048:k*2048+z]; o, = struct.unpack_from('<I', b, 8); n, = struct.unpack_from('<H', b, o+2)
    p = o+4+n*8; out = []
    for i in range(n):
        e = b[o+4+i*8:o+12+i*8]; L = e[3]; s = b[p:p+L]; assert b[p+L] == 0, (idx, i)
        out.append(dict(id=f'M{idx}.{i:02d}', hdr=e.hex(), jp=s.decode('cp932'))); p += L+1
    return out, p-o, b[p]
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); tot = 0
    for i in range(15):
        r = overlay(i); u = [x for x in r if x['used']]; tot += len(u)
        (OUT/f'IMSTG{i:02d}.json').write_text(json.dumps(r, ensure_ascii=False, indent=0), 'utf8')
        print(i, len(r), 'used', len(u), 'chars', sum(len(x['jp']) for x in u), 'used-no-bracket', sum('「' not in x['jp'] and '（' not in x['jp'] for x in u))
    c = chain()[0]; mt = 0
    for idx in range(264, 330):
        k, z, _ = c[idx]; b = D[k*2048:k*2048+16]
        if struct.unpack_from('<I', b)[0] != 16: continue
        try: r, n, kl = msgfile(idx, k, z)
        except Exception as e: print('skip', idx, repr(e)); continue
        (OUT/f'MSG{idx}.json').write_text(json.dumps(r, ensure_ascii=False, indent=0), 'utf8'); mt += len(r)
    print('messages', mt, 'briefing used', tot)
