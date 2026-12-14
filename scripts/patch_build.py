
import re
from pathlib import Path
s = Path('scripts/build_data.py').read_text()
def rep(a, b, count=1):
    global s
    assert a in s, a
    s = s.replace(a, b) if count == 0 else s.replace(a, b, count)
rep('GEDCOM = ROOT / "source" / "flinns.ged"', 'GEDCOM = ROOT / "source" / "merged.ged"')
rep('TODAY = (2026, 12, 7)', 'TODAY = (2026, 12, 13)')
rep('''def mark_living(people, families, spouses, helen_i):
''', '''def mark_living(people, families, spouses, helen_i):
    # The Sibling Tree: living people are published in full at Jack's request.
    for p in people:
        p.living = False
    return set()


def _mark_living_unused(people, families, spouses, helen_i):
''')
rep('''        return "Helen Flinn Cryer"
    if not p.living:''', '''        return "Jack Cryer"
    if not p.living:''')
rep('helen_i = next(p.i for p in people if p.gid == "@I1@")', 'helen_i = next(p.i for p in people if p.gid == "@J1@")')
rep("Helen's", "Jack's", 0)
rep('no documented path to Helen in this file', 'no documented path to Jack in this file', 0)
rep('"title": "100,000 Flinns"', '"title": "The Sibling Tree"')
rep('"home": {"id": helen_i, "name": "Helen Flinn Cryer"}', '"home": {"id": helen_i, "name": "Jack Cryer"}')
rep('''    if "flinn" in surn_cent and "flinn" not in seen_keys:
        top_keys.append("flinn")''', '''    for _k in ("cryer", "flinn"):
        if _k in surn_cent and _k not in seen_keys:
            top_keys.append(_k)''')
rep('"exportNote": "Counts come from a RootsMagic GEDCOM of 100,303 people. The tree is mostly ancestors, many of them medieval."',
    '"exportNote": "Counts come from two RootsMagic GEDCOMs merged on FamilySearch ids: Mum\'s Flinn file (100,303 people) and Dad\'s Cryer file (65,025 people). The tree is mostly ancestors, many of them medieval."')
# privacy asserts -> only id leak checks
rep('''        "LN63-33W",  # Jack's FamilySearch id
        "Helen Caton",
        "David Struan",
        "_FSFTID",''', '''        "LN63-33W",  # Jack's FamilySearch id
        "LN63-39M",  # Scott's FamilySearch id
        "_FSFTID",''')
rep('''    if "Eileen Asher" in all_text:''', '''    if False:''')
rep('''    assert helen_obj["n"] == "Helen Flinn Cryer"''', '''    assert helen_obj["n"] == "Jack Cryer"''')
rep('''    d.text((78, 150), "100,000", fill="#7c2f2a", font=title_font)
    d.text((78, 250), "Flinns", fill="#241910", font=title_font)''', '''    d.text((78, 150), "The Sibling", fill="#7c2f2a", font=title_font)
    d.text((78, 250), "Tree", fill="#241910", font=title_font)''')
rep('''    d.text((78, 440), "Helen Flinn Cryer", fill="#241910", font=sub_font)''', '''    d.text((78, 440), "Jack Cryer: Flinns and Cryers", fill="#241910", font=sub_font)''')
rep('''    wiki_cache = GAZ / "wiki-summaries.json"
    if wiki_cache.exists():''', '''    wiki_cache = GAZ / "wiki-summaries.json"
    if False:''')
Path('scripts/build_sibling.py').write_text(s)
print('ok', s.count('Helen'))
