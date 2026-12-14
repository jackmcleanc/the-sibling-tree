import { useMemo, useState } from "react";
import { A, Kicker, Loading, PersonName, useLoad } from "../ui";
import { span, yearLabel } from "../lib";
import { SIDE_COLOR, SIDE_LABEL, type Side } from "../side";

type Ev = { k: string; p: string; y: number | null };
type FP = { i: number; n: string; r: string; b: number | null; d: number | null; s: Side; ev: Ev[] };
type Group = { count: number; sides: Record<Side, number>; from: number | null; to: number | null; surnames: [string, number][]; people: FP[] };
type Spot = { name: string; kind: string; people: { i: number; n: string; s: Side; why: string[] }[] };
type Place = { key: string; name: string; note: string; groups: { exact: Group; nearby: Group }; spots?: Spot[] };

function SideBits({ sides }: { sides: Record<Side, number> }) {
  return (
    <span className="fp-sides">
      {(["f", "c", "b"] as Side[]).map((s) => (
        <span key={s}><i className="side-dot" style={{ background: SIDE_COLOR[s] }} />{sides[s].toLocaleString("en-GB")} <span className="meta">{SIDE_LABEL[s].replace(" (Flinn)", "").replace(" (Cryer)", "")}</span></span>
      ))}
    </span>
  );
}

function GroupBlock({ title, g, tone }: { title: string; g: Group; tone: string }) {
  const [q, setQ] = useState("");
  const [side, setSide] = useState<"all" | Side>("all");
  const [shown, setShown] = useState(25);
  const rows = useMemo(() => {
    const query = q.trim().toLowerCase();
    return g.people.filter((p) => (side === "all" || p.s === side) && (!query || (p.n + " " + p.r + " " + p.ev.map((e) => e.p).join(" ")).toLowerCase().includes(query)));
  }, [g, q, side]);
  return (
    <section className={"card fp-group fp-" + tone}>
      <Kicker>{title}</Kicker>
      <div className="side-num">{g.count.toLocaleString("en-GB")}</div>
      <p className="meta">people{g.from != null ? " · events " + yearLabel(g.from) + " to " + yearLabel(g.to!) : ""}</p>
      {g.count > 0 && <SideBits sides={g.sides} />}
      {g.surnames.length > 0 && <p><strong>Top surnames:</strong> {g.surnames.map(([n, v]) => n + " (" + v + ")").join(", ")}</p>}
      {g.count === 0 && <p className="note">No matches in any place field.</p>}
      {g.count > 0 && (
        <>
          <div className="fp-controls">
            <input value={q} onChange={(e) => { setQ(e.target.value); setShown(25); }} placeholder="Filter by name, relationship or place" aria-label="Filter people" />
            <select value={side} onChange={(e) => setSide(e.target.value as "all" | Side)} aria-label="Side">
              <option value="all">All sides</option>
              <option value="f">Mum's side (Flinn)</option>
              <option value="c">Dad's side (Cryer)</option>
              <option value="b">Both</option>
            </select>
          </div>
          <ul className="fp-list">
            {rows.slice(0, shown).map((p) => (
              <li key={p.i}>
                <i className="side-dot" style={{ background: SIDE_COLOR[p.s] }} title={SIDE_LABEL[p.s]} />
                <A to={"/person/" + p.i}><strong>{p.n}</strong></A>{" "}
                <span className="meta">{span(p.b, p.d)}{p.r ? " · " + p.r + (p.r === "self" ? "" : " of Jack") : ""}</span>
                <div className="meta">{p.ev.map((e) => e.k + (e.y != null ? " " + yearLabel(e.y) : "") + ": " + e.p).join(" · ")}</div>
              </li>
            ))}
          </ul>
          {shown < rows.length && <button type="button" className="btn secondary" onClick={() => setShown(shown + 50)}>Show more ({(rows.length - shown).toLocaleString("en-GB")} left)</button>}
        </>
      )}
    </section>
  );
}

export default function FamilyPlaces() {
  const { data, error } = useLoad<{ places: Place[] }>("/data/places-family.json");
  const [active, setActive] = useState<string>(() => window.location.hash.slice(1) || "ramsey");
  const places = (data?.places || []).filter((p) => !(p.key === "billio" && p.groups.exact.count + p.groups.nearby.count === 0));
  const place = places.find((p) => p.key === active) || places[0];
  return (
    <main className="page">
      <Kicker>Places that matter</Kicker>
      <h1>Family Places</h1>
      <p className="deck">Places close to the family. Every place in the records was searched: births, christenings, marriages, deaths and burials. Exact place matches are kept apart from nearby places within about 10–15 miles.</p>
      {error && <p className="empty">{error}</p>}
      {!data && !error && <Loading />}
      {data && (
        <>
          <div className="fp-summary">
            {places.map((p) => (
              <button key={p.key} type="button" className={"card fp-tile" + (place?.key === p.key ? " on" : "")} onClick={() => { setActive(p.key); window.history.replaceState({}, "", "/places#" + p.key); }}>
                <strong>{p.name}</strong>
                <span><b>{p.groups.exact.count}</b> exact · <b>{p.groups.nearby.count}</b> nearby</span>
                <SideBits sides={p.groups.exact.count ? p.groups.exact.sides : p.groups.nearby.sides} />
              </button>
            ))}
          </div>
          {place && (
            <div style={{ marginTop: 18 }}>
              <h2>{place.name}</h2>
              {place.note && <p className="note">{place.note}</p>}
              {place.groups.exact.count === 0 && (
                <p className="card fp-none">No records name {place.name.split(" (")[0]} exactly in any birth, christening, marriage, death or burial field.{place.groups.nearby.count === 0 ? " No records fall within about 10–15 miles either." : " Nearby places within about 10–15 miles are below."}</p>
              )}
              <section className="card fp-spots">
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
              <div className="stack">
                <GroupBlock title="Exact place" g={place.groups.exact} tone="exact" />
                <GroupBlock title="Nearby (within ~10–15 miles)" g={place.groups.nearby} tone="nearby" />
              </div>
            </div>
          )}
        </>
      )}
    </main>
  );
}
