
import json
from pathlib import Path
def fsorder(path):
    out={}; idx=-1
    with open(path,encoding='utf-8-sig',errors='replace') as fh:
        for line in fh:
            if line.startswith('0 @') and ' INDI' in line: idx+=1
            elif line.startswith('1 _FSFTID ') and idx>=0: out[idx]=line.split(' ',2)[2].strip()
    return out
fl = fsorder(__import__('os').environ.get('FLINNS_GED','/workspace/flinns/flinns.ged'))
mg = {v:k for k,v in fsorder('source/merged.ged').items()}
cache = json.load(open('gazetteer/wiki-summaries.json'))
Path('gazetteer/wiki-summaries.flinn-orig.json').write_text(json.dumps(cache))
new = {}
for pid,row in cache.items():
    fs = fl.get(int(pid)); m = mg.get(fs) if fs else None
    if m is not None: new[str(m)] = row
json.dump(new, open('gazetteer/wiki-summaries.json','w'), ensure_ascii=False, separators=(',',':'))
Path('public/data').mkdir(parents=True, exist_ok=True)
json.dump({p:{'u':r['u'],'s':r['s']} for p,r in new.items() if r.get('s')}, open('public/data/wiki.json','w'), ensure_ascii=False, separators=(',',':'))
print(len(cache), len(new))
