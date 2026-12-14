
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/places_family.py'); s=p.read_text()
s=s.replace("'caldecote', 'catworth', 'chesterton',", "'caldecote', 'catworth',")
s=s.replace("'oldhurst', 'orton',", "'oldhurst',")
a="    for v in HUNT_NEAR:\n        if word(n, v) or anycomp(n, [v]):\n            return True\n    return False"
assert a in s
s=s.replace(a, "    if word(n, 'rampton', 'stow-cum-quy', 'stow cum quy', 'cambridge'): return False\n    if word(n, 'childerley'): return True\n    for v in HUNT_NEAR:\n        if word(n, v) or anycomp(n, [v]):\n            return True\n    return False")
# notable spots
spots = r'''
SPOT_WORDS = re.compile(r"cemetery|churchyard|graveyard|cimetiere|abbey|abbaye|priory|castle|chateau|château|hall\b|manor|cathedral|min[cs]ter|\bchurch\b|eglise", re.I)
wiki = json.load(open(OUT/'wiki.json')) if (OUT/'wiki.json').exists() else {}
def spots_for(place_entry):
    people = {}
    for g in ('exact', 'nearby'):
        for x in place_entry['groups'][g]['people']:
            people[x['i']] = x
    spots = {}
    def addspot(label, kind, pid, evidence):
        key = label.lower()
        sp = spots.setdefault(key, {'name': label, 'kind': kind, 'people': {}})
        sp['people'].setdefault(pid, set()).add(evidence)
    for pid, x in people.items():
        rec = recs.get(pid, {})
        for e in x['ev']:
            if SPOT_WORDS.search(e['p']):
                kind = 'burial place' if e['k'] in ('burial', 'death') else 'place in their record'
                if re.search(r'cemetery|churchyard|graveyard', e['p'], re.I) or e['k'] == 'burial': kind = 'burial place'
                label = e['p']
                addspot(label, kind, pid, e['k'] + ': ' + e['p'])
        blob = ' '.join([rec.get('n') or '', x['n']])
        w = wiki.get(str(pid))
        if w and w.get('s'): blob += ' ' + w['s']
        for m in re.finditer(r"((?:Ch[aâ]teau|Castle|Abbey|Priory|Hall|Manor)\s+(?:de\s+|of\s+)?[A-Z][\w'’-]+|(?:[A-Z][\w'’-]+\s+)+(?:Castle|Abbey|Priory|Hall|Manor|Cemetery|Churchyard))", blob):
            label = m.group(1).strip()
            # only keep if the spot names this place's area
            if any(v in label.lower() for v in AREA[place_entry['key']]):
                src_ = 'Wikipedia summary' if w and label in (w.get('s') or '') else 'name or title in the record'
                addspot(label, 'named in ' + src_, pid, src_)
    out = []
    for sp in spots.values():
        out.append({'name': sp['name'], 'kind': sp['kind'], 'people': [{'i': pid, 'n': people[pid]['n'], 's': people[pid]['s'], 'why': sorted(ev)} for pid, ev in sp['people'].items()]})
    out.sort(key=lambda r: (-len(r['people']), r['name']))
    return out

AREA = {
 'ramsey': ['ramsey'],
 'huntingdon': ['huntingdon', 'kimbolton', 'sawtry', 'saltre', 'sawtry'],
 'southend': ['southend', 'rayleigh', 'rochford', 'hadleigh', 'prittlewell', 'leigh', 'southchurch'],
 'west-bridgford': ['nottingham', 'bridgford', 'wilford', 'wollaton'],
 'st-agnes': ['truro', 'agnes', 'cornwall'],
 'josselin': ['josselin', 'porhoet', 'porhoët'],
 'billio': ['billio', 'bel-air'],
}
'''
anchor = "out = []\nfor P in PL:"
assert anchor in s
s = s.replace(anchor, spots + "\n" + anchor, 1)
s = s.replace("    out.append({'key': P['key'], 'name': P['name'],", "    entry = {'key': P['key'], 'name': P['name'],", 1)
s = s.replace("'groups': groups})\n    print(", "'groups': groups}\n    entry['spots'] = spots_for(entry)\n    out.append(entry)\n    print(", 1)
p.write_text(s); print('ok')
