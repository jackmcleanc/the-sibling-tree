
from pathlib import Path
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
    # drop Billio if no connections within range
    t=t.replace('  const place = data?.places.find((p) => p.key === active) || data?.places[0];',
'''  const places = (data?.places || []).filter((p) => !(p.key === "billio" && p.groups.exact.count + p.groups.nearby.count === 0));
  const place = places.find((p) => p.key === active) || places[0];''')
    t=t.replace('{data.places.map((p) => (', '{places.map((p) => (')
    t=t.replace('Seven places close to the family.', 'Places close to the family.')
    q.write_text(t)
print('spots', 'Notable Spots' in t, 'billio filter', 'p.key === "billio"' in t)
