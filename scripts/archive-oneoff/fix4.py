
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/postprocess.py'); s=p.read_text()
a="and (dy[i] is None or dy[i]>=by[i])]"; assert a in s
s=s.replace(a, "and by[i]>=-3000 and (dy[i] is None or 0<=dy[i]-by[i]<=120)]")
a="        while len(row)<5: row.append([])\n        row.append(cnt)"; assert a in s
s=s.replace(a, "        while len(row)<5: row.append([])\n        del row[5:]\n        row.append(cnt)")
p.write_text(s)
