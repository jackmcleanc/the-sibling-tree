
from pathlib import Path
R=Path('/workspace/sibling-tree-site/src/src')
p=R/'App.tsx'; s=p.read_text()
pairs=[('import Overlap from "./pages/Overlap";','import Overlap from "./pages/Overlap";\nimport FamilyPlaces from "./pages/FamilyPlaces";'),
('  ["/overlap", "Hidden overlap"],','  ["/overlap", "Hidden overlap"],\n  ["/places", "Family places"],'),
('      "/overlap": "Hidden overlap · The Sibling Tree",','      "/overlap": "Hidden overlap · The Sibling Tree",\n      "/places": "Family places · The Sibling Tree",'),
('  else if (path === "/overlap") page = <Overlap />;','  else if (path === "/overlap") page = <Overlap />;\n  else if (path === "/places") page = <FamilyPlaces />;')]
for a,b in pairs:
    if b in s: continue
    assert a in s, a
    s=s.replace(a,b,1)
p.write_text(s)
p=R/'pages/Home.tsx'; s=p.read_text()
a='''          <p style={{ marginTop: 8 }}><A to="/sides">Full head-to-head</A></p>'''
if 'Open Family Places' not in s:
    assert a in s
    s=s.replace(a, a+'''
        </section>
      )}
      {data && (
        <section className="card" style={{ marginTop: 16 }}>
          <Kicker>Family places</Kicker>
          <h2>Seven places close to the family</h2>
          <p className="note">Ramsey, Huntingdon, Southend, West Bridgford, St Agnes, Josselin and the villages around Billio: who in the tree was born, married, died or buried there.</p>
          <A className="btn" to="/places">Open Family Places</A>''',1)
    p.write_text(s)
print('ok')
