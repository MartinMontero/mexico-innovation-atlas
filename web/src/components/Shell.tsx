// App shell in the style of a strategy map: top bar (modes, headline counts, search, actions), a grouped
// lens rail, a floating legend card and a welcome card that opens once. Every number shown here is
// counted from the bundle; labels and explanations are words only.
import { useEffect, useMemo, useRef, useState, type ReactNode, type Ref } from "react";
import { ABOUT } from "../guide";
import { RAMP } from "../colors";
import { layerReason, LENSES, METRIC_LABELS, colon, num, period, t } from "../i18n";
import type { LegendItem, LensStyle } from "../lens";
import type { Bundle, Finding, Lang, LensId } from "../types";
import { Icon } from "./GuideVisuals";

export const SHELL = {
  modeAnalysis: { es: "Análisis de innovación", en: "Innovation analysis" },
  modeGame: { es: "Mapa económico", en: "Economy map" },
  gameTag: { es: "ESTILO JUEGO", en: "GAME STYLE" },
  globe: { es: "Globo 3D", en: "3D globe" },
  globeTag: { es: "BETA", en: "BETA" },
  globeSoon: { es: "Los mismos hexágonos en un globo 3D, elevados según su clase de leyenda, sobre el relieve real.", en: "The same hexes on a 3D globe, raised by their legend class, over real terrain." },
  globeHeight: { es: "En el globo, los hexágonos más altos están en clases más altas. Los grises no tienen valor clasificado y se quedan bajos.", en: "On the globe, taller hexes are in higher classes. Grey hexes have no ranked value and stay low." },
  globeTerrain: { es: "En el globo, la lente de relieve muestra imágenes reales en lugar de hexágonos.", en: "On the globe, the terrain lens shows real imagery instead of hexes." },
  heightScale: { es: "Altura de las columnas por clase de leyenda", en: "Column height by legend class" },
  tour: { es: "Recorrido", en: "Tour" },
  tourFindings: { es: "Recorrer los hallazgos clave", en: "Tour key findings" },
  previousFinding: { es: "Hallazgo anterior", en: "Previous finding" },
  nextFinding: { es: "Hallazgo siguiente", en: "Next finding" },
  stopTour: { es: "Terminar el recorrido", en: "Stop tour" },
  globeUnavailable: { es: "La 3D no está disponible en este dispositivo; se muestra el mapa 2D.", en: "3D is not available on this device; showing the 2D map." },
  find: { es: "Buscar una ciudad", en: "Find a city" },
  stories: { es: "Historias", en: "Stories" },
  explorer: { es: "Explorador", en: "Explorer" },
  guide: { es: "Guía de campo", en: "Field guide" },
  maps: { es: "Mapas", en: "Maps" },
  places: { es: "Lugares", en: "Places" },
  comingLater: { es: "llegará con mejores datos", en: "coming with better data" },
  statCma: { es: "metrópolis", en: "metropolises" },
  statCities: { es: "ciudades en el mapa", en: "cities on the map" },
  statWonders: { es: "Maravillas universitarias", en: "University Wonders" },
  statClusters: { es: "clústeres de innovación", en: "innovation clusters" },
  quality: { es: "Datos", en: "Data" },
  source: { es: "Fuente", en: "Source" },
  howRead: { es: "Cómo leer este mapa", en: "How to read this map" },
  markers: { es: "En el mapa", en: "On the map" },
  welcomeKicker: { es: "ATLAS DE LA INNOVACIÓN EN MÉXICO", en: "MEXICO INNOVATION ATLAS" },
  welcomeTitle: { es: "¿Dónde se convierten en empresas las ideas mexicanas y dónde se atoran?", en: "Where do Mexican ideas become companies, and where do they stall?" },
  welcomeNote: {
    es: "Algunas capas son estadísticas oficiales, otras son estimaciones (≈) y otras siguen bloqueadas y dicen por qué. Cada cifra indica su fuente; la guía de campo expone el método. Las correcciones son bienvenidas.",
    en: "Some layers are official statistics, some are estimates (≈), and some are still blocked and say why. Every figure shows its source; the field guide sets out the method. Corrections are welcome.",
  },
  pickStart: { es: "Elige por dónde empezar", en: "Pick a start" },
  exploreSelf: { es: "Explorar el mapa por tu cuenta", en: "Explore the map yourself" },
  welcomeFoot: {
    es: "Datos construidos el {date}. El mapa económico, en estilo de juego de estrategia, está a un clic arriba. Esta tarjeta se abre solo una vez; Historias la trae de vuelta.",
    en: "Data built {date}. The economy map, in strategy-game style, is one click away at the top. This card opens only once; Stories brings it back.",
  },
  chainStory: { es: "Dónde se rompe la cadena: qué está en servicio y qué está pendiente", en: "Where the chain breaks: what is live and what is pending" },
  chainStoryLine: { es: "Cuatro etapas del laboratorio al escalamiento, seis diagnósticos y los datos que aún le faltan a cada uno.", en: "Four stages from lab to scale-up, six diagnoses, and the data each one still needs." },
  gameStory: { es: "El mapa económico, estilo juego", en: "The economy map, game style" },
  gameStoryLine: { es: "Ciudades como estandartes con rendimientos de oro, ciencia, industria y crecimiento.", en: "Cities as banners with gold, science, industry and growth yields." },
  findings: { es: "Hallazgos clave", en: "Key findings" },
  showOnMap: { es: "Ver en el mapa", en: "Show on map" },
  close: { es: "Cerrar", en: "Close" },
  menu: { es: "Mapas y lugares", en: "Maps and places" },
  details: { es: "Detalles, marcadores y método", en: "Details, markers and method" },
  fewer: { es: "Menos detalles", en: "Fewer details" },
} as const;

