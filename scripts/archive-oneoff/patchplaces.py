
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/places_family.py'); s=p.read_text()
a='''    if not anycomp(n, ['huntingdon']): return False
    if region(n, ['huntingdonshire','hunts']): return True
    ps = parts(n)
    # "Huntingdon, England" / "Huntingdon": the town. "X, Huntingdon, England" uses Huntingdon as the old county.
    if 'huntingdon' in ps and ps.index('huntingdon') == 0: return True
    return False'''
assert a in s
s=s.replace(a,'''    if region(n, ['scotland']): return False
    ps = parts(n)
    if 'huntingdon' not in ps: return False
    k = ps.index('huntingdon')
    # the town is the first component (church/abbey prefixes aside); a later "Huntingdon" is the old county
    return k == 0 or all(re.search(r'church|abbey|chapel|cemetery|priory|hospital', x) for x in ps[:k])''')
a='''    if anycomp(n, ['nottingham']): return True
    return False'''
assert a in s
s=s.replace(a,'''    ps = parts(n)
    if 'nottingham' in ps:
        k = ps.index('nottingham')
        return k == 0 or all(re.search(r'church|abbey|chapel|cemetery|priory|hospital|yard', x) for x in ps[:k])
    return False''')
s=s.replace("wider=lambda n: region(n, ['morbihan']), 'Morbihan', '')", "wider=lambda n: region(n, ['morbihan', 'bretagne', 'brittany', 'breizh']), 'Morbihan / Brittany', '')")
s=s.replace("wider=lambda n: region(n, ['morbihan']), 'Morbihan',\n", "wider=lambda n: region(n, ['morbihan', 'bretagne', 'brittany', 'breizh']), 'Morbihan / Brittany',\n")
p.write_text(s); print(s.count("Morbihan / Brittany"))
