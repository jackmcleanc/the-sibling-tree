#!/usr/bin/env python3
"""Family Places: relatives connected to seven places that matter to Jack's family.

Every place field in the merged GEDCOM is searched: birth, christening, death and
burial of each person, plus marriage places (credited to both spouses).
Matches are split into exact place and nearby area (within about 10-15 miles). No county-wide group.
"""
import json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'public'/'data'
src = json.load(open(ROOT/'source'/'sides.json'))
order = src['order']; idx = {g:i for i,g in enumerate(order)}
sides = json.load(open(OUT/'sides.json'))
recs = {}
for pth in (OUT/'people').glob('*.json'):
    for r in json.loads(pth.read_text()): recs[r['i']] = r

def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii','ignore').decode().lower()
    s = s.replace("'", ' ').replace('.', ' ')
    return re.sub(r'\s+', ' ', s).strip()

def parts(n):
    return [re.sub(r'\b(st|saint)\b', 'st', x.strip()) for x in re.split(r'[,;/()]', n) if x.strip()]

def comp(n, *names):
    ps = parts(n)
    return any(p == x or p.startswith(x + ' ') and False for p in ps for x in names)

def anycomp(n, names):
    ps = parts(n)
    for p in ps:
        for x in names:
            if p == x or re.fullmatch(r'(the )?(parish of )?' + re.escape(x) + r'( (parish|district|registration district|borough|town))?', p):
                return True
    return False

def word(n, *names):
    return any(re.search(r'(^|[^a-z])' + re.escape(x) + r'([^a-z]|$)', n) for x in names)

def region(n, names):
    return anycomp(n, names) or any(re.search(r'(^|[^a-z])' + re.escape(x) + r'([^a-z]|$)', n) for x in names)

HUNTS = ['huntingdonshire', 'hunts', 'cambridgeshire', 'cambs']
EV = {'BIRT':'birth','CHR':'christening','BAPM':'christening','DEAT':'death','BURI':'burial','RESI':'residence','CENS':'census'}
events = []
cur=None; curf=None; ev=None; fam={}
def yr(v):
    m = re.findall(r'(\d{3,4})', v)
    if not m: return None
    y = int(m[-1]); return -y if re.search(r'B\.?C', v) else y
for line in open(ROOT/'source'/'merged.ged', encoding='utf-8'):
    line=line.rstrip('\n'); p=line.split(' ',2); lv=p[0]; tag=p[1] if len(p)>1 else ''; val=p[2] if len(p)>2 else ''
    if lv=='0':
        cur=curf=None; ev=None
        if val=='INDI': cur=idx[tag]
        elif val=='FAM': curf=tag; fam[curf]={'m':[]}
        continue
    if cur is not None:
        if lv=='1': ev = EV.get(tag); evyear=None
        elif lv=='2' and ev:
            if tag=='DATE': evyear = yr(val)
            elif tag=='PLAC': events.append((cur, ev, val.strip(), evyear))
    elif curf:
        if lv=='1':
            ev = 'marriage' if tag=='MARR' else None
            if tag in ('HUSB','WIFE'): fam[curf][tag]=idx.get(val)
        elif lv=='2' and ev:
            if tag=='DATE': fam[curf]['y']=yr(val)
            elif tag=='PLAC': fam[curf]['m'].append((val.strip(), fam[curf].get('y')))
for fid, f in fam.items():
    for pl, y in f['m']:
        for k in ('HUSB','WIFE'):
            if k in f: events.append((f[k], 'marriage', pl, y))

def mk(exact_names, exact_region, nearby_names, nearby_region, wider_names, exclude_exact=None):
    def exact(n):
        if exclude_exact and exclude_exact(n): return False
        if not anycomp(n, exact_names): return False
        return exact_region is None or region(n, exact_region) or not any(region(n, r) for r in OTHER)
    def nearby(n):
        if not anycomp(n, nearby_names): return False
        return nearby_region is None or region(n, nearby_region)
    def wider(n):
        return region(n, wider_names)
    return exact, nearby, wider