type L = Record<Lang, string>;
const tx = (o: L, lang: Lang) => o[lang];

// Lens groups for the rail; ids come from i18n LENSES so labels stay in one place.
const GROUPS: { title: L; items: { id: LensId; icon: string }[] }[] = [
  { title: { es: "Panorama", en: "Overview" }, items: [{ id: "terrain", icon: "terrain" }] },
  { title: { es: "Economía", en: "Economy" }, items: [{ id: "economy_gdp", icon: "gold" }, { id: "business_density", icon: "industry" }, { id: "stem_workforce", icon: "people" }, { id: "digital_access", icon: "globe" }] },
  { title: { es: "Capital", en: "Capital" }, items: [{ id: "venture_capital", icon: "growth" }, { id: "tech_funding", icon: "chip" }] },
  { title: { es: "Ciencia", en: "Science" }, items: [{ id: "science", icon: "science" }, { id: "research_chairs", icon: "lab" }, { id: "ai_talent", icon: "spark" }] },
  { title: { es: "Cadena de innovación", en: "Innovation chain" }, items: [{ id: "innovation_chain", icon: "chain" }, { id: "federal_reach", icon: "compare" }, { id: "patents_ip", icon: "shield" }, { id: "intl_patents", icon: "globe" }] },
];

// What kind of data each lens rests on (words, not figures).
const QUALITY: Record<string, L> = {
  terrain: { es: "Cobertura del suelo oficial (CEC NALCMS 2020)", en: "Official land cover (CEC NALCMS 2020)" },
  economy_gdp: { es: "Estadística oficial · por estado (INEGI PIBE)", en: "Official statistics · by state (INEGI PIBE)" },
  business_density: { es: "Estadística oficial · Censos Económicos 2024", en: "Official statistics · Economic Census 2024" },
  venture_capital: { es: "Sin fuente pública por estado", en: "No public source by state" },
  science: { es: "Base de datos de investigación (OpenAlex) · por estado", en: "Research database (OpenAlex) · by state" },
  stem_workforce: { es: "Muestra del Censo 2020 · aún no se construye", en: "2020 Census sample · not built yet" },
  research_chairs: { es: "Padrón del SNII (SECIHTI) 2026 · por estado", en: "SNII register (SECIHTI) 2026 · by state" },
  ai_talent: { es: "Base de datos de investigación (OpenAlex) · clasificador de temas", en: "Research database (OpenAlex) · topic classifier" },
  digital_access: { es: "Censo 2020 (ITER) · viviendas", en: "2020 Census (ITER) · homes" },
  tech_funding: { es: "Sin registro geocodificado", en: "No geocoded register" },
  patents_ip: { es: "IMPI · sin tabla por lugar", en: "IMPI · no table by place" },
  intl_patents: { es: "REGPAT de la OCDE, agosto 2026 · por estado", en: "OECD REGPAT, August 2026 · by state" },
  federal_reach: { es: "Sin registro geocodificado", en: "No geocoded register" },
  innovation_chain: { es: "Diagnóstico de cuatro etapas · basado en lugares", en: "Diagnosis from four stages · built from ranks" },
};

