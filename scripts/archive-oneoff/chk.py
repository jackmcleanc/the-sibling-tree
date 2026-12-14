
import json,glob,re
from collections import defaultdict
src=json.load(open('source/sides.json')); order=src['order']; idx={g:i for i,g in enumerate(order)}
N=len(order)
fam={}; famc=defaultdict(list); cur=None; curf=None
for line in open('source/merged.ged',encoding='utf-8'):
    line=line.rstrip('\n'); p=line.split(' ',2); lv=p[0]; tag=p[1] if len(p)>1 else ''; val=p[2] if len(p)>2 else ''
    if lv=='0':
        cur=curf=None
        if val=='INDI': cur=idx[tag]
        elif val=='FAM': curf=tag; fam[tag]=[None,None]
        continue
    if cur is not None:
        if lv=='1' and tag=='FAMC': famc[cur].append(val)
    elif curf:
        if lv=='1' and tag=='HUSB': fam[curf][0]=idx[val]
        elif lv=='1' and tag=='WIFE': fam[curf][1]=idx[val]
parents=[[] for _ in range(N)]
for c,fl in famc.items():
    for fid in fl:
        for par in fam[fid][:2]:
            if par is not None and par!=c and par not in parents[c]: parents[c].append(par)
recs={}
for pth in glob.glob('public/data/people/*.json'):
    for r in json.load(open(pth)): recs[r['i']]=r
for tgt in [99842]:
    r=recs[tgt]; print(tgt, r['n'], r.get('b'), r.get('d'))
    for c in range(N):
        if tgt in parents[c]:
            rc=recs.get(c,{}); print('  child', c, rc.get('n'), rc.get('b'), rc.get('d'), 'rel', rc.get('r'))
