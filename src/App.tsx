import { useEffect, useState } from "react";
import { GoProvider, A } from "./ui";
import Home from "./pages/Home";
import MapPage from "./pages/MapPage";
import Famous from "./pages/Famous";
import Person from "./pages/Person";
import Generations from "./pages/Generations";
import Fan from "./pages/Fan";
import Stats from "./pages/Stats";
import Surnames from "./pages/Surnames";
import HistoryPage from "./pages/History";
import Names from "./pages/Names";
import Homelands from "./pages/Homelands";
import Line from "./pages/Line";
import Landmarks from "./pages/Landmarks";
import Sides from "./pages/Sides";
import Overlap from "./pages/Overlap";
import FamilyPlaces from "./pages/FamilyPlaces";

const LINKS = [
  ["/", "Home"],
  ["/sides", "Mum vs Dad"],
  ["/overlap", "Hidden overlap"],
  ["/places", "Family places"],
  ["/map", "Map"],
  ["/landmarks", "Landmarks"],
  ["/famous", "Famous relatives"],
  ["/fan", "Ancestor fan"],
  ["/generations", "Generations"],
  ["/line", "Longest line"],
  ["/stats", "Stats"],
  ["/surnames", "Surnames"],
  ["/names", "First names"],
  ["/homelands", "Homelands"],
  ["/history", "World history"],
] as const;

function Icon({ d }: { d: string }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="1.8">
      <path d={d} strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function App() {
  const [path, setPath] = useState(window.location.pathname);
  const [more, setMore] = useState(false);

  useEffect(() => {
    const onPop = () => setPath(window.location.pathname);
    window.addEventListener("popstate", onPop);
    return () => window.removeEventListener("popstate", onPop);
  }, []);

  const go = (to: string) => {
    if (to !== window.location.pathname) window.history.pushState({}, "", to);
    setPath(to);
    setMore(false);
    window.scrollTo(0, 0);
  };

  useEffect(() => {
    const titles: Record<string, string> = {
      "/": "The Sibling Tree",
      "/sides": "Mum's side vs Dad's side · The Sibling Tree",
      "/overlap": "Hidden overlap · The Sibling Tree",
      "/places": "Family places · The Sibling Tree",
      "/map": "Time-travel map · The Sibling Tree",
      "/landmarks": "Landmarks · The Sibling Tree",
      "/famous": "Famous relatives",
      "/fan": "Ancestor fan · The Sibling Tree",
      "/generations": "Completeness · The Sibling Tree",
      "/line": "Longest line · The Sibling Tree",
      "/stats": "Statistics · The Sibling Tree",
      "/surnames": "Surnames · The Sibling Tree",
      "/names": "First names · The Sibling Tree",
      "/homelands": "Homelands · The Sibling Tree",
      "/history": "In world history · The Sibling Tree",
    };
    document.title = titles[path] || (path.startsWith("/person/") ? "A relative · The Sibling Tree" : "The Sibling Tree");
  }, [path]);

  let page = <Home />;
  if (path === "/map") page = <MapPage />;
  else if (path === "/sides") page = <Sides />;
  else if (path === "/overlap") page = <Overlap />;
  else if (path === "/places") page = <FamilyPlaces />;
  else if (path === "/landmarks") page = <Landmarks />;
  else if (path === "/famous") page = <Famous />;
  else if (path === "/fan") page = <Fan />;
  else if (path === "/generations") page = <Generations />;
  else if (path === "/line") page = <Line />;
  else if (path === "/stats") page = <Stats />;
  else if (path === "/surnames") page = <Surnames />;
  else if (path === "/names") page = <Names />;
  else if (path === "/homelands") page = <Homelands />;
  else if (path === "/history") page = <HistoryPage />;
  else if (path.startsWith("/person/")) {
    const id = Number(path.split("/")[2]);
    page = Number.isFinite(id) ? <Person id={id} /> : <Home />;
  } else if (path !== "/") {
    page = (
      <main className="page">
        <h1>Page not in the archive</h1>
        <A to="/" className="btn">Back home</A>
      </main>
    );
  }

  return (
    <GoProvider go={go}>
      <a className="skip" href="#content">Skip to content</a>
      <header className="topbar">
        <A to="/" className="brand">
          <strong>The <span className="brand-num">Sibling</span> Tree</strong>
        </A>
        <nav className="desktop-nav" aria-label="Primary">
          {LINKS.map(([href, label]) => (
            <A key={href} to={href} className={path === href ? "active" : ""}>{label}</A>
          ))}
        </nav>
      </header>
      <div id="content">{page}</div>
      <nav className="bottom-nav" aria-label="Mobile">
        <A to="/" className={path === "/" ? "active" : ""}><Icon d="M4 11.5 12 4l8 7.5V20a1 1 0 0 1-1 1h-5v-6H10v6H5a1 1 0 0 1-1-1z" />Home</A>
        <A to="/map" className={path === "/map" ? "active" : ""}><Icon d="M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11z M12 10.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z" />Map</A>
        <A to="/famous" className={path === "/famous" ? "active" : ""}><Icon d="M12 3l2.2 6.4H21l-5.4 4 2 6.6L12 16.8 6.4 20l2-6.6L3 9.4h6.8z" />People</A>
        <A to="/fan" className={path === "/fan" ? "active" : ""}><Icon d="M12 20c4-4 6-8 6-12a6 6 0 0 0-12 0c0 4 2 8 6 12z" />Tree</A>
        <button type="button" onClick={() => setMore(true)} aria-expanded={more}><Icon d="M4 7h16M4 12h16M4 17h16" />More</button>
      </nav>
      {more && (
        <>
          <div className="sheet-backdrop" onClick={() => setMore(false)} />
          <nav className="sheet" aria-label="All sections">
            <h2>The rooms</h2>
            {LINKS.map(([href, label]) => (
              <A key={href} to={href} className={path === href ? "active" : ""}>{label}</A>
            ))}
          </nav>
        </>
      )}
    </GoProvider>
  );
}