const LENS_WHAT: Record<string, L> = {
  terrain: { es: "Cobertura del suelo en hexágonos de áreas iguales. Elige un mapa a la izquierda para colorearlo con una medida.", en: "Land cover on equal-area hexagons. Pick a map on the left to colour it by a measure." },
  economy_gdp: { es: "PIB por persona de cada estado (pesos de 2018), en cinco grupos del mismo tamaño. El PIB no se publica por metrópoli: el inspector muestra el valor agregado censal.", en: "GDP per person in each state (2018 pesos), in five equal-sized groups. GDP is not published by metropolis: the inspector shows census value added." },
  business_density: { es: "Unidades económicas por cada 1,000 habitantes en cada metrópoli, en cinco grupos del mismo tamaño.", en: "Economic units per 1,000 people in each metropolis, in five equal-sized groups." },
  venture_capital: { es: "Capital de riesgo por persona, por estado.", en: "Venture capital per person, by state." },
  science: { es: "Trabajos de investigación distintos por cada 100,000 habitantes, por estado (2021–2025).", en: "Distinct research works per 100,000 people, by state (2021–2025)." },
  stem_workforce: { es: "Parte de las personas ocupadas en ciencias, tecnología, ingeniería y matemáticas.", en: "Share of workers in science, technology, engineering and math occupations." },
  research_chairs: { es: "Investigadoras e investigadores del SNII por cada 100,000 habitantes, según el estado de su institución.", en: "SNII researchers per 100,000 people, by the state of their institution." },
  ai_talent: { es: "Parte de los trabajos de investigación cuyo tema principal es la inteligencia artificial (OpenAlex, 2021–2025), en metrópolis con al menos 500 trabajos.", en: "Share of research works whose main topic is artificial intelligence (OpenAlex, 2021–2025), in metropolises with at least 500 works." },
  digital_access: { es: "Parte de las viviendas particulares habitadas con internet, Censo 2020. Mide acceso, no inteligencia artificial.", en: "Share of inhabited private dwellings with internet, 2020 Census. It measures access, not artificial intelligence." },
  tech_funding: { es: "Financiamiento federal que menciona IA, cuántica o semiconductores, por persona y por año.", en: "Federal funding naming AI, quantum or semiconductors, per person per year." },
  patents_ip: { es: "Solicitudes de patente por cada 100,000 habitantes al año, según el domicilio del inventor.", en: "Patent applications per 100,000 people per year, by the inventor's address." },
  intl_patents: { es: "Solicitudes de patente internacionales (PCT) por cada 100,000 habitantes al año, según el estado de los inventores.", en: "International (PCT) patent applications per 100,000 people per year, by the inventors' state." },
  federal_reach: { es: "Compromisos federales de innovación por persona y por año.", en: "Federal innovation commitments per person per year." },
  innovation_chain: { es: "Dónde se rompe la cadena de cada ciudad, del laboratorio al escalamiento, según sus lugares en las cuatro etapas.", en: "Where each city's chain from lab to scale-up breaks, from its four stage ranks." },
};

