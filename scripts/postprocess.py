#!/usr/bin/env python3
"""Side tags, Mum-vs-Dad comparison and the Hidden Overlap Detector for The Sibling Tree."""
import json, re, unicodedata
from collections import Counter, defaultdict, deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'public'/'data'
src = json.load(open(ROOT/'source'/'sides.json'))
order = src['order']; idx = {g:i for i,g in enumerate(order)}
fileside = src['side']; fsid = src['fs']
HELEN, SCOTT, JACK = idx[src['helen']], idx[src['scott']], idx[src['jack']]
N = len(order)
# parse merged
name = ['']*N; surn=['']*N; givn=['']*N; by=[None]*N; dy=[None]*N; bpl=['']*N
famc = defaultdict(list); fam = {}
cur=None; curf=None; ev=None
def yr(v):
    m = re.findall(r'(\d{3,4})', v); 
    if not m: return None
    y=int(m[-1]) if 'BET' not in v else int(m[0])
    return -y if re.search(r'B\.?C', v) else y
with open(ROOT/'source'/'merged.ged', encoding='utf-8') as f:
    for line in f:
        line=line.rstrip('\n'); p=line.split(' ',2); lv=p[0]; tag=p[1] if len(p)>1 else ''; val=p[2] if len(p)>2 else ''
        if lv=='0':
            cur=curf=None
            if val=='INDI': cur=idx[tag]
            elif val=='FAM': curf=tag; fam[tag]=[None,None,[]]
            continue
        if cur is not None:
            if lv=='1':
                ev=tag
                if tag=='NAME': name[cur]=val.replace('/','').strip()
                elif tag=='FAMC': famc[cur].append(val)
            elif lv=='2':
                if ev=='NAME' and tag=='GIVN': givn[cur]=val
                elif ev=='NAME' and tag=='SURN': surn[cur]=val
                elif ev=='BIRT' and tag=='DATE': by[cur]=yr(val)
                elif ev=='DEAT' and tag=='DATE': dy[cur]=yr(val)
                elif ev=='BIRT' and tag=='PLAC': bpl[cur]=val
                elif ev=='CHR' and tag=='DATE' and by[cur] is None: by[cur]=yr(val)
        elif curf:
            if lv=='1' and tag=='HUSB': fam[curf][0]=idx[val]
            elif lv=='1' and tag=='WIFE': fam[curf][1]=idx[val]
parents = [[] for _ in range(N)]
for c, fl in famc.items():
    for fid in fl:
        for par in fam[fid][:2]:
            if par is not None and par!=c and par not in parents[c]: parents[c].append(par)
def _impossible(par, c):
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
def ancestors(root):
    gen={root:0}; pred={root:-1}; q=deque([root])
    while q:
        x=q.popleft()
        for par in parents[x]:
            if par not in gen:
                gen[par]=gen[x]+1; pred[par]=x; q.append(par)
    return gen, pred
hg, hp = ancestors(HELEN); sg, sp = ancestors(SCOTT)
common = (set(hg)&set(sg)) - {HELEN, SCOTT}
print('Helen ancestors', len(hg)-1, 'Scott ancestors', len(sg)-1, 'common', len(common))
# side tags: ancestry for Jack's ancestors, else which file(s)
side = list(fileside)
for i in hg: side[i] = 'b' if i in common else 'f'
for i in sg:
    if i not in common: side[i] = 'c'
side[JACK]='b'; side[HELEN]='f'; side[SCOTT]='c'
sides = ''.join(side)
(OUT/'sides.json').write_text(json.dumps(sides))
# people shards for country / public data
recs = {}
for pth in (OUT/'people').glob('*.json'):
    for r in json.loads(pth.read_text()): recs[r['i']] = r
for _i,_r in recs.items():
    by[_i] = _r.get('b', by[_i]); dy[_i] = _r.get('d', dy[_i])
def junk(n): return (not n) or bool(re.search(r'generations|unknown|\bmis\b|unnamed|no name|n\.n\.', n, re.I))
def nm(i): return recs.get(i,{}).get('n') or name[i]
def chain(pred, x):
    out=[]
    while x!=-1: out.append(x); x=pred[x]
    return out  # from ancestor down to root
def stub(i): 
    r=recs.get(i,{}); return {'i':i,'n':nm(i),'b':by[i],'d':dy[i],'c':r.get('bc') or ''}
# lowest common ancestors: no child of theirs (on Helen or Scott line) is also common
childof = defaultdict(set)
for c in range(N):
    for par in parents[c]: childof[par].add(c)
lca = [c for c in common if not any(ch in common for ch in childof[c])]
lca.sort(key=lambda c: (hg[c]+sg[c], hg[c], by[c] if by[c] is not None else 9999))
def couple_key(c):
    # group husband+wife who are both LCAs into one entry
    return c
