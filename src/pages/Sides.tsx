import { A, Kicker, Loading, PersonName, useLoad } from "../ui";
import { formatCount, span, type Summary } from "../lib";
import { SIDE_COLOR, SIDE_LABEL, SideFilterBar, useSideFilter, type Side } from "../side";

type Stub = { i: number; n: string; b: number | null; d: number | null; c: string };
type Block = { people: number; ancestors: number; earliest: Stub | null; surnames: [string, number][]; homelands: [string, number][]; famous: number };
export type Compare = { f: Block; c: Block; b: Block; rule: string; fileCounts: Record<string, number> };

export function CompareCards({ data, compact = false }: { data: Compare; compact?: boolean }) {
  const [filter] = useSideFilter();
  const order: Side[] = filter === "all" ? ["c", "f", "b"] : [filter];
  return (
    <div className="side-compare">
      {order.map((s) => {
        const b = data[s];
        return (
          <section key={s} className="card side-card" style={{ borderTopColor: SIDE_COLOR[s] }}>
            <Kicker>{SIDE_LABEL[s]}</Kicker>
            <div className="side-num" style={{ color: SIDE_COLOR[s] }}>{formatCount(b.people)}</div>
            <p className="meta">people · {formatCount(b.ancestors)} direct ancestors of Jack</p>
            {b.earliest && (
              <p><strong>Earliest ancestor:</strong> <PersonName id={b.earliest.i} name={b.earliest.n} /> <span className="meta">{span(b.earliest.b, b.earliest.d)}</span></p>
            )}
            <p><strong>Famous relatives:</strong> {formatCount(b.famous)}</p>
            {!compact && (
              <>
                <p><strong>Top surnames:</strong> {b.surnames.map(([n, v]) => n + " (" + v + ")").join(", ")}</p>
                <p><strong>Top homelands:</strong> {b.homelands.map(([n, v]) => n + " (" + formatCount(v) + ")").join(", ")}</p>
              </>
            )}
          </section>
        );
      })}
    </div>
  );
}

export default function Sides() {
  const { data, error } = useLoad<Compare>("/data/compare.json");
  const { data: summary } = useLoad<Summary & { merge?: Record<string, number> }>("/data/summary.json");
  return (
    <main className="page">
      <Kicker>Head to head</Kicker>
      <h1>Mum's side vs Dad's side</h1>
      <p className="deck">Every person carries a colour: green for Mum's Flinns, red for Dad's Cryers, gold for anyone who belongs to both. The filter below follows you to the map, the fan and the famous relatives.</p>
      {error && <p className="empty">{error}</p>}
      {!data && !error && <Loading />}
      {data && (
        <>
          <SideFilterBar counts={{ all: summary?.people, f: data.f.people, c: data.c.people, b: data.b.people }} />
          <CompareCards data={data} />
          <section className="card" style={{ marginTop: 12 }}>
            <Kicker>How the two files were merged</Kicker>
            <p>Mum's GEDCOM held {formatCount(data.fileCounts.flinnPeople)} people and Dad's held {formatCount(data.fileCounts.cryerPeople)}. {formatCount(data.fileCounts.sharedByFsid)} people appear in both under the same FamilySearch ID, so they were merged into one record each, leaving {formatCount(data.fileCounts.merged)} unique people (Jack included).</p>
            <p className="note">{data.rule}</p>
            <p><A className="btn" to="/overlap">See the hidden overlap</A></p>
          </section>
        </>
      )}
    </main>
  );
}
