
import json
src=json.load(open('source/sides.json')); order=src['order']
blocks=open('source/merged.ged',encoding='utf-8').read().split('\n0 ')
recs={}
for b in blocks:
    p=b.split(' ',2)
    if len(p)>1 and p[1].startswith('@'): recs[p[1]]=b
sides=json.load(open('public/data/sides.json'))
for i in [104435,14975,17988,10545,24834,30033,8974]:
    print('=====',i,order[i],sides[i]); print(recs[order[i]][:1500])