export function TopBar({ bundle, lang, onFind, onStories, onExplorer, onGuide, onLang, lens, onMenu, view, onView, onAsk, askRef }: {
  bundle: Bundle; lang: Lang; lens: LensId;
  onFind: (id: string) => void; onStories: () => void; onExplorer: () => void; onGuide: () => void; onLang: () => void; onMenu: () => void;
  view: "map" | "globe"; onView: (v: "map" | "globe") => void;
  /** Ask the atlas button; omitted (nothing rendered) unless the site is built with VITE_ASK=1. */
  onAsk?: () => void; askRef?: Ref<HTMLButtonElement>;
}) {
  const nCma = bundle.regions.cma.filter((c) => c.cmatype === "B").length;
  const nCities = bundle.features.cities.length;
  const nWonders = bundle.features.wonders.items.length;
  const nBeacons = bundle.layers.cluster_beacons?.display ? bundle.features.beacons.items.length : 0;
  const [q, setQ] = useState("");
  const names = useMemo(() => bundle.regions.cma.map((c) => ({ id: c.id, name: c.name })).sort((a, b) => a.name.localeCompare(b.name)), [bundle]);
  const submit = (value: string) => {
    const v = value.trim().toLowerCase();
    if (!v) return;
    const hit = names.find((n) => n.name.toLowerCase() === v) ?? names.find((n) => n.name.toLowerCase().startsWith(v));
    if (hit) { onFind(hit.id); setQ(""); }
  };
  return (
    <header className="topbar">
      <button type="button" className="menu-btn" onClick={onMenu} aria-label={tx(SHELL.menu, lang)}><Icon name="menu" /></button>
      <div className="brand-mark">
        <span className="brand-small">{lang === "en" ? "MEXICO" : "ATLAS DE LA"}</span>
        <span className="brand-big">{lang === "en" ? "Innovation Atlas" : "Innovación en México"}</span>
      </div>
      <nav className="modes" aria-label={lang === "en" ? "Map style" : "Estilo de mapa"}>
        <button type="button" className={`mode${view === "map" ? " on" : ""}`} aria-pressed={view === "map"} onClick={() => onView("map")}><Icon name="spark" size={16} />{tx(SHELL.modeAnalysis, lang)}</button>
        <a className="mode" href={`godot/index.html?lang=${lang}&lens=${lens}`}><Icon name="hex" size={16} />{tx(SHELL.modeGame, lang)}<sup>{tx(SHELL.gameTag, lang)}</sup></a>
        <button type="button" className={`mode${view === "globe" ? " on" : ""}`} aria-pressed={view === "globe"} title={tx(SHELL.globeSoon, lang)} onClick={() => onView("globe")}><Icon name="globe" size={16} />{tx(SHELL.globe, lang)}<sup>{tx(SHELL.globeTag, lang)}</sup></button>
      </nav>
      <div className="stats">
        <Stat icon="pin" value={num(nCma, lang)} label={tx(SHELL.statCma, lang)} />
        <Stat icon="gold" value={num(nCities, lang)} label={tx(SHELL.statCities, lang)} />
        <Stat icon="wonder" value={num(nWonders, lang)} label={tx(SHELL.statWonders, lang)} />
        {nBeacons > 0 && <Stat icon="beacon" value={num(nBeacons, lang)} label={tx(SHELL.statClusters, lang)} />}
      </div>
      <form className="find" role="search" onSubmit={(e) => { e.preventDefault(); submit(q); }}>
        <input type="search" list="city-names" value={q} placeholder={tx(SHELL.find, lang)} aria-label={tx(SHELL.find, lang)}
               onChange={(e) => { setQ(e.target.value); if (names.some((n) => n.name === e.target.value)) submit(e.target.value); }} />
        <datalist id="city-names">{names.map((n) => <option key={n.id} value={n.name} />)}</datalist>
      </form>
      <div className="actions">
        <button type="button" onClick={onStories}><Icon name="compass" size={18} /><span>{tx(SHELL.stories, lang)}</span></button>
        <button type="button" onClick={onExplorer}><Icon name="chart" size={18} /><span>{tx(SHELL.explorer, lang)}</span></button>
        <button type="button" onClick={onGuide}><Icon name="info" size={18} /><span>{tx(SHELL.guide, lang)}</span></button>
        {onAsk && <button type="button" ref={askRef} onClick={onAsk} aria-label={lang === "es" ? "Pregúntale al atlas" : "Ask the atlas"}><Icon name="spark" size={18} /><span>{lang === "es" ? "Pregúntale al atlas" : "Ask the atlas"}</span></button>}
        <button type="button" lang={lang === "es" ? "en" : "es"} aria-label={t("languageLabel", lang)} onClick={onLang}>{lang === "es" ? "EN" : "ES"}</button>
      </div>
    </header>
  );
}

