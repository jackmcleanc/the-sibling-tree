
import json
a={p['key']:p for p in json.load(open('public/data/places-family.json'))['places']}
wiki=json.load(open('public/data/wiki.json'))
for k,p in a.items():
    ids=set()
    for g in ('exact','nearby'):
        for x in p['groups'][g]['people']: ids.add(x['i'])
    hits=[(i, wiki[str(i)]['s'][:400]) for i in ids if str(i) in wiki]
    print('##',k,len(ids),'wiki',len(hits))
    for h in hits[:8]: print('   ',h)
