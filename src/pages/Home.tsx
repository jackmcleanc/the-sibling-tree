import { useEffect, useState } from "react";
import { A, Kicker, Loading, PersonName, useLoad } from "../ui";
import { CompareCards, type Compare } from "./Sides";
import { SideFilterBar } from "../side";
import {
  cap,
  formatCount,
  load,
  loadPerson,
  nearestDay,
  prettyDay,
  todayKey,
  yearLabel,
  type CalEvent,
  type Summary,
} from "../lib";

type Daily = { id: number; name: string; rel: string; summary: string; url: string };

export default function Home() {
  const { data, error } = useLoad<Summary>("/data/summary.json");
  const [dayKey, setDayKey] = useState<string | null>(null);
  const [exact, setExact] = useState(true);
  const [events, setEvents] = useState<CalEvent[] | null>(null);
  const [daily, setDaily] = useState<Daily | null>(null);
  const { data: compare } = useLoad<Compare>("/data/compare.json");
  const { data: ov } = useLoad<{ commonAncestors: number; nearest: { anc: { i: number; n: string; b: number | null }; genHelen: number; genScott: number }[]; helenScottRelation: string | null }>("/data/overlap.json");

  useEffect(() => {
    let live = true;
    load<Record<string, CalEvent[]>>("/data/calendar.json").then((cal) => {
      if (!live) return;
      const today = todayKey();
      const key = nearestDay(Object.keys(cal), today);
      setDayKey(key);
      setExact(key === today);
      setEvents(key ? cal[key] : []);
    });
    return () => {
      live = false;
    };
  }, []);

  useEffect(() => {
    let live = true;
    Promise.all([
      load<Record<string, { u: string; s: string }>>("/data/wiki.json"),
      load<{ pool?: number[] }>("/data/dup.json").catch(() => ({ pool: [] as number[] })),
    ]).then(async ([wiki, dup]) => {
      const ids = (dup.pool && dup.pool.length ? dup.pool : Object.keys(wiki).map(Number))
        .filter((id) => Number.isFinite(id) && wiki[String(id)])
        .sort((a, b) => a - b);
      if (!ids.length) return;
      const now = new Date();
      const start = new Date(now.getFullYear(), 0, 0);
      const day = Math.floor((now.getTime() - start.getTime()) / 86400000);
      const id = ids[day % ids.length];
      const person = await loadPerson(id);
      if (!live || !person) return;
      setDaily({ id, name: person.n, rel: person.r, summary: wiki[String(id)].s, url: wiki[String(id)].u });
    }).catch(() => {});
    return () => {
      live = false;
    };
  }, []);

  return (
    <main className="page">
      <Kicker>A family archive</Kicker>
      <h1>The Sibling Tree</h1>
      <p className="deck">Mum's Flinns and Dad's Cryers in one tree, measured from Jack Cryer.</p>
      <hr className="hero-rule" />
      {error && <p className="empty">{error}</p>}
      {!data && !error && <Loading />}
      {data && (
        <section className="grid-3" aria-label="Totals">
          <div className="stat"><b>{formatCount(data.people)}</b><span>people in the file</span></div>
          <div className="stat"><b>{formatCount(data.directAncestors)}</b><span>direct ancestors of Jack</span></div>
          <div className="stat"><b>{formatCount(data.countries)}</b><span>birth countries on the map</span></div>
        </section>
      )}

      {ov && (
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
      {data && (
        <section className="card" style={{ marginTop: 16 }}>
          <Kicker>Family places</Kicker>
          <h2>Seven places close to the family</h2>
          <p className="note">Ramsey, Huntingdon, Southend, West Bridgford, St Agnes, Josselin and the villages around Billio: who in the tree was born, married, died or buried there.</p>
          <A className="btn" to="/places">Open Family Places</A>
        </section>
      )}

      <section className="card today" style={{ marginTop: 16 }} id="today">
        <Kicker>{exact ? "On this day" : "Nearest day in the archive"}</Kicker>
        <h2>{dayKey ? prettyDay(dayKey) : "Looking up the calendar"}</h2>
        {!events && <Loading label="Finding a birthday…" />}
        {events && events.length === 0 && <p className="note">No dated birthday or wedding fell on this day.</p>}
        {events && events.length > 0 && (
          <ul>
            {events.map((event, index) => (
              <li key={`${event.i}-${event.k}-${index}`}>
                <PersonName id={event.i} name={event.n} />
                {" "}
                <span className="meta">
                  {event.k === "born" ? "born" : "married"}
                  {event.y ? ` in ${yearLabel(event.y)}` : ""}
                  {event.p ? ` · ${event.p}` : ""}
                </span>
              </li>
            ))}
          </ul>
        )}
      </section>

      {daily && (
        <section className="card" style={{ marginTop: 12 }}>
          <Kicker>Famous person of the day</Kicker>
          <h2><PersonName id={daily.id} name={daily.name} /></h2>
          {daily.rel && daily.rel !== "self" && <p><strong>{cap(daily.rel)}</strong></p>}
          <p className="note">{daily.summary} <a href={daily.url} target="_blank" rel="noreferrer">Read more on Wikipedia</a></p>
        </section>
      )}
    </main>
  );
}