OTHER = ['essex','isle of man','wiltshire','scotland','yorkshire','suffolk','lincolnshire','staffordshire','bedfordshire','norfolk','cambridgeshire']

PL = []
def add(key, name, exact, nearby, wider, widerName, note=''):
    PL.append(dict(key=key, name=name, exact=exact, nearby=nearby, wider=wider, widerName=widerName, note=note))

# Ramsey
def ramsey_exact(n):
    if not anycomp(n, ['ramsey', 'ramsey abbey', 'ramsey heights', 'ramsey forty foot']): return False
    if region(n, ['essex','isle of man','wiltshire','scotland','argyll']): return False
    return region(n, HUNTS) or len(parts(n)) == 1
def ramsey_near(n):
    if anycomp(n, ['ramsey']) and region(n, ['essex','isle of man','wiltshire','scotland']): return False
    return anycomp(n, ['bury','upwood','upwood and the raveleys','warboys','ramsey heights','ramsey forty foot','forty foot','broughton','wistow','bied','woodwalton','holme']) and region(n, HUNTS + ['peterborough'])
add('ramsey', 'Ramsey, Cambridgeshire', ramsey_exact, ramsey_near, lambda n: region(n, HUNTS), 'Huntingdonshire / Cambridgeshire',
    'Ramsey was in Huntingdonshire until 1965 and is now in Cambridgeshire. Other Ramseys (Essex, Isle of Man, Wiltshire) are not counted. The map puts those other Ramseys on the same dot as Ramsey, Cambridgeshire, because its place lookup sends "Ramsey, Essex", "Ramsey, Wiltshire" and "Ramsey, Isle of Man, Argyll, Scotland" to the Cambridgeshire coordinates. For example, Jane Darrell (Dad\'s side, died 1454) is shown on that map dot, but her record says "Ramsey, Wiltshire, England".')

def hunt_exact(n):
    if anycomp(n, ['godmanchester','brampton','hartford']) and region(n, HUNTS + ['huntingdon']): return True
    if region(n, ['scotland']): return False
    ps = parts(n)
    if 'huntingdon' not in ps: return False
    k = ps.index('huntingdon')
    # the town is the first component (church/abbey prefixes aside); a later "Huntingdon" is the old county
    return k == 0 or all(re.search(r'church|chapel|cemetery|priory|hospital', x) and not re.search(r'\bof\b', x) for x in ps[:k])
HUNT_NEAR = ['abbots ripton', 'abbotsley', 'alconbury', 'alconbury weston', 'alwalton', 'bluntisham', 'botolph bridge', 'botolph-bridge', 'brampton', 'brilley', 'broughton', 'buckden', 'bury', 'bythorn', 'caldecote', 'catworth', 'colne', 'conington', 'connington', 'copmanford', 'coppingford', 'covington', 'denton', 'diddington', 'earith', 'easton', 'ellingham', 'ellington', 'elton', 'eynesbury', 'farcet', 'fenstanton', 'fletton', 'glatton', 'godmanchester', 'grafham', 'gravelly', 'great gidding', 'great paxton', 'great stukeley', 'hamerton', 'hartford', 'hemingford', 'hemingford abbots', 'hemingford grey', 'hilton', 'holme', 'houghton', 'houghton and wyton', 'keyston', 'kimbolton', 'kings ripton', 'little gidding', 'little paxton', 'little stukeley', 'luddington', 'midloe', 'molesworth', 'morborne', 'offord', 'offord cluny', 'offord d arcy', "offord d'arcy", 'offord darcy', 'oldhurst', 'paxton', 'perry', 'ramsey', 'ripton', 'saint neots', 'sawtry', 'sawtry all saints', 'sawtry st andrew', 'sibson', 'somersham', 'southoe', 'spaldwick', 'st  neots', 'st neots', 'steignton', 'stibbington', 'stilton', 'stow long', 'stukeley', 'the giddings', 'the ransom', 'the stukeleys', 'thistle gin', 'thurning', 'tilbrook', 'toseland', 'upton', 'upton and copmanford', 'upwood', 'wansford', 'warboys', 'waresley', 'washingley', 'water newton', 'wennington', 'wistow', 'wood walton', 'woodwalton', 'wyton', 'yaxley']
def hunt_near(n):
    if region(n, ['scotland', 'quebec', 'pennsylvania', 'althorp', 'brington']): return False
    # county-only strings ("Huntingdonshire, England") are not a place within 15 miles
    if not (region(n, ['huntingdonshire','hunts','huntingdon','cambridgeshire','cambs','peterborough']) ): return False
    if word(n, 'rampton', 'stow-cum-quy', 'stow cum quy', 'cambridge'): return False
    if word(n, 'childerley'): return True
    for v in HUNT_NEAR:
        if word(n, v) or anycomp(n, [v]):
            return True
    return False
