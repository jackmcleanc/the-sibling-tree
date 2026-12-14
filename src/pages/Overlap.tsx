import { useState } from "react";
import { A, Kicker, Loading, PersonName, useLoad } from "../ui";
import { centuryLabel, formatCount, span } from "../lib";
import { SIDE_COLOR } from "../side";

type Stub = { i: number; n: string; b: number | null; d: number | null; c: string };
type Found = { anc: Stub; genHelen: number; genScott: number; genJack: number; jackSteps: [number, number]; confidence: string; pathHelen: Stub[]; pathScott: Stub[] };
type NameMatch = { mum: Stub; dad: Stub; genHelen: number; genScott: number; score: number; why: string };
type Overlap = {
  checked: { helenAncestors: number; scottAncestors: number; flinnFile: number; cryerFile: number; sharedFsIds: number; methods: string[] };
  commonAncestors: number; commonByFsId: number; lowestCommon: number; nearest: Found[]; helenScottRelation: string | null;
  nameMatches: NameMatch[]; nameMatchCount: number;
  sharedSurnames: { n: string; mum: number; dad: number }[];
  sharedCountries: { n: string; mum: number; dad: number }[];
  crossings: { place: string; c: number; mum: Stub[]; dad: Stub[]; nMum: number; nDad: number }[];
  centuries: { c: number; mum: number; dad: number }[];
};

function Path({ title, color, rows }: { title: string; color: string; rows: Stub[] }) {
  return (
    <div className="ov-path" style={{ borderLeftColor: color }}>
      <h3>{title}</h3>
      <ol>
        {rows.map((p, k) => (
          <li key={p.i + "-" + k}><PersonName id={p.i} name={p.n} /> <span className="meta">{span(p.b, p.d)}</span></li>
        ))}
      </ol>
    </div>
  );
}

