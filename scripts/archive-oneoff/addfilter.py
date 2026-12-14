
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/build_sibling.py'); s=p.read_text()
fn = '''
def _yr(dt):
    return dt["y"] if dt and dt.get("y") is not None else None


def impossible_parent_child(parent, child):
    """Reason a parent-child link is physically impossible, or None.

    Both birth years known: child born more than 110 years after, or fewer than
    10 years after, the parent. Otherwise: parent died more than 100 years
    before the child was born, or the child died before the parent was born.
    Approximate dates and missing dates are left alone.
    """
    pb = _yr(parent.birth or parent.chris)
    pd = _yr(parent.death or parent.buri)
    cb = _yr(child.birth or child.chris)
    cd = _yr(child.death or child.buri)
    if pb is not None and cb is not None:
        gap = cb - pb
        if gap > 110:
            return "birth gap >110"
        if gap < 10:
            return "birth gap <10"
        return None
    if pd is not None and cb is not None and cb - pd > 100:
        return "parent died >100y before child born"
    if pb is not None and cd is not None and pb - cd > 0:
        return "child died before parent born"
    return None


def sever_impossible_links(people, families):
    from collections import Counter
    reasons = Counter()
    cut_edges = set()
    removed_links = 0
    for fam in families:
        keep = []
        for c in fam.ch:
            bad = None
            for par in (fam.h, fam.w):
                if par is None or par == c:
                    continue
                bad = impossible_parent_child(people[par], people[c])
                if bad:
                    break
            if bad:
                reasons[bad] += 1
                removed_links += 1
                for par in (fam.h, fam.w):
                    if par is not None and par != c and impossible_parent_child(people[par], people[c]):
                        cut_edges.add((par, c))
                if fam.i in people[c].famc:
                    people[c].famc.remove(fam.i)
            else:
                keep.append(c)
        fam.ch = keep
    log(f"Severed {len(cut_edges)} impossible parent-child edges ({removed_links} child-in-family links): {dict(reasons)}")
    json.dump({"edges": len(cut_edges), "familyLinks": removed_links, "reasons": dict(reasons),
               "examples": [[people[a].display, _yr(people[a].birth), people[b].display, _yr(people[b].birth)] for a, b in sorted(cut_edges)[:400]]},
              open(ROOT / "source" / "severed.json", "w"), ensure_ascii=False, indent=1)
    return cut_edges


def link_families(people, families):'''
assert s.count('\ndef link_families(people, families):')==1
s=s.replace('\ndef link_families(people, families):', fn, 1)
a='''    spouses, _children = link_families(people, families)
'''
assert a in s
s=s.replace(a, '''    sever_impossible_links(people, families)
    spouses, _children = link_families(people, families)
''',1)
p.write_text(s); print('ok')
