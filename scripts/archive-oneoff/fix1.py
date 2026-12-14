
from pathlib import Path
import re
R = Path('/workspace/sibling-tree-site/src')
def sub(path, pairs):
    p = R/path; s = p.read_text()
    for a,b in pairs:
        assert a in s, (path, a)
        s = s.replace(a,b)
    p.write_text(s)
sub('scripts/postprocess.py', [("def junk(n):", "for _i,_r in recs.items():\n    by[_i] = _r.get('b', by[_i]); dy[_i] = _r.get('d', dy[_i])\ndef junk(n):"),
  ("dated=[i for i in anc if by[i] is not None and not junk(name[i])]", "dated=[i for i in anc if by[i] is not None and not junk(name[i]) and (dy[i] is None or dy[i]>=by[i])]")])
sub('src/pages/Generations.tsx', [("back from Helen", "back from Jack")])
sub('src/pages/Person.tsx', [("Path to Helen", "Path to Jack"), ("No documented path to Helen in this file.", "No documented path to Jack in this file."), ("does not reach Helen", "does not reach Jack")])
sub('src/pages/Surnames.tsx', [('useState("Flinn")', 'useState("Cryer")'), ("Flinn itself is", "Cryer and Flinn are each")])
sub('src/pages/Home.tsx', [("<h1>100,000 Flinns</h1>", "<h1>The Sibling Tree</h1>"), ("One hundred thousand relatives, measured from Helen Flinn Cryer.", "Mum's Flinns and Dad's Cryers in one tree, measured from Jack Cryer."), ("direct ancestors of Helen", "direct ancestors of Jack")])
sub('src/pages/History.tsx', [("related to Helen", "related to Jack"), ("of Helen</span>", "of Jack</span>")])
sub('src/pages/Fan.tsx', [("Helen is at the centre.", "Jack is at the centre: Dad's Cryer line on the left half, Mum's Flinn line on the right."), ('fontSize="18">Helen</text>', 'fontSize="18">Jack</text>'), ('fontSize="11">Flinn Cryer</text>', 'fontSize="11">Cryer</text>')])
sub('src/pages/Famous.tsx', [("<h1>Famous Flinns</h1>", "<h1>Famous relatives</h1>")])
sub('src/pages/Line.tsx', [("The line starts with Helen Flinn Cryer.", "The line starts with Jack Cryer."), ("} of Helen.", "} of Jack."), ("back from Helen.", "back from Jack."), ('card.gen === 0 ? "Helen"', 'card.gen === 0 ? "Jack"')])
s = (R/'src/App.tsx').read_text()
s = s.replace(' · 100,000 Flinns', ' · The Sibling Tree').replace('"100,000 Flinns"', '"The Sibling Tree"').replace('"Famous Flinns"', '"Famous relatives"')
s = s.replace('<strong><span className="brand-num">100,000</span> Flinns</strong>', '<strong>The <span className="brand-num">Sibling</span> Tree</strong>')
s = s.replace('  ["/map", "Map"],', '  ["/sides", "Mum vs Dad"],\n  ["/overlap", "Hidden overlap"],\n  ["/map", "Map"],')
s = s.replace('      "/map": "Time', '      "/sides": "Mum\'s side vs Dad\'s side · The Sibling Tree",\n      "/overlap": "Hidden overlap · The Sibling Tree",\n      "/map": "Time')
s = s.replace('import Landmarks from "./pages/Landmarks";', 'import Landmarks from "./pages/Landmarks";\nimport Sides from "./pages/Sides";\nimport Overlap from "./pages/Overlap";')
s = s.replace('  if (path === "/map") page = <MapPage />;', '  if (path === "/map") page = <MapPage />;\n  else if (path === "/sides") page = <Sides />;\n  else if (path === "/overlap") page = <Overlap />;')
(R/'src/App.tsx').write_text(s)
h = (R/'index.html').read_text()
h = h.replace('100,000 Flinns', 'The Sibling Tree').replace('A family tree of 100,000 relatives, measured from Helen Flinn Cryer. Maps, migrations, and a thousand years of kin.', "Mum's Flinns and Dad's Cryers in one family tree, measured from Jack Cryer. Maps, migrations, and the hidden overlap between both sides.").replace('A family tree measured from Helen Flinn Cryer — maps, migrations, and a thousand years of kin.', "Mum's Flinns and Dad's Cryers in one tree, measured from Jack Cryer.")
(R/'index.html').write_text(h)
print(re.findall(r'https?://[^"]*og.png', h))
