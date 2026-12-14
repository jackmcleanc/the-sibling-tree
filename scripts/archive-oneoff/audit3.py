
import json,glob,unicodedata
def norm(s):
    return unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
src=json.load(open('source/sides.json')); order=src['order']; idx={g:i for i,g in enumerate(order)}
ev={}
cur=None; tag1=None; fam={}
for line in open('source/merged.ged',encoding='utf-8'):
    line=line.rstrip('\n'); p=line.split(' ',2); lv=p[0]; tag=p[1] if len(p)>1 else ''; val=p[2] if len(p)>2 else ''
    if lv=='0':
        cur=None
        if val=='INDI': cur=idx[tag]
        elif val=='FAM': cur=tag; fam[tag]={'p':[]}
        continue
    if lv=='1':
        tag1=tag
        if isinstance(cur,str) and tag in ('HUSB','WIFE'): fam[cur][tag]=idx.get(val)
    if tag=='PLAC' and cur is not None:
        if isinstance(cur,int): ev.setdefault(cur,[]).append((tag1,val))
        else: fam[cur]['p'].append(val)
for f in fam.values():
    for k in ('HUSB','WIFE'):
        if k in f:
            for v in f['p']: ev.setdefault(f[k],[]).append(('MARR',v))
fp={p['key']:p for p in json.load(open('public/data/places-family.json'))['places']}
def listed(k):
    s={}
    for g in ('exact','nearby','wider'):
        for x in fp[k]['groups'][g]['people']: s[x['i']]=g
    return s
KW={'ramsey':['ramse'],'huntingdon':['huntingdon','hunts','godmanchester','brampton','hartford'],
 'southend':['southend','prittlewell','leigh','westcliff','shoebury','thorpe bay','eastwood','southchurch','rochford'],
 'west-bridgford':['bridgford','bridgeford','edwalton','ruddington','wilford','nottingham'],
 'st-agnes':['agnes','perran','hawke','mithian','porthtowan','blackwater','redruth','truro','cornwall'],
 'josselin':['josselin','ploermel','guegon','lanouee','hellean','morbihan'],
 'billio':['billio','bel-air','bel air','guehenno','cruguel','plumelec','brevelay','bignan','plaudren','buleon','allouestre','lizio','serent','locmine','morbihan']}
for k,kws in KW.items():
    L=listed(k)
    miss={}
    for pid,es in ev.items():
        for t,v in es:
            n=norm(v)
            if any(w in n for w in kws) and pid not in L:
                miss.setdefault(v,set()).add(pid)
    print('#####',k,'listed',len(L),'unlisted place strings',len(miss))
    for v,s in sorted(miss.items(), key=lambda x:-len(x[1]))[:25]:
        print('   ',len(s),v)
