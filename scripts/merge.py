#!/usr/bin/env python3
"""Merge flinns.ged (Mum) + CRYER.ged (Dad) into one GEDCOM rooted on Jack Cryer.
Shared people are deduplicated by FamilySearch id (_FSFTID). Writes:
  source/merged.ged, source/sides.json (gid -> f|c|b), source/merge-report.json
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
import os
FL = Path(os.environ.get('FLINNS_GED', '/workspace/flinns/flinns.ged')); CR = Path(os.environ.get('CRYER_GED', '/workspace/uploads/CRYER.ged'))
OUTG = ROOT/'source'/'merged.ged'
DROP1 = {'BAPL','CONL','ENDL','SLGC','SLGS','WAC','_UID','CHAN','FAMC','FAMS','HUSB','WIFE','CHIL'}

def load(path, pfx):
    indi = {}; fam = {}; order_i=[]; order_f=[]
    cur=None; kind=None; skip=False
    with path.open(encoding='utf-8-sig', errors='replace') as f:
        for line in f:
            line=line.rstrip('\r\n')
            if not line or not line[0].isdigit(): continue
            if line.startswith('0 '):
                m = re.match(r'0 (@[^@]+@) (INDI|FAM)\b', line)
                cur=None; kind=None
                if m:
                    gid=m.group(1); kind=m.group(2)
                    rec={'gid':gid,'lines':[],'fsid':None,'h':None,'w':None,'ch':[]}
                    if kind=='INDI': indi[gid]=rec; order_i.append(gid)
                    else: fam[gid]=rec; order_f.append(gid)
                    cur=rec
                continue
            if cur is None: continue
            lv=line[0]; parts=line.split(' ',2); tag=parts[1] if len(parts)>1 else ''; val=parts[2] if len(parts)>2 else ''
            if lv=='1':
                skip = tag in DROP1
                if tag=='_FSFTID': cur['fsid']=val.strip()
                elif tag=='HUSB': cur['h']=val.strip()
                elif tag=='WIFE': cur['w']=val.strip()
                elif tag=='CHIL': cur['ch'].append(val.strip())
            if not skip: cur['lines'].append(line)
    return indi, fam, order_i, order_f

fi, ff, foi, fof = load(FL,'F'); print('flinn', len(fi), len(ff), file=sys.stderr)
ci, cf, coi, cof = load(CR,'C'); print('cryer', len(ci), len(cf), file=sys.stderr)
fs_f = {r['fsid']: g for g,r in fi.items() if r['fsid']}
# canonical person ids
pmap_f = {g: '@IF'+g[2:] for g in fi}
pmap_c = {}
shared = set()
for g,r in ci.items():
    if r['fsid'] and r['fsid'] in fs_f:
        pmap_c[g] = pmap_f[fs_f[r['fsid']]]; shared.add(pmap_c[g])
    else:
        pmap_c[g] = '@IC'+g[2:]
people = {}   # newid -> lines
side = {}
for g in foi:
    people[pmap_f[g]] = fi[g]['lines']; side[pmap_f[g]]='f'
for g in coi:
    n=pmap_c[g]
    if n in people: side[n]='b'
    else: people[n]=ci[g]['lines']; side[n]='c'
# families
fams = {}  # newfid -> dict(h,w,ch list, lines)
bycouple = {}; bysingle = defaultdict(list)
def addfam(fid, r, pm):
    h = pm.get(r['h']) if r['h'] else None
    w = pm.get(r['w']) if r['w'] else None
    ch = [pm[c] for c in r['ch'] if c in pm]
    return h,w,ch
for g in fof:
    h,w,ch = addfam(g, ff[g], pmap_f); nid='@FF'+g[2:]
    fams[nid]={'h':h,'w':w,'ch':ch,'lines':ff[g]['lines'],'src':'f'}
    if h and w: bycouple.setdefault((h,w), nid)
    else: bysingle[(h,w)].append(nid)
merged_f = 0
for g in cof:
    h,w,ch = addfam(g, cf[g], pmap_c)
    target=None
    if h and w:
        target = bycouple.get((h,w))
    else:
        for nid in bysingle.get((h,w), []):
            if set(fams[nid]['ch']) & set(ch): target=nid; break
    if target:
        merged_f += 1
        for c in ch:
            if c not in fams[target]['ch']: fams[target]['ch'].append(c)
        fams[target]['src']='b'
    else:
        nid='@FC'+g[2:]
        fams[nid]={'h':h,'w':w,'ch':ch,'lines':cf[g]['lines'],'src':'c'}
        if h and w: bycouple.setdefault((h,w), nid)
        else: bysingle[(h,w)].append(nid)
# Jack
HELEN = pmap_f['@I1@']; SCOTT = pmap_c['@I1@']
assert 'Helen' in fi['@I1@']['lines'][0] and 'Scott' in ci['@I1@']['lines'][0]
JACK='@J1@'
people[JACK] = ['1 NAME Jack /Cryer/','2 GIVN Jack','2 SURN Cryer','1 SEX M']; side[JACK]='b'
fams['@FJ1@'] = {'h':SCOTT,'w':HELEN,'ch':[JACK],'lines':[],'src':'b'}
side[HELEN]='b' if side[HELEN]=='b' else 'f'
# rebuild links
famc = defaultdict(list); famsl = defaultdict(list)
for nid, f in fams.items():
    for par in (f['h'], f['w']):
        if par: famsl[par].append(nid)
    for c in f['ch']: famc[c].append(nid)
order = [JACK] + [k for k in people if k != JACK]
with OUTG.open('w', encoding='utf-8') as o:
    o.write('0 HEAD\n1 SOUR SiblingTreeMerge\n1 CHAR UTF-8\n')
    for pid in order:
        o.write(f'0 {pid} INDI\n')
        for l in people[pid]: o.write(l+'\n')
        for x in famc[pid]: o.write(f'1 FAMC {x}\n')
        for x in famsl[pid]: o.write(f'1 FAMS {x}\n')
    for nid, f in fams.items():
        o.write(f'0 {nid} FAM\n')
        if f['h']: o.write(f"1 HUSB {f['h']}\n")
        if f['w']: o.write(f"1 WIFE {f['w']}\n")
        for c in f['ch']: o.write(f'1 CHIL {c}\n')
        for l in f['lines']: o.write(l+'\n')
    o.write('0 TRLR\n')
json.dump({'order': order, 'side': ''.join(side[p] for p in order), 'helen': HELEN, 'scott': SCOTT, 'jack': JACK,
           'fs': {pmap_f[g]: r['fsid'] for g,r in fi.items() if r['fsid']} | {pmap_c[g]: r['fsid'] for g,r in ci.items() if r['fsid']}},
          open(ROOT/'source'/'sides.json','w'))
rep = {'flinnPeople': len(fi), 'cryerPeople': len(ci), 'sharedByFsid': len(shared), 'merged': len(people),
       'flinnOnly': sum(1 for v in side.values() if v=='f'), 'cryerOnly': sum(1 for v in side.values() if v=='c'),
       'both': sum(1 for v in side.values() if v=='b'), 'families': len(fams), 'familiesMerged': merged_f}
json.dump(rep, open(ROOT/'source'/'merge-report.json','w'), indent=1); print(rep)
