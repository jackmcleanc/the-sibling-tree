import { useEffect, useState } from "react";
import { load } from "./lib";

export type Side = "f" | "c" | "b";
export type SideFilter = "all" | Side;
export const SIDE_COLOR: Record<Side, string> = { f: "#2f4a3c", c: "#7c2f2a", b: "#a67c3d" };
export const SIDE_LABEL: Record<Side, string> = { f: "Mum's side (Flinn)", c: "Dad's side (Cryer)", b: "Both sides" };
export const SIDE_SHORT: Record<Side, string> = { f: "Mum's side", c: "Dad's side", b: "Both" };

let sidesPromise: Promise<string> | null = null;
let sidesCache: string | null = null;
export function loadSides(): Promise<string> {
  if (!sidesPromise) sidesPromise = load<string>("/data/sides.json").then((s) => (sidesCache = s)).catch(() => "");
  return sidesPromise;
}
export function sideOf(id: number, sides: string | null = sidesCache): Side | null {
  if (!sides) return null;
  const ch = sides[id];
  return ch === "f" || ch === "c" || ch === "b" ? ch : null;
}
export function useSides(): string | null {
  const [s, setS] = useState<string | null>(sidesCache);
  useEffect(() => {
    if (sidesCache) return;
    let live = true;
    void loadSides().then((v) => live && setS(v));
    return () => {
      live = false;
    };
  }, []);
  return s;
}

const KEY = "sibling-side-filter";
function readFilter(): SideFilter {
  try {
    const v = localStorage.getItem(KEY);
    if (v === "f" || v === "c" || v === "b") return v;
  } catch {
    /* ignore */
  }
  return "all";
}
export function useSideFilter(): [SideFilter, (v: SideFilter) => void] {
  const [v, setV] = useState<SideFilter>(readFilter);
  useEffect(() => {
    const on = () => setV(readFilter());
    window.addEventListener("side-filter", on);
    return () => window.removeEventListener("side-filter", on);
  }, []);
  const set = (next: SideFilter) => {
    try {
      localStorage.setItem(KEY, next);
    } catch {
      /* ignore */
    }
    window.dispatchEvent(new Event("side-filter"));
  };
  return [v, set];
}
export function passes(filter: SideFilter, s: Side | null): boolean {
  return filter === "all" || s === filter;
}

export function SideDot({ id }: { id: number }) {
  const sides = useSides();
  const s = sideOf(id, sides);
  if (!s) return null;
  return <i className="side-dot" style={{ background: SIDE_COLOR[s] }} title={SIDE_LABEL[s]} aria-label={SIDE_LABEL[s]} />;
}

export function SideFilterBar({ counts }: { counts?: Partial<Record<SideFilter, number>> }) {
  const [filter, setFilter] = useSideFilter();
  const opts: [SideFilter, string][] = [["all", "All"], ["f", SIDE_LABEL.f], ["c", SIDE_LABEL.c], ["b", "Both"]];
  return (
    <div className="side-filter" role="group" aria-label="Filter by side">
      {opts.map(([k, label]) => (
        <button key={k} type="button" className={filter === k ? "on" : ""} onClick={() => setFilter(k)}>
          {k !== "all" && <i className="side-dot" style={{ background: SIDE_COLOR[k as Side] }} />}
          {label}
          {counts && counts[k] != null && <span className="n"> {counts[k]!.toLocaleString("en-GB")}</span>}
        </button>
      ))}
    </div>
  );
}

export function SideLegend() {
  return (
    <div className="legend">
      {(["c", "f", "b"] as Side[]).map((s) => (
        <span key={s}><i style={{ background: SIDE_COLOR[s] }} />{SIDE_LABEL[s]}</span>
      ))}
    </div>
  );
}
