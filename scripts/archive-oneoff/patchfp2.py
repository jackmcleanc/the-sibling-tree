
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/places_family.py'); s=p.read_text()
start=s.index("def hunt_near(n):")
end=s.index("add('huntingdon'")
HUNT_NEAR = ['godmanchester','brampton','hartford','hemingford grey','hemingford abbots','hemingford','houghton','wyton','the stukeleys','great stukeley','little stukeley','stukeley','alconbury','alconbury weston','the giddings','great gidding','little gidding','steignton','ellingham','ellington','spaldwick','easton','grafham','perry','buckden','offord cluny',"offord d'arcy","offord d arcy",'offord darcy','offord','diddington','southoe','midloe','great paxton','little paxton','paxton','toseland','st neots','saint neots','st  neots','eynesbury','abbotsley','waresley','gravelly','kimbolton','stow long','tilbrook','covington','catworth','molesworth','brilley','bythorn','keyston','hamerton','upton','coppingford','copmanford','upton and copmanford','sawtry','sawtry st andrew','sawtry all saints','conington','connington','glatton','holme','denton','caldecote','stilton','yaxley','farcet','fletton','wood walton','woodwalton','wistow','warboys','bury','ramsey','upwood','broughton','oldhurst','somersham','colne','bluntisham','earith','fenstanton','fenstanton','hilton','fenstanton','houghton and wyton','the ransom','kings ripton','kings ripton','abbots ripton','ripton','wennington','thistle gin','botolph bridge','botolph-bridge','orton','elton','thurning','washingley','chesterton','alwalton','water newton','sibson','stibbington','wansford','morborne','luddington','hamerton']
new = "HUNT_NEAR = " + repr(sorted(set(HUNT_NEAR))) + """
def hunt_near(n):
    if region(n, ['scotland', 'quebec', 'pennsylvania', 'althorp', 'brington']): return False
    # county-only strings ("Huntingdonshire, England") are not a place within 15 miles
    if not (region(n, ['huntingdonshire','hunts','huntingdon','cambridgeshire','cambs','peterborough']) ): return False
    for v in HUNT_NEAR:
        if word(n, v) or anycomp(n, [v]):
            return True
    return False
"""
s=s[:start]+new+s[end:]
# remove wider computation
s=s.replace("buckets = {'exact': defaultdict(list), 'nearby': defaultdict(list), 'wider': defaultdict(list)}", "buckets = {'exact': defaultdict(list), 'nearby': defaultdict(list)}")
s=s.replace("        elif P['wider'](n): buckets['wider'][pid].append((kind, place, y))\n", "")
s=s.replace("    # a person counted as exact is not repeated in nearby/wider", "    # a person counted as exact is not repeated in nearby")
s=s.replace("    for pid in list(buckets['wider']):\n        if pid in buckets['exact'] or pid in buckets['nearby']: del buckets['wider'][pid]\n", "")
s=s.replace("for g in ('exact', 'nearby', 'wider'):", "for g in ('exact', 'nearby'):")
s=s.replace("'widerName': P['widerName'], ", "")
s=s.replace("Matches are split into exact place, nearby area, and wider county/region.", "Matches are split into exact place and nearby area (within about 10-15 miles). No county-wide group.")
p.write_text(s)
q=Path('/workspace/sibling-tree-site/src/src/pages/FamilyPlaces.tsx'); t=q.read_text()
t=t.replace('type Place = { key: string; name: string; widerName: string; note: string; groups: { exact: Group; nearby: Group; wider: Group } };','type Place = { key: string; name: string; note: string; groups: { exact: Group; nearby: Group } };')
t=t.replace("Exact place matches are kept apart from nearby villages and the wider county or region.","Exact place matches are kept apart from nearby places within about 10–15 miles.")
t=t.replace('                <GroupBlock title={"Wider area: " + place.widerName} g={place.groups.wider} tone="wider" />\n','')
t=t.replace('<GroupBlock title="Nearby area" g={place.groups.nearby} tone="nearby" />','<GroupBlock title="Nearby (within ~10–15 miles)" g={place.groups.nearby} tone="nearby" />')
t=t.replace("No records name {place.name.split(\" (\")[0]} exactly in any birth, christening, marriage, death or burial field. The closest hits are below.","No records name {place.name.split(\" (\")[0]} exactly in any birth, christening, marriage, death or burial field.{place.groups.nearby.count === 0 ? \" No records fall within about 10–15 miles either.\" : \" Nearby places within about 10–15 miles are below.\"}")
q.write_text(t)
print('wider left:', s.count("'wider'"), t.count('wider'))