export default function Overlap() {
  const { data, error } = useLoad<Overlap>("/data/overlap.json");
  const [open, setOpen] = useState(0);
  const [shown, setShown] = useState(8);
  return (
    <main className="page">
      <Kicker>Hidden overlap detector</Kicker>
      <h1>Where Mum's and Dad's trees meet</h1>
      <p className="deck">Before Scott Cryer married Helen Flinn, did their families already share ancestors? The detector climbs every line up from Helen in Mum's file and from Scott in Dad's file, and looks for the same person at the top of both.</p>
      {error && <p className="empty">{error}</p>}
      {!data && !error && <Loading />}
      {data && (
        <>
          <section className="card ov-hero">
            {data.nearest.length ? (
              <>
                <Kicker>Yes: the trees connect</Kicker>
                <h2>{formatCount(data.commonAncestors)} shared ancestors</h2>
                <p>
                  The closest meeting point is <PersonName id={data.nearest[0].anc.i} name={data.nearest[0].anc.n} /> ({span(data.nearest[0].anc.b, data.nearest[0].anc.d)}),{" "}
                  {data.nearest[0].genHelen} generations above Helen and {data.nearest[0].genScott} above Scott.
                  {data.helenScottRelation && <> That makes Jack's parents <strong>{data.helenScottRelation}</strong> on paper.</>}
                </p>
                <p className="note">{formatCount(data.lowestCommon)} of the shared ancestors are separate meeting points, meaning none of their own children is also shared. Every match below is the same FamilySearch ID in both files, so confidence is certain at the record level, though deep medieval lines inherit FamilySearch's own errors.</p>
              </>
            ) : (
              <>
                <Kicker>No deeper overlap</Kicker>
                <h2>The two trees only meet at Scott and Helen</h2>
                <p>No person appears as an ancestor of both of them in these files.</p>
              </>
            )}
          </section>

          <section className="card" style={{ marginTop: 12 }}>
            <Kicker>What was checked</Kicker>
            <ul>
              <li>{formatCount(data.checked.helenAncestors)} ancestors of Helen and {formatCount(data.checked.scottAncestors)} ancestors of Scott, every line followed.</li>
              <li>{formatCount(data.checked.sharedFsIds)} people sit in both GEDCOMs under the same FamilySearch ID; they were merged into single records.</li>
              {data.checked.methods.map((m) => <li key={m}>{m}</li>)}
              <li>Name and date matching found {data.nameMatchCount ? formatCount(data.nameMatchCount) + " extra probable matches under different FamilySearch IDs" : "no extra high-confidence matches beyond the FamilySearch IDs, so nothing was merged on a guess"}.</li>
            </ul>
          </section>

          {data.nearest.length > 0 && (
            <>
              <h2 style={{ marginTop: 28 }}>Closest meeting points</h2>
              <p className="note">Ranked by total generations. Tap one to see the line up from Helen and up from Scott.</p>
              <div className="stack">
                {data.nearest.slice(0, shown).map((f, k) => (
                  <section key={f.anc.i} className="card">
                    <button type="button" className="ov-head" onClick={() => setOpen(open === k ? -1 : k)} aria-expanded={open === k}>
                      <span><i className="side-dot" style={{ background: SIDE_COLOR.b }} /><strong>{f.anc.n}</strong> <span className="meta">{span(f.anc.b, f.anc.d)}{f.anc.c ? " · " + f.anc.c : ""}</span></span>
                      <span className="meta">{f.genHelen} up from Helen · {f.genScott} up from Scott</span>
                    </button>
                    {open === k && (
                      <>
                        <p className="meta">To Jack: {f.jackSteps[0]} generations through Mum, {f.jackSteps[1]} through Dad. Confidence: {f.confidence}.</p>
                        <div className="ov-paths">
                          <Path title="Down to Helen (Mum)" color={SIDE_COLOR.f} rows={f.pathHelen} />
                          <Path title="Down to Scott (Dad)" color={SIDE_COLOR.c} rows={f.pathScott} />
                        </div>
                      </>
                    )}
                  </section>
                ))}
              </div>
              {shown < data.nearest.length && <button type="button" className="btn secondary" style={{ marginTop: 12 }} onClick={() => setShown(shown + 12)}>Show more meeting points</button>}
            </>
          )}

          {data.nameMatches.length > 0 && (
            <>
              <h2 style={{ marginTop: 28 }}>Probable matches under different IDs</h2>
              <div className="stack">
                {data.nameMatches.map((m) => (
                  <section key={m.mum.i + "-" + m.dad.i} className="card">
                    <p><PersonName id={m.mum.i} name={m.mum.n} /> ({span(m.mum.b, m.mum.d)}) on Mum's side and <PersonName id={m.dad.i} name={m.dad.n} /> ({span(m.dad.b, m.dad.d)}) on Dad's.</p>
                    <p className="meta">{m.why} · confidence {m.score}%</p>
                  </section>
                ))}
              </div>
            </>
          )}

          <h2 style={{ marginTop: 28 }}>Where the two sides crossed paths</h2>
          <p className="note">These count only ancestors who belong to one side, so the shared lines above don't inflate them.</p>
          <div className="ov-grid">
            <section className="card">
              <Kicker>Shared surnames</Kicker>
              <ul className="ov-list">{data.sharedSurnames.map((s) => <li key={s.n}><strong>{s.n}</strong> <span className="meta">Mum {s.mum} · Dad {s.dad}</span></li>)}</ul>
            </section>
            <section className="card">
              <Kicker>Shared homelands</Kicker>
              <ul className="ov-list">{data.sharedCountries.map((s) => <li key={s.n}><strong>{s.n}</strong> <span className="meta">Mum {formatCount(s.mum)} · Dad {formatCount(s.dad)}</span></li>)}</ul>
            </section>
          </div>
          {data.crossings.length > 0 && (
            <section className="card" style={{ marginTop: 12 }}>
              <Kicker>Same town, same century</Kicker>
              <ul className="ov-list">
                {data.crossings.map((x) => (
                  <li key={x.place + x.c}>
                    <strong>{x.place}</strong>, {centuryLabel(x.c)}: <span className="meta">{x.nMum} from Mum's side, {x.nDad} from Dad's</span>
                    <div className="meta">e.g. <PersonName id={x.mum[0].i} name={x.mum[0].n} /> and <PersonName id={x.dad[0].i} name={x.dad[0].n} /></div>
                  </li>
                ))}
              </ul>
            </section>
          )}
          <section className="card" style={{ marginTop: 12 }}>
            <Kicker>Births by century, one side only</Kicker>
            <div className="ov-cent">
              {data.centuries.map((r) => {
                const max = Math.max(...data.centuries.map((x) => Math.max(x.mum, x.dad)), 1);
                return (
                  <div key={r.c} className="ov-row">
                    <span>{centuryLabel(r.c)}</span>
                    <div><i style={{ width: (100 * r.mum / max) + "%", background: SIDE_COLOR.f }} /><i style={{ width: (100 * r.dad / max) + "%", background: SIDE_COLOR.c }} /></div>
                  </div>
                );
              })}
            </div>
          </section>
          <p style={{ marginTop: 16 }}><A className="btn secondary" to="/sides">Compare Mum's and Dad's sides</A></p>
        </>
      )}
    </main>
  );
}