function Stat({ icon, value, label }: { icon: string; value: string; label: string }) {
  return (
    <div className="stat"><Icon name={icon} size={20} /><div><strong>{value}</strong><span>{label}</span></div></div>
  );
}

export function LensRail({ bundle, lang, lens, onLens, presets, preset, onPreset, open, onClose }: {
  bundle: Bundle; lang: Lang; lens: LensId; onLens: (l: LensId) => void;
  presets: { id: string; es: string; en: string; inset?: string }[]; preset: string; onPreset: (id: string) => void;
  open: boolean; onClose: () => void;
}) {
  const name = (id: LensId) => LENSES.find((l) => l.id === id)?.[lang] ?? id;
  const reason = (id: string) => layerReason(id, bundle.layers[id]?.reason, lang);
  return (
    <aside className={`rail${open ? " open" : ""}`} aria-label={tx(SHELL.menu, lang)}>
      {GROUPS.map((g) => (
        <div key={g.title.en} className="rail-group">
          <h2>{g.title[lang]}</h2>
          {g.items.map((it) => {
            const shown = it.id === "terrain" || !!bundle.layers[it.id]?.display;
            const on = lens === it.id;
            return (
              <button key={it.id} type="button" className={`rail-item${on ? " on" : ""}`} aria-pressed={on} disabled={!shown}
                      title={shown ? undefined : reason(it.id)} onClick={() => { onLens(it.id); onClose(); }}>
                <Icon name={it.icon} size={18} />
                <span>{name(it.id)}{!shown && <small>{tx(SHELL.comingLater, lang)}</small>}</span>
              </button>
            );
          })}
        </div>
      ))}
      <div className="rail-group">
        <h2>{tx(SHELL.places, lang)}</h2>
        <div className="place-chips">
          {presets.map((p) => (
            <button key={p.id} type="button" className={`chip-btn${preset === p.id ? " on" : ""}`} aria-pressed={preset === p.id}
                    onClick={() => { onPreset(p.id); onClose(); }}>{p[lang]}{p.inset ? " · 5 km" : ""}</button>
          ))}
        </div>
      </div>
    </aside>
  );
}