found=[]; seen=set()
for c in lca:
    if c in seen: continue
    seen.add(c)
    pathH=[stub(x) for x in chain(hp,c)]; pathS=[stub(x) for x in chain(sp,c)]
    found.append({'anc':stub(c),'fs':bool(fsid.get(order[c])),'genHelen':hg[c],'genScott':sg[c],'genJack':min(hg[c],sg[c])+1,
                  'jackSteps':[hg[c]+1, sg[c]+1],'side':side[c],
                  'confidence':'certain: same FamilySearch ID in both files' if order[c] in fsid else 'linked in merged tree',
                  'pathHelen':pathH,'pathScott':pathS})
# relationship of Helen & Scott via nearest
def cousin(a,b):
    lo, hi = min(a,b), max(a,b)
    if lo==1: return 'sibling' if hi==1 else 'aunt/uncle line'
    n=lo-1; rem=hi-lo
    o = {1:'1st',2:'2nd',3:'3rd'}.get(n, f'{n}th')
    return f"{o} cousins" + ('' if rem==0 else f" {['','once','twice','three times'][rem] if rem<4 else str(rem)+' times'} removed")
nearest = found[0] if found else None
# source-only check: Helen ancestors in flinns.ged vs Scott ancestors in CRYER.ged by FamilySearch id
# (fileside 'b' means the person's FS id is in both files)
fs_common = sum(1 for c in common if order[c] in fsid)
# name/year matching among non-merged ancestors
def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z ]','',s).strip()
def key(i):
    g = norm(givn[i] or name[i]).split(); s = norm(surn[i])
    if not g or not s or by[i] is None: return None
    return (g[0], s)
hk = defaultdict(list)
for i in hg:
    if i in common or i==HELEN: continue
    k=key(i)
    if k: hk[k].append(i)
cands=[]
for j in sg:
    if j in common or j==SCOTT: continue
    k=key(j)
    if not k or k not in hk: continue
    for i in hk[k]:
        if i==j or abs(by[i]-by[j])>1: continue
        score = 60 + (20 if by[i]==by[j] else 10)
        dmatch = dy[i] is not None and dy[j] is not None and abs(dy[i]-dy[j])<=1
        pmatch = bpl[i] and bpl[j] and norm(bpl[i]).split(' ')[0]==norm(bpl[j]).split(' ')[0]
        if dy[i] is not None and dy[j] is not None and not dmatch: continue
        score += 15 if dmatch else 0
        score += 10 if pmatch else 0
        if score>=95:
            cands.append({'mum':stub(i),'dad':stub(j),'genHelen':hg[i],'genScott':sg[j],'score':min(score,99),
                          'why':', '.join(x for x in ['same name', 'same birth year' if by[i]==by[j] else 'birth year within 1', 'same death year' if dmatch else '', 'same birthplace' if pmatch else ''] if x)})
