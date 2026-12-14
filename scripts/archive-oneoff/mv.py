
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/postprocess.py'); s=p.read_text()
start=s.index("def _impossible(par, c):")
end=s.index("print('postprocess: severed', _cut, 'impossible parent-child edges')\n")+len("print('postprocess: severed', _cut, 'impossible parent-child edges')\n")
block=s[start:end]
s=s[:start]+s[end:]
anchor="def ancestors(root):"
assert anchor in s
s=s.replace(anchor, block+anchor,1)
p.write_text(s); print('moved')
