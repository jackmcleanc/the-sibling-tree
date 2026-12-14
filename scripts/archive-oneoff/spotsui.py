
from pathlib import Path
p=Path('/workspace/sibling-tree-site/src/scripts/places_family.py'); s=p.read_text()
a="kind = 'burial place' if e['k'] in ('burial', 'death') else 'place in their record'"
assert a in s
s=s.replace(a, "kind = 'burial place' if e['k'] == 'burial' else 'death place' if e['k'] == 'death' else 'place in their record'")
p.write_text(s)
q=Path('/workspace/sibling-tree-site/src/src/pages/FamilyPlaces.tsx'); t=q.read_text()
if 'Notable Spots' not in t:
    t=t.replace("type Place = { key: string; name: string; note: string; groups: { exact: Group; nearby: Group } };",
"""type Spot = { name: string; kind: string; people: { i: number; n: string; s: Side; why: string[] }[] };
type Place = { key: string; name: string; note: string; groups: { exact: Group; nearby: Group }; spots?: Spot[] };""")
    a='''              <div className="stack">
                <GroupBlock title="Exact place"'''
    assert a in t
    t=t.replace(a, '''              <section className="card fp-spots">
                <Kicker>Notable spots &amp; graves</Kicker>
                {place.spots && place.spots.length > 0 ? (
                  <ul className="fp-list">
                    {place.spots.map((sp) => (
                      <li key={sp.name}>
                        <strong>{sp.name}</strong> <span className="meta">· {sp.kind}</span>
                        <div className="meta">
                          {sp.people.map((q, k) => (
                            <span key={q.i}>{k > 0 ? "; " : ""}<i className="side-dot" style={{ background: SIDE_COLOR[q.s] }} /><A to={"/person/" + q.i}>{q.n}</A> ({q.why.join(", ")})</span>
                          ))}
                        </div>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="note">None of the matched relatives here has a cemetery, churchyard, abbey, castle, hall or manor named in their records.</p>
                )}
              </section>
''' + a, 1)
    q.write_text(t)
css=Path('/workspace/sibling-tree-site/src/src/styles.css')
c=css.read_text()
if '.fp-spots' not in c: css.write_text(c+"\n.fp-spots { border-left: 5px solid var(--gold); margin-bottom: 12px; }\n")
print('ok')
