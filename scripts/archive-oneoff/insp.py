
import json
src=json.load(open('source/sides.json')); order=src['order']
txt=open('source/merged.ged',encoding='utf-8').read().split('\n0 ')
recs={b.split(' ',2)[1]:b for b in txt if b.startswith('@')}
ch,pa=order[96827],order[97481]
print(ch,pa, src['fs'].get(ch), src['fs'].get(pa))
for g in [ch,pa]:
    print(recs[g][:700]); print('======')
for b in txt:
    if ch in b and b.split(' ',2)[1].startswith('@F'): print(b[:500]); print('--')