cands.sort(key=lambda r:(r['genHelen']+r['genScott']))
# exclusive-side crossings
def side_people(s): return [i for i in range(N) if side[i]==s]
anc_f=[i for i in hg if side[i]=='f' and i!=HELEN]; anc_c=[i for i in sg if side[i]=='c' and i!=SCOTT]
def surn_counter(ids): return Counter(surn[i].strip().title() for i in ids if surn[i].strip() and not junk(surn[i]) and len(surn[i])>1)
def country_counter(ids): return Counter(recs.get(i,{}).get('bc') for i in ids if recs.get(i,{}).get('bc'))
def cent_counter(ids): return Counter((by[i]//100)*100 for i in ids if by[i] is not None)
sf, sc = surn_counter(anc_f), surn_counter(anc_c)
shared_surn = sorted(set(sf)&set(sc), key=lambda k: -(min(sf[k],sc[k])))[:16]
cf_, cc_ = country_counter(anc_f), country_counter(anc_c)
shared_cty = sorted(set(cf_)&set(cc_), key=lambda k:-(cf_[k]+cc_[k]))[:12]
# place crossings: same birthplace town and same century
pl = defaultdict(lambda: [[],[]])
for i in anc_f:
    if by[i] is not None and bpl[i]: pl[(bpl[i].split(',')[0].strip(), (by[i]//100)*100)][0].append(i)
for i in anc_c:
    if by[i] is not None and bpl[i]: pl[(bpl[i].split(',')[0].strip(), (by[i]//100)*100)][1].append(i)
cross = sorted(((k,v) for k,v in pl.items() if v[0] and v[1] and k[0] and not junk(k[0])), key=lambda kv: -(len(kv[1][0])*len(kv[1][1])))[:12]
cent_f, cent_c = cent_counter(anc_f), cent_counter(anc_c)
overlap = {
  'checked': {'helenAncestors': len(hg)-1, 'scottAncestors': len(sg)-1, 'flinnFile': 100303, 'cryerFile': 65025,
              'sharedFsIds': sum(1 for v in fileside if v=='b')-1, 'methods': ['FamilySearch tree IDs (_FSFTID) on every record in both GEDCOMs', 'normalised first name + surname with birth year within 1 year, death year and birthplace compared']},
  'commonAncestors': len(common), 'commonByFsId': fs_common, 'lowestCommon': len(lca),
  'nearest': found[:40],
  'helenScottRelation': cousin(nearest['genHelen'], nearest['genScott']) if nearest else None,
  'nameMatches': cands[:25], 'nameMatchCount': len(cands),
  'sharedSurnames': [{'n':k,'mum':sf[k],'dad':sc[k]} for k in shared_surn],
  'sharedCountries': [{'n':k,'mum':cf_[k],'dad':cc_[k]} for k in shared_cty],
  'crossings': [{'place':k[0],'c':k[1],'mum':[stub(i) for i in v[0][:3]],'dad':[stub(i) for i in v[1][:3]],'nMum':len(v[0]),'nDad':len(v[1])} for k,v in cross],
  'centuries': [{'c':c,'mum':cent_f.get(c,0),'dad':cent_c.get(c,0)} for c in sorted(set(cent_f)|set(cent_c)) if cent_f.get(c,0)+cent_c.get(c,0)>=20],
}
(OUT/'overlap.json').write_text(json.dumps(overlap, ensure_ascii=False, separators=(',',':')))
# compare
famous = json.load(open(OUT/'famous.json'))
def block(s):
    ids=[i for i in range(N) if side[i]==s]
    anc=[i for i in ids if (i in hg or i in sg) and i not in (JACK,)]
    dated=[i for i in anc if by[i] is not None and not junk(name[i]) and by[i]>=-3000 and (dy[i] is None or 0<=dy[i]-by[i]<=120)]
    e=min(dated, key=lambda i: by[i]) if dated else None
    return {'people':len(ids),'ancestors':len(anc),'earliest': stub(e) if e is not None else None,
            'surnames':[[k,v] for k,v in surn_counter(anc).most_common(6)],
            'homelands':[[k,v] for k,v in country_counter(anc).most_common(6)],
            'famous': sum(1 for r in famous if side[r['i']]==s)}
compare = {'f':block('f'),'c':block('c'),'b':block('b'),
           'rule':"Jack's direct ancestors are tagged by line: only through Mum (Flinn), only through Dad (Cryer), or through both. Everyone else is tagged by which GEDCOM holds them; people in both files count as Both.",
           'fileCounts': json.load(open(ROOT/'source'/'merge-report.json'))}
(OUT/'compare.json').write_text(json.dumps(compare, ensure_ascii=False, separators=(',',':')))
# map: side mix per place from named people
for pth in (OUT/'map').glob('*.json'):
    if not re.match(r'^\d+\.json$|^m\d+\.json$', pth.name): continue
    d=json.loads(pth.read_text())
    if not isinstance(d, dict) or 'p' not in d: continue
    for row in d['p']:
        ppl = row[4] if len(row)>4 and row[4] else []
        cnt=[0,0,0]
        for per in ppl: cnt['fcb'.index(side[per[0]])]+=1
        while len(row)<5: row.append([])
        del row[5:]
        row.append(cnt)
    pth.write_text(json.dumps(d, ensure_ascii=False, separators=(',',':')))
summ = json.load(open(OUT/'summary.json'))
summ['sides'] = {'flinn': sides.count('f'), 'cryer': sides.count('c'), 'both': sides.count('b')}
summ['merge'] = compare['fileCounts']
summ['overlap'] = {'commonAncestors': len(common), 'lowestCommon': len(lca), 'nearestGenJack': nearest['genJack'] if nearest else None,
                   'nearest': nearest['anc']['n'] if nearest else None, 'relation': overlap['helenScottRelation']}
(OUT/'summary.json').write_text(json.dumps(summ, ensure_ascii=False, separators=(',',':')))
print(json.dumps(summ['sides']), json.dumps(summ['overlap']))
for r in found[:8]:
    print(r['anc']['n'], r['anc']['b'], 'H', r['genHelen'], 'S', r['genScott'], '->', ' / '.join(x['n'] for x in r['pathHelen'][:4]), '|', ' / '.join(x['n'] for x in r['pathScott'][:4]))
print('name matches', len(cands), [ (c['mum']['n'],c['mum']['b'],c['genHelen'],c['genScott']) for c in cands[:5]])
print({k:{kk:(vv if kk!='earliest' else (vv or {}).get('n')) for kk,vv in v.items()} for k,v in compare.items() if k in 'fcb'})