add('huntingdon', 'Huntingdon', hunt_exact, hunt_near, lambda n: region(n, ['cambridgeshire','cambs']), 'Cambridgeshire',
    'Exact means Huntingdon itself, Godmanchester, Brampton or Hartford. Nearby is the rest of old Huntingdonshire.')

def se_exact(n): return anycomp(n, ['southend', 'southend-on-sea', 'southend on sea'])
def se_near(n):
    essex = region(n, ['essex'])
    if word(n, 'prittlewell', 'leigh-on-sea', 'leigh on sea', 'westcliff-on-sea', 'westcliff on sea', 'westcliff', 'shoeburyness', 'thorpe bay', 'southchurch'):
        return essex or len(parts(n)) == 1
    if word(n, 'shoebury') and essex: return True
    if word(n, 'rochford') and essex and not word(n, 'stoke rochford'): return True
    if word(n, 'eastwood', 'rayleigh', 'raleigh', 'hadleigh', 'wakering', 'benfleet', 'hawkwell', 'hockley', 'hullbridge', 'rawreth', 'canvey') and essex: return True
    return False
add('southend', 'Southend-on-Sea', se_exact, se_near, lambda n: region(n, ['essex']), 'Essex',
    'Nearby covers Prittlewell, Leigh-on-Sea, Westcliff, Shoebury/Shoeburyness, Thorpe Bay, Eastwood, Southchurch, Rochford, Rayleigh (also spelled Raleigh), Hadleigh (Essex), the Wakerings, Benfleet, Hawkwell, Hockley and Rawreth. Hadleigh in Suffolk, Eastwood in Scotland and Stoke Rochford in Lincolnshire are different places.')

def wb_exact(n): return word(n, 'west bridgford', 'west bridgeford') and not word(n, 'east bridgford')
def wb_near(n):
    if word(n, 'edwalton','ruddington','wilford','gamston','trent bridge','bridgford','bridgeford','lady bay') or re.search(r'(^|[^a-z])e bridgeford([^a-z]|$)', n):
        return region(n, ['nottinghamshire','notts','nottingham','rushcliffe','nttngh'])
    ps = parts(n)
    if 'nottingham' in ps:
        k = ps.index('nottingham')
        return k == 0 or all(re.search(r'church|abbey|chapel|cemetery|priory|hospital|yard', x) for x in ps[:k])
    return False
add('west-bridgford', 'West Bridgford', wb_exact, wb_near, lambda n: region(n, ['nottinghamshire','notts','nottingham','nttngh','nottinghamshrie','nottinghamhire']), 'Nottinghamshire',
    'Nearby covers Edwalton, Ruddington, Wilford, Gamston, Bridgford and Nottingham itself. The rest of Nottinghamshire is shown separately.')

def sa_exact(n): return anycomp(n, ['st agnes', 'saint agnes']) and region(n, ['cornwall'])
def sa_near(n): return anycomp(n, ['perranporth','perranzabuloe','mount hawke','mithian','porthtowan','blackwater','redruth','truro','st allen','st day','chacewater']) and region(n, ['cornwall'])
add('st-agnes', 'St Agnes, Cornwall', sa_exact, sa_near, lambda n: region(n, ['cornwall']), 'Cornwall',
    'St Agnes in Cornwall only; Papworth St Agnes (Cambridgeshire) and Burton Agnes (Yorkshire) are different places.')

