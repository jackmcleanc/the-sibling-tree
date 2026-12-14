
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/postprocess.py'); s=p.read_text()
a="for _i,_r in recs.items():\n    by[_i] = _r.get('b', by[_i]); dy[_i] = _r.get('d', dy[_i])\n"
assert a in s
s=s.replace(a, a+'''def _impossible(par, c):
    pb, pd, cb, cd = by[par], dy[par], by[c], dy[c]
    if pb is not None and cb is not None:
        return (cb - pb) > 110 or (cb - pb) < 10
    if pd is not None and cb is not None and cb - pd > 100: return True
    if pb is not None and cd is not None and pb - cd > 0: return True
    return False
_cut = 0
for c in range(N):
    keep = [par for par in parents[c] if not _impossible(par, c)]
    _cut += len(parents[c]) - len(keep)
    parents[c] = keep
print('postprocess: severed', _cut, 'impossible parent-child edges')
''',1)
p.write_text(s); print('ok')
