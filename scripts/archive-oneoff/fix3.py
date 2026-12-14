
from pathlib import Path
R = Path('/workspace/sibling-tree-site/src/src')
def sub(path, pairs):
    p = R/path; s = p.read_text()
    for a,b in pairs:
        assert a in s, (path, a)
        s = s.replace(a,b,1)
    p.write_text(s)
sub('pages/MapPage.tsx', [('Arcs follow people from where they were born to where they died.</p>', '''Arcs follow people from where they were born to where they died. Dots take the colour of the side most of their people belong to.</p>
      <SideFilterBar />
      <SideLegend />''')])
sub('pages/Famous.tsx', [('import { cap, centuryStart, centuryTag, load, yearLabel } from "../lib";', 'import { cap, centuryStart, centuryTag, load, yearLabel } from "../lib";\nimport { SideFilterBar, passes, sideOf, useSideFilter, useSides } from "../side";'),
  ('  const [tiers, setTiers]', '  const sides = useSides();\n  const [sideFilter] = useSideFilter();\n  const [tiers, setTiers]'),
  ('      if (!tiers.has(row.tier) && !(row.k && tiers.has("monarch"))) return false;', '      if (!tiers.has(row.tier) && !(row.k && tiers.has("monarch"))) return false;\n      if (!passes(sideFilter, sideOf(row.i, sides))) return false;'),
  ('  }, [data, tiers, q]);', '  }, [data, tiers, q, sideFilter, sides]);'),
  ('      <h1>Famous relatives</h1>', '      <h1>Famous relatives</h1>\n      <SideFilterBar counts={sides && data ? { all: data.length, f: data.filter((r) => sides[r.i] === "f").length, c: data.filter((r) => sides[r.i] === "c").length, b: data.filter((r) => sides[r.i] === "b").length } : undefined} />')])
sub('pages/Home.tsx', [('import { A, Kicker, Loading, PersonName, useLoad } from "../ui";', 'import { A, Kicker, Loading, PersonName, useLoad } from "../ui";\nimport { CompareCards, type Compare } from "./Sides";\nimport { SideFilterBar } from "../side";'),
  ('  const [daily, setDaily] = useState<Daily | null>(null);', '  const [daily, setDaily] = useState<Daily | null>(null);\n  const { data: compare } = useLoad<Compare>("/data/compare.json");\n  const { data: ov } = useLoad<{ commonAncestors: number; nearest: { anc: { i: number; n: string; b: number | null }; genHelen: number; genScott: number }[]; helenScottRelation: string | null }>("/data/overlap.json");'),
  ('''      <section className="card today" style={{ marginTop: 16 }} id="today">''', '''      {ov && (
        <section className="card ov-hero" style={{ marginTop: 16 }}>
          <Kicker>Hidden overlap</Kicker>
          {ov.nearest.length ? (
            <>
              <h2>Mum's and Dad's trees meet {ov.nearest[0].genHelen}–{ov.nearest[0].genScott} generations up</h2>
              <p><PersonName id={ov.nearest[0].anc.i} name={ov.nearest[0].anc.n} /> is an ancestor of both Helen and Scott, one of {formatCount(ov.commonAncestors)} shared ancestors.{ov.helenScottRelation ? " On paper that makes them " + ov.helenScottRelation + "." : ""}</p>
            </>
          ) : (
            <h2>The two trees only meet at Scott and Helen</h2>
          )}
          <A className="btn" to="/overlap">See the overlap</A>
        </section>
      )}
      {compare && (
        <section style={{ marginTop: 16 }}>
          <Kicker>Mum's side vs Dad's side</Kicker>
          <SideFilterBar />
          <CompareCards data={compare} compact />
          <p style={{ marginTop: 8 }}><A to="/sides">Full head-to-head</A></p>
        </section>
      )}

      <section className="card today" style={{ marginTop: 16 }} id="today">''')])
print('ok')
