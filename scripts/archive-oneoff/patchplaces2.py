
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/places_family.py'); s=p.read_text()
s=s.replace("wider=lambda n: region(n, ['morbihan']), 'Morbihan'", "wider=lambda n: region(n, ['morbihan', 'bretagne', 'brittany', 'breizh']), 'Morbihan / Brittany'")
s=s.replace("return k == 0 or all(re.search(r'church|abbey|chapel|cemetery|priory|hospital', x) for x in ps[:k])",
            "return k == 0 or all(re.search(r'church|chapel|cemetery|priory|hospital', x) and not re.search(r'\\bof\\b', x) for x in ps[:k])")
s=s.replace("years = [e['y'] for x in ppl for e in x['ev'] if e['y'] is not None]", "years = [e['y'] for x in ppl for e in x['ev'] if e['y'] is not None] or [x['b'] for x in ppl if x['b'] is not None]")
p.write_text(s); print(s.count('Morbihan / Brittany'), s.count("not re.search"))