function HeightScale({ items, lang }: { items: LegendItem[]; lang: Lang }) {
  const ranked = items.filter((item) => RAMP.includes(item.color)).slice(0, RAMP.length);
  if (ranked.length !== RAMP.length) return null;
  return (
    <svg className="height-scale" viewBox="0 0 280 112" role="img" aria-label={tx(SHELL.heightScale, lang)}>
      <title>{tx(SHELL.heightScale, lang)}</title>
      {ranked.map((item, i) => {
        const range = item.label.replace(/^.*?:\s*/u, "");
        const parts = range.split(" – ");
        const height = (i + 1) * 9;
        const x = 6 + i * 55;
        return (
          <g key={item.color}>
            <title>{item.label}</title>
            <rect x={x} y={62 - height} width="44" height={height} fill={item.color} stroke="#0f222d" />
            <text x={x + 22} y="78" textAnchor="middle">
              <tspan x={x + 22}>{parts[0]}</tspan>
              {parts[1] && <tspan x={x + 22} dy="13">– {parts[1]}</tspan>}
            </text>
          </g>
        );
      })}
    </svg>
  );
}

export function LegendCard({ bundle, lang, lens, style, onGuide, globe = false, onTour }: {
  bundle: Bundle; lang: Lang; lens: LensId; style: LensStyle; onGuide: () => void; globe?: boolean; onTour?: () => void;
}) {
  // Phones start with the legend folded to its title so the map shows first.
  const [open, setOpen] = useState(() => window.innerWidth >= 900);
  const [more, setMore] = useState(false);
  const name = LENSES.find((l) => l.id === lens)?.[lang] ?? lens;
  const layer = bundle.layers[lens];
  // Most common year and source among the published values this lens colours.
  const vintage = useMemo(() => {
    if (!style.metric || !style.level) return "";
    const recs = style.level === "pr" ? bundle.regions.pr : bundle.regions.cma.filter((c) => c.cmatype === "B");
    const years = new Map<string, number>();
    const srcs = new Map<string, number>();
    for (const r of recs) {
      const m = r.metrics[style.metric];
      if (m?.status !== "ok") continue;
      years.set(m.year ?? "", (years.get(m.year ?? "") ?? 0) + 1);
      srcs.set(m.source ?? "", (srcs.get(m.source ?? "") ?? 0) + 1);
    }
    const top = (m: Map<string, number>) => [...m.entries()].sort((a, b) => b[1] - a[1])[0]?.[0] ?? "";
    const y = top(years);
    const s = top(srcs);
    return [period(y, lang), s].filter(Boolean).join(" · ");
  }, [bundle, style, lang]);
  const items: LegendItem[] = style.legend(lang);
  return (
    <section className={`legend-card${open ? "" : " closed"}`} aria-label={t("legend", lang)}>
      <header>
        <h2>{name}</h2>
        <button type="button" className="round-btn" aria-expanded={open} onClick={() => setOpen(!open)}
                aria-label={open ? tx(SHELL.close, lang) : name}>{open ? "▾" : "▴"}</button>
      </header>
      {open && (
        <>
          {QUALITY[lens] && <span className="quality">{tx(SHELL.quality, lang)}{colon(lang)} {QUALITY[lens]?.[lang]}</span>}
          {LENS_WHAT[lens] && <p className="what">{LENS_WHAT[lens]?.[lang]}</p>}
          <ul className="legend-list">
            {items.map((it) => (
              <li key={it.label}><span className="sw" style={{ background: it.color }} aria-hidden="true" />{it.label}</li>
            ))}
          </ul>
          {globe && <p className="globe-note">{tx(style.metric ? SHELL.globeHeight : SHELL.globeTerrain, lang)}</p>}
          {globe && style.metric && <HeightScale items={items} lang={lang} />}
          {globe && onTour && <button type="button" className="tour-btn" onClick={onTour} aria-label={tx(SHELL.tourFindings, lang)}>{tx(SHELL.tour, lang)}</button>}
          {vintage && <p className="src"><strong>{tx(SHELL.source, lang)}{colon(lang)}</strong> {vintage}</p>}
          <button type="button" className="link-btn" aria-expanded={more} onClick={() => setMore(!more)}>
            {more ? tx(SHELL.fewer, lang) : tx(SHELL.details, lang)}
          </button>
          {more && <>
          {layer?.scope && <p className="note">{layer.scope}</p>}
          {(layer?.caveats ?? []).map((c) => <p key={c} className="note" lang="en">{c}</p>)}
          {style.metric && <p className="src">{METRIC_LABELS[style.metric]?.[lang] ?? ""}</p>}
          <h3>{tx(SHELL.markers, lang)}</h3>
          <ul className="legend-list markers">
            <li><span className="mk wonder" aria-hidden="true">◆</span>{t("wonders", lang)}</li>
            {bundle.layers.cluster_beacons?.display && <li><span className="mk beacon" aria-hidden="true">◆</span>{t("beacons", lang)}</li>}
            {bundle.layers.ai_compute?.display && (
              <li><span className="mk compute" aria-hidden="true" />{t("aiCompute", lang)} · <a href="https://bc-aicompass.ca/" target="_blank" rel="noreferrer">{t("aiComputeCredit", lang)}</a></li>
            )}
          </ul>
          <button type="button" className="link-btn" onClick={onGuide}>{tx(SHELL.howRead, lang)}</button>
          <p className="disc">{t("disclaimer", lang)}</p>
          </>}
        </>
      )}
    </section>
  );
}

