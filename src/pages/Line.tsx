import { Kicker, Loading, PersonName, useLoad } from "../ui";
import { cap, span } from "../lib";

type Card = {
  gen: number;
  i: number;
  n: string;
  s: string;
  r: string;
  via: string;
  lv: number;
  b?: number;
  d?: number;
  bp?: string;
  dp?: string;
  c?: string;
};

function sentence(card: Card): string {
  if (card.gen === 0) {
    return "The line starts with Jack Cryer. Every generation after this is one step further back.";
  }
  if (card.lv) {
    return cap(card.r || "A parent") + " of Jack.";
  }
  const born = card.b != null
    ? "Born " + (card.b < 0 ? -card.b + " BC" : card.b) + (card.bp ? " in " + card.bp : "") + "."
    : "No birth year is recorded.";
  const died = card.d != null ? " Died " + (card.d < 0 ? -card.d + " BC" : card.d) + (card.dp ? " in " + card.dp : "") + "." : "";
  return cap(card.r) + ". " + born + died;
}

function badgeFor(card: Card): { label: string; cls: string } | null {
  const y = card.b ?? card.d;
  if (y == null || y >= 600) return null;
  if (y >= 450) return { label: "Early medieval · thinly documented", cls: "thin" };
  return { label: "Legendary / semi-legendary", cls: "legend" };
}

const CONTINUATION: { name: string; dates: string; tag: string; cls: string; note: string }[] = [
  { name: "Longobardus as son of Joseph of Arimathea", dates: "link in the GEDCOM, AD 65 ← 35 BC", tag: "Legendary / mythical", cls: "legend",
    note: "The file makes the legendary first Lombard, 'Longobardus', a son of Joseph of Arimathea, born about 100 years after him. That joins a Lombard origin legend to a British Grail legend; no record supports it." },
  { name: "Anna, daughter of Joseph of Arimathea, and the line of Bran the Blessed", dates: "1st century AD", tag: "Legendary (medieval British legend)", cls: "legend",
    note: "Medieval Welsh and Grail stories make Anna Joseph's daughter and wife of Bran, linking Britain to Christ's family. These are devotional legends, not genealogy." },
  { name: "Bron / Hebron and the Fisher King line", dates: "legendary", tag: "Legendary (Grail romances)", cls: "legend",
    note: "Robert de Boron's Joseph d'Arimathie (c. 1200) gives Joseph a brother-in-law Bron, ancestor of the Grail keepers. It is romance, not history." },
  { name: "Parents of Joseph of Arimathea", dates: "—", tag: "No continuation", cls: "thin",
    note: "The Gospels name Joseph of Arimathea but give no parents, and the GEDCOM records none either, so there is nothing further back to show." },
];

export default function Line() {
  const { data, error } = useLoad<{ criterion: string; year: number | null; generations: number; people: Card[] }>("/data/line.json");
  const people = data?.people || [];
  const firstEarly = people.findIndex((c) => badgeFor(c) !== null);
  const last = people[people.length - 1];
  return (
    <main className="page">
      <Kicker>Story</Kicker>
      <h1>Longest line</h1>
      <p className="deck">{data?.criterion || "The oldest direct line back from Jack."}</p>
      {data && (
        <p className="note">
          {data.generations} generations
          {data.year != null ? ", back to " + (data.year < 0 ? -data.year + " BC" : data.year) : ""}.
          {" "}Parent–child links with impossible date gaps have been removed from the tree.
        </p>
      )}
      {error && <p className="empty">{error}</p>}
      {!data && !error && <Loading />}
      <div className="stack" style={{ marginTop: 12 }}>
        {people.map((card, k) => {
          const badge = badgeFor(card);
          return (
            <div key={card.i + "-" + card.gen}>
              {k === firstEarly && (
                <p className="rel-banner">From here back, before about AD 600, written family records thin out. Later steps lean on early medieval chronicles and legendary pedigrees.</p>
              )}
              <article className={card.lv && card.gen ? "story living" : "story"}>
                <div className="gen-no">{card.gen}</div>
                <div>
                  <Kicker>{card.gen === 0 ? "Jack" : cap(card.r)}</Kicker>
                  <h2><PersonName id={card.i} name={card.n} /></h2>
                  {!card.lv && <p className="meta">{span(card.b, card.d)}{card.c ? " · " + card.c : ""}</p>}
                  {badge && <span className={"rel-badge " + badge.cls}>{badge.label}</span>}
                  <p>{sentence(card)}</p>
                </div>
              </article>
            </div>
          );
        })}
      </div>
      {last && (
        <section className="card beyond" style={{ marginTop: 20 }}>
          <Kicker>Beyond the GEDCOM</Kicker>
          <h2>Historical &amp; legendary continuation</h2>
          <p className="note">The GEDCOM line ends at {last.n} ({span(last.b, last.d)}). Nothing below is in the family files or counted in the site's totals; it shows what later legends claimed.</p>
          <div className="stack">
            {CONTINUATION.map((c) => (
              <article key={c.name} className="story">
                <div>
                  <span className={"rel-badge " + c.cls}>{c.tag}</span>
                  <h3 style={{ margin: "6px 0" }}>{c.name}</h3>
                  <p className="meta">{c.dates}</p>
                  <p>{c.note}</p>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
    </main>
  );
}