def jo_exact(n): return anycomp(n, ['josselin']) or 'josselin' in n
def jo_near(n): return anycomp(n, ['ploermel','guegon','lanouee','hellean','la croix-hellean','croix-hellean','guillac','forges de lanouee',' saint-servant'])
add('josselin', 'Josselin, Brittany', jo_exact, jo_near, lambda n: region(n, ['morbihan', 'bretagne', 'brittany', 'breizh']), 'Morbihan / Brittany', '')

BILLIO = ['billio','bel-air','bel air','guehenno','cruguel','plumelec','saint-jean-brevelay','st jean brevelay','bignan','plaudren','buleon','saint-allouestre','lizio','serent','locmine','saint jean brevelay']
def bi_exact(n): return anycomp(n, ['billio'])
def bi_near(n): return anycomp(n, BILLIO[1:])
add('billio', 'Around Billio (villages around Bel-Air)', bi_exact, bi_near, lambda n: region(n, ['morbihan', 'bretagne', 'brittany', 'breizh']), 'Morbihan / Brittany',
    'Billio itself, then Bel-Air, Guéhenno, Cruguel, Plumelec, Saint-Jean-Brévelay, Bignan, Plaudren, Buléon, Saint-Allouestre, Lizio, Sérent and Locminé.')


SPOT_WORDS = re.compile(r"cemetery|churchyard|graveyard|cimetiere|abbey|abbaye|priory|castle|chateau|château|hall\b|manor|cathedral|min[cs]ter|\bchurch\b|eglise", re.I)
wiki = json.load(open(OUT/'wiki.json')) if (OUT/'wiki.json').exists() else {p: r for p, r in json.load(open(ROOT/'gazetteer'/'wiki-summaries.json')).items()}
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
                kind = 'burial place' if e['k'] == 'burial' else 'death place' if e['k'] == 'death' else 'place in their record'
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

out = []
for P in PL:
    buckets = {'exact': defaultdict(list), 'nearby': defaultdict(list)}
    for pid, kind, place, y in events:
        n = norm(place)
        if P['exact'](n): buckets['exact'][pid].append((kind, place, y))
        elif P['nearby'](n): buckets['nearby'][pid].append((kind, place, y))
    # a person counted as exact is not repeated in nearby
    for pid in list(buckets['nearby']):
        if pid in buckets['exact']: del buckets['nearby'][pid]
    groups = {}
    for g in ('exact', 'nearby'):
        ppl = []
        for pid, evs in buckets[g].items():
            r = recs.get(pid, {})
            seen=set(); evl=[]
            for kind, place, y in evs:
                if (kind, place) in seen: continue
                seen.add((kind, place)); evl.append({'k': kind, 'p': place, 'y': y})
            ppl.append({'i': pid, 'n': r.get('n') or '', 'r': r.get('r') or '', 'b': r.get('b'), 'd': r.get('d'), 's': sides[pid], 'ev': evl})
        ppl.sort(key=lambda x: (x['b'] if x['b'] is not None else 9999, x['n']))
        years = [e['y'] for x in ppl for e in x['ev'] if e['y'] is not None] or [x['b'] for x in ppl if x['b'] is not None]
        surn = Counter()
        for x in ppl:
            rr = recs.get(x['i'], {})
            sn = (rr.get('n') or '').split()
            if len(sn) > 1: surn[sn[-1].strip(',')] += 1
        groups[g] = {'count': len(ppl), 'sides': {k: sum(1 for x in ppl if x['s'] == k) for k in 'fcb'},
                     'from': min(years) if years else None, 'to': max(years) if years else None,
                     'surnames': surn.most_common(8), 'people': ppl}
    entry = {'key': P['key'], 'name': P['name'], 'note': P['note'], 'groups': groups}
    entry['spots'] = spots_for(entry)
    out.append(entry)
    print(P['name'], {g: groups[g]['count'] for g in groups}, groups['exact']['sides'])
(OUT/'places-family.json').write_text(json.dumps({'places': out}, ensure_ascii=False, separators=(',', ':')))