export function Modal({ open, onClose, labelledBy, className, children }: {
  open: boolean; onClose: () => void; labelledBy: string; className?: string; children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const d = ref.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);
  return <dialog ref={ref} className={`modal ${className ?? ""}`} onClose={onClose} aria-labelledby={labelledBy}>{children}</dialog>;
}

export function WelcomeCard({ bundle, lang, open, onClose, onFinding, onChain, findings }: {
  bundle: Bundle; lang: Lang; open: boolean; onClose: () => void;
  onFinding: (f: Finding) => void; onChain: () => void; findings: Finding[];
}) {
  const date = bundle.provenance.built_at.slice(0, 10);
  const icons: Record<string, string> = { economy: "gold", business: "industry", venture: "growth", science: "science", rd: "lab" };
  const iconFor = (f: Finding) => {
    const k = Object.keys(icons).find((x) => f.layer.includes(x) || f.metric.includes(x) || f.id.includes(x));
    return k ? icons[k]! : "spark";
  };
  return (
    <Modal open={open} onClose={onClose} labelledBy="welcome-title" className="welcome">
      <button type="button" className="round-btn corner" onClick={onClose} aria-label={tx(SHELL.close, lang)}>×</button>
      <p className="kicker">{tx(SHELL.welcomeKicker, lang)}</p>
      <h2 id="welcome-title">{tx(SHELL.welcomeTitle, lang)}</h2>
      <p className="lead">{ABOUT.lead[lang]} {tx(SHELL.pickStart, lang)}.</p>
      <p className="beta-note">{tx(SHELL.welcomeNote, lang)}</p>
      <div className="starts">
        <button type="button" className="start" onClick={onChain}>
          <Icon name="chain" size={24} /><span><strong>{tx(SHELL.chainStory, lang)}</strong><span>{tx(SHELL.chainStoryLine, lang)}</span></span>
        </button>
        {findings.map((f) => (
          <button key={f.id} type="button" className="start" onClick={() => onFinding(f)}>
            <Icon name={iconFor(f)} size={24} /><span><strong>{f.title[lang]}</strong><span>{f.text[lang]}</span></span>
          </button>
        ))}
        <a className="start" href={`godot/index.html?lang=${lang}`}>
          <Icon name="hex" size={24} /><span><strong>{tx(SHELL.gameStory, lang)}</strong><span>{tx(SHELL.gameStoryLine, lang)}</span></span>
        </a>
      </div>
      <button type="button" className="link-btn" onClick={onClose}>{tx(SHELL.exploreSelf, lang)}</button>
      <p className="foot-note">{tx(SHELL.welcomeFoot, lang).replace("{date}", date)}</p>
    </Modal>
  );
}
