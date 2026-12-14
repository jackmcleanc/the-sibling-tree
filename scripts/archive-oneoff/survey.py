
import sys, json
sys.path.insert(0,'scripts')
import build_sibling as B
from pathlib import Path
people, families = B.parse_gedcom(Path('source/merged.ged'))
B.finish_names(people)
sp, ch = B.link_families(people, families)
def Y(dt): return dt['y'] if dt and dt.get('y') is not None else None
def why(par, c):
    P, C = people[par], people[c]
    pb, pd, cb, cd = Y(P.birth or P.chris), Y(P.death or P.buri), Y(C.birth or C.chris), Y(C.death or C.buri)
    if pb is not None and cb is not None:
        g = cb-pb
        if g>110: return 'birth gap >110'
        if g<10: return 'birth gap <10'
        return None
    if pd is not None and cb is not None and cb-pd>100: return 'parent died >100y before child born'
    if pb is not None and cd is not None and pb-cd>0: return 'child died before parent born'
    return None
edges=set()
for f in families:
    for par in (f.h,f.w):
        if par is None: continue
        for c in f.ch:
            if c!=par: edges.add((par,c))
bad={}
for e in edges:
    w=why(*e)
    if w: bad[e]=w
from collections import Counter
print('edges',len(edges),'bad',len(bad),Counter(bad.values()))
gaps=sorted(((Y(people[c].birth or people[c].chris)-Y(people[p].birth or people[p].chris)), p,c) for (p,c) in bad if why(p,c)=='birth gap >110')
for g,p,c in gaps[:15]+gaps[-10:]:
    print(g, people[p].display, Y(people[p].birth), '->', people[c].display, Y(people[c].birth))
gs=sorted(((Y(people[c].birth or people[c].chris)-Y(people[p].birth or people[p].chris)), p,c) for (p,c) in bad if why(p,c)=='birth gap <10')
for g,p,c in gs[:10]+gs[-10:]:
    print(g, people[p].display, Y(people[p].birth), '->', people[c].display, Y(people[c].birth))
json.dump([[p,c,w] for (p,c),w in bad.items()], open('/workspace/sibling-tree-site/bad-edges.json','w'))
