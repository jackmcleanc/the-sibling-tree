
import json,glob
src=json.load(open('source/sides.json')); order=src['order']
lines=open('source/merged.ged',encoding='utf-8').read().split('\n')
start={}
for k,l in enumerate(lines):
    if l.startswith('0 @'):
        p=l.split(' ')
        if len(p)>2 and p[2]=='INDI': start[p[1]]=k
for i in [14975,17988,10545,24834,30033,8974]:
    k=start[order[i]]; print('=====',i)
    j=k
    while True:
        print(lines[j]); j+=1
        if lines[j].startswith('0 '): break
cache={r[0]:r for r in json.load(open('gazetteer/match-cache.json'))}
for s in ['Ramsey, England','Ramsey, Wiltshire, England','Ramsey, Essex, England','Ramsbury, Wiltshire, England']:
    print(s, cache.get(s))
