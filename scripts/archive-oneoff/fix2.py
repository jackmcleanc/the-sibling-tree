
from pathlib import Path
R = Path('/workspace/sibling-tree-site/src/src')
def sub(path, pairs):
    p = R/path; s = p.read_text()
    for a,b in pairs:
        assert a in s, (path, a)
        s = s.replace(a,b,1)
    p.write_text(s)
sub('ui.tsx', [('import { load } from "./lib";', 'import { load } from "./lib";\nimport { SideDot } from "./side";'),
  ('''      <span className="pname">
        <A to={`/person/${id}`}>{name}</A>''', '''      <span className="pname">
        <SideDot id={id} />
        <A to={`/person/${id}`}>{name}</A>'''),
  ('''    <span className="pname has-wiki" onMouseEnter={ensureSummary} onFocus={ensureSummary}>
''', '''    <span className="pname has-wiki" onMouseEnter={ensureSummary} onFocus={ensureSummary}>
      <SideDot id={id} />
''')])
# Fan
sub('pages/Fan.tsx', [('import { countryColor, span, yearLabel } from "../lib";', 'import { countryColor, span, yearLabel } from "../lib";\nimport { SIDE_COLOR, SIDE_LABEL, SideFilterBar, passes, sideOf, useSideFilter, useSides } from "../side";'),
  ('  const [picked, setPicked] = useState<string>("1");', '  const [picked, setPicked] = useState<string>("1");\n  const [colourBy, setColourBy] = useState<"side" | "country">("side");\n  const sides = useSides();\n  const [filter] = useSideFilter();'),
  ('''                  fill={slice.node ? (slice.node.lv ? "#e4d3b0" : countryColor(slice.node.c)) : "#efe6d6"}''',
   '''                  fill={slice.node ? (colourBy === "side" ? (sideOf(slice.node.i, sides) ? SIDE_COLOR[sideOf(slice.node.i, sides)!] : "#e4d3b0") : slice.node.lv ? "#e4d3b0" : countryColor(slice.node.c)) : "#efe6d6"}
                  opacity={slice.node && !passes(filter, sideOf(slice.node.i, sides)) ? 0.16 : 1}'''),
  ('''          <div className="slider-row" style={{ marginBottom: 12 }}>''', '''          <div className="mode-row">
            <span>Colour by</span>
            <button type="button" className={colourBy === "side" ? "chip on" : "chip"} onClick={() => setColourBy("side")}>Mum's / Dad's side</button>
            <button type="button" className={colourBy === "country" ? "chip on" : "chip"} onClick={() => setColourBy("country")}>Birth country</button>
          </div>
          <SideFilterBar />
          <div className="slider-row" style={{ marginBottom: 12 }}>'''),
  ('''              <div className="legend" style={{ marginTop: 16 }}>
                {legendCountries.map((country) => (''', '''              <div className="legend" style={{ marginTop: 16 }}>
                {colourBy === "side" && (["c", "f", "b"] as const).map((s) => (
                  <span key={s}><i style={{ background: SIDE_COLOR[s] }} />{SIDE_LABEL[s]}</span>
                ))}
                {colourBy === "country" && legendCountries.map((country) => ('''),
  ('Colour is the birth country.', "Colour shows the side (or switch to birth country). Gold slices are ancestors Jack inherits through both parents.")])
# Map
sub('pages/MapPage.tsx', [('import { cap, centuryLabel, centuryTag, load, span, yearLabel } from "../lib";', 'import { cap, centuryLabel, centuryTag, load, span, yearLabel } from "../lib";\nimport { SIDE_COLOR, SideFilterBar, SideLegend, useSideFilter } from "../side";'),
  ('type Century = { p: [number, number, number, number, MapPerson[]?][];', 'type Century = { p: [number, number, number, number, MapPerson[]?, [number, number, number]?][];'),
  ('''        const marker = L.circleMarker([place[1], place[2]], {''', '''        const mix = row[5] || [0, 0, 0];
        if (sideFilter !== "all" && (row[4] || []).length && !mix["fcb".indexOf(sideFilter)]) continue;
        const top = mix[0] + mix[1] + mix[2] ? (["f", "c", "b"] as const)[mix.indexOf(Math.max(...mix))] : null;
        const marker = L.circleMarker([place[1], place[2]], {'''),
  ('''          fillColor: mode === "death" ? "#2f4a3c" : mode === "marriage" ? "#a67c3d" : "#7c2f2a",''', '''          fillColor: sideFilter !== "all" ? SIDE_COLOR[sideFilter] : top ? SIDE_COLOR[top] : "#c9b896",'''),
  ('  }, [century, mode, places, mapReady]);', '  }, [century, mode, places, mapReady, sideFilter]);')])
s = (R/'pages/MapPage.tsx').read_text()
i = s.index('export default function')
j = s.index('{', s.index(')', i)) + 1
s = s[:j] + '\n  const [sideFilter] = useSideFilter();' + s[j:]
(R/'pages/MapPage.tsx').write_text(s)
print(s[s.index('  return (', s.index('return () => window.clearInterval(id);')):][:1500])
