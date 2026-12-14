
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/places_family.py'); s=p.read_text()
def rep(a,b):
    global s
    assert a in s, a
    s=s.replace(a,b,1)
# split on spaces-free commas and plain spaces too, so "Rayleigh Essex Eng" still yields components
rep("return [re.sub(r'\\b(st|saint)\\b', 'st', x.strip()) for x in re.split(r'[,;/()]', n) if x.strip()]",
    "return [re.sub(r'\\b(st|saint)\\b', 'st', x.strip()) for x in re.split(r'[,;/()]', n) if x.strip()]")
rep("""def region(n, names):""", """def word(n, *names):
    return any(re.search(r'(^|[^a-z])' + re.escape(x) + r'([^a-z]|$)', n) for x in names)

def region(n, names):""")
rep("""    if anycomp(n, ['prittlewell','leigh-on-sea','leigh on sea','westcliff-on-sea','westcliff on sea','westcliff','shoeburyness','thorpe bay','southchurch','rochford']):
        return region(n, ['essex']) or len(parts(n)) == 1
    if anycomp(n, ['eastwood']): return region(n, ['essex'])
    return False""", """    essex = region(n, ['essex'])
    if word(n, 'prittlewell', 'leigh-on-sea', 'leigh on sea', 'westcliff-on-sea', 'westcliff on sea', 'westcliff', 'shoeburyness', 'thorpe bay', 'southchurch'):
        return essex or len(parts(n)) == 1
    if word(n, 'shoebury') and essex: return True
    if word(n, 'rochford') and essex and not word(n, 'stoke rochford'): return True
    if word(n, 'eastwood', 'rayleigh', 'hadleigh', 'wakering', 'benfleet', 'hawkwell', 'hockley', 'hullbridge', 'rawreth', 'canvey') and essex: return True
    return False""")
rep("'Nearby covers Prittlewell, Leigh-on-Sea, Westcliff, Shoeburyness, Thorpe Bay, Eastwood, Southchurch and Rochford.'",
    "'Nearby covers Prittlewell, Leigh-on-Sea, Westcliff, Shoebury/Shoeburyness, Thorpe Bay, Eastwood, Southchurch, Rochford, Rayleigh, Hadleigh (Essex), the Wakerings, Benfleet, Hawkwell, Hockley and Rawreth. Hadleigh in Suffolk, Eastwood in Scotland and Stoke Rochford in Lincolnshire are different places.'")
rep("""    if anycomp(n, ['edwalton','ruddington','wilford','gamston','trent bridge','bridgford','east bridgford','lady bay','west bridgford']):
        return region(n, ['nottinghamshire','notts','nottingham','rushcliffe'])""", """    if word(n, 'edwalton','ruddington','wilford','gamston','trent bridge','bridgford','bridgeford','lady bay') or re.search(r'(^|[^a-z])e bridgeford([^a-z]|$)', n):
        return region(n, ['nottinghamshire','notts','nottingham','rushcliffe','nttngh'])""")
rep("""def wb_exact(n): return anycomp(n, ['west bridgford', 'west bridgeford'])""", """def wb_exact(n): return word(n, 'west bridgford', 'west bridgeford') and not word(n, 'east bridgford')""")
# wider Nottinghamshire spelling variants
s=s.replace("lambda n: region(n, ['nottinghamshire','notts','nottingham'])", "lambda n: region(n, ['nottinghamshire','notts','nottingham','nttngh','nottinghamshrie','nottinghamhire'])")
rep("""add('ramsey', 'Ramsey, Cambridgeshire', ramsey_exact, ramsey_near, lambda n: region(n, HUNTS), 'Huntingdonshire / Cambridgeshire',
    'Ramsey was in Huntingdonshire until 1965 and is now in Cambridgeshire. Other Ramseys (Essex, Isle of Man, Wiltshire) are not counted.')""",
"""add('ramsey', 'Ramsey, Cambridgeshire', ramsey_exact, ramsey_near, lambda n: region(n, HUNTS), 'Huntingdonshire / Cambridgeshire',
    'Ramsey was in Huntingdonshire until 1965 and is now in Cambridgeshire. Other Ramseys (Essex, Isle of Man, Wiltshire) are not counted. The map puts those other Ramseys on the same dot as Ramsey, Cambridgeshire, because its place lookup sends "Ramsey, Essex", "Ramsey, Wiltshire" and "Ramsey, Isle of Man, Argyll, Scotland" to the Cambridgeshire coordinates. For example, Jane Darrell (Dad\\'s side, died 1454) is shown on that map dot, but her record says "Ramsey, Wiltshire, England".')""")
p.write_text(s); print('ok')
