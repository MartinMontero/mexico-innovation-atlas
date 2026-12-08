import type { Lang, LensId, MetricRecord, PrRegion, Status } from "./types";

type Dict = Record<string, { es: string; en: string }>;

export const UI: Dict = {
  title: { es: "Atlas de la Innovación en México", en: "Mexico Innovation Atlas" },
  subtitle: {
    es: "Dónde México convierte la ciencia en empresas, en un mapa hexagonal de áreas iguales",
    en: "Where Mexico turns science into companies, on an equal-area hex map",
  },
  lens: { es: "Lente", en: "Lens" },
  howToRead: { es: "Cómo leerlo", en: "How to read" },
  language: { es: "English", en: "Español" },
  languageLabel: { es: "Cambiar a inglés", en: "Switch to Spanish" },
  view4x: { es: "Vista 4X", en: "4X view" },
  view4xLabel: {
    es: "Abrir la vista hexagonal 4X (Godot; mismos datos, mismas reglas)",
    en: "Open the 4X hex view (Godot; same data, same rules)",
  },
  findings: { es: "Hallazgos clave", en: "Key findings" },
  rankings: { es: "Clasificaciones", en: "Rankings" },
  explorer: { es: "Explorador de regiones", en: "Region Explorer" },
  intro: { es: "Tres formas de entrar al mapa", en: "Three ways into the map" },
  close: { es: "Cerrar", en: "Close" },
  loading: { es: "Cargando el atlas…", en: "Loading the atlas…" },
  loadError: { es: "No se pudieron cargar los datos del atlas.", en: "The atlas data could not be loaded." },
  selectHint: {
    es: "Selecciona un hexágono, una ciudad, una fila de la tabla o un punto para examinar una región.",
    en: "Select a hex, a city, a table row or a dot to inspect a region.",
  },
  zoom: { es: "Zoom", en: "Zoom" },
  zoomIn: { es: "Acercar", en: "Zoom in" },
  zoomOut: { es: "Alejar", en: "Zoom out" },
  detail10: { es: "Detalle a 5 km", en: "5 km detail" },
  hiddenLens: { es: "Aún no se muestra", en: "Not shown yet" },
  nearestHex: {
    es: "Hexágono más cercano: ningún centro de la malla de 10 km cae en sus municipios",
    en: "Nearest hex: no 10 km grid centre falls in its municipalities",
  },
  estimated: { es: "estimación", en: "estimated" },
  notAvailable: { es: "No disponible", en: "Not available" },
  na: { es: "N/D", en: "N/A" },
  pending: { es: "Pendiente de verificación", en: "Pending verification" },
  source: { es: "Fuente", en: "Source" },
  year: { es: "Año", en: "Year" },
  cma: { es: "Metrópoli (zona metropolitana o metrópoli municipal)", en: "Metropolis (metropolitan zone or municipal metropolis)" },
  ca: { es: "Zona conurbada", en: "Conurbation" },
  er: { es: "Estado", en: "State" },
  pr: { es: "Entidad federativa", en: "State" },
  economy: { es: "Economía", en: "Economy" },
  business: { es: "Empresas", en: "Business" },
  science: { es: "Ciencia", en: "Science" },
  chain: { es: "Cadena de innovación", en: "Innovation chain" },
  capital: { es: "Capital de riesgo (estado)", en: "Venture capital (state)" },
  patentsFunding: { es: "Patentes y financiamiento federal", en: "Patents & federal funding" },
  unavailableData: { es: "Aún no disponible", en: "Not available yet" },
  stageScores: { es: "Percentiles por etapa (0–100, mediana 50)", en: "Stage percentiles (0–100, median 50)" },
  outcome: { es: "Diagnóstico", en: "Diagnosis" },
  notComputable: { es: "No calculable: falta", en: "Not computable: missing" },
  boundaryFlag: {
    es: "El PIB y la población usan límites distintos; compara con cuidado.",
    en: "GDP and population use different boundaries; compare with care.",
  },
  axisX: { es: "Eje horizontal", en: "Horizontal axis" },
  axisY: { es: "Eje vertical", en: "Vertical axis" },
  sizeByPop: { es: "Tamaño según la población", en: "Size by population" },
  logScale: { es: "log", en: "log" },
  cmasN: { es: "metrópolis", en: "metropolises" },
  provinces: { es: "Entidades federativas", en: "States" },
  cmasTab: { es: "Metrópolis", en: "Metropolises" },
  name: { es: "Nombre", en: "Name" },
  province: { es: "Estado", en: "State" },
  wonders: { es: "Maravillas universitarias", en: "University Wonders" },
  beacons: { es: "Sede de un clúster de innovación", en: "Innovation cluster head office" },
  govHq: {
    es: "La investigación gubernamental con sede aquí no se atribuye a esta ciudad: {n} organismos de gobierno ({w} trabajos propios, 2021–2025) se reportan como totales de gobierno.",
    en: "Government research headquartered here is not credited to this city: {n} government bodies ({w} of their own works, 2021–2025) are reported as government totals.",
  },
  govHqRegion: {
    es: "La investigación gubernamental con sede aquí no se atribuye a este estado: {n} organismos de gobierno ({w} trabajos propios, 2021–2025) se reportan como totales de gobierno.",
    en: "Government research headquartered here is not credited to this state: {n} government bodies ({w} of their own works, 2021–2025) are reported as government totals.",
  },
  scienceHqFlag: {
    es: "Los puntos huecos albergan investigación de gobierno federal o estatal que se reporta como total de gobierno, no se atribuye a la ciudad.",
    en: "Hollow points host federal or state government research that is reported as a government total, not credited to the city.",
  },
  coverage: {
    es: "Los conteos cubren las {q} instituciones más activas de {i} aquí ({c} % de su producción).",
    en: "Counts cover the {q} most active of {i} institutions here ({c}% of their output).",
  },
  aiCompute: { es: "Cómputo e infraestructura de IA", en: "AI compute & infrastructure" },
  aiComputeCredit: { es: "Sin lista verificada para México", en: "No verified list for Mexico" },
  checked: { es: "verificado el", en: "checked" },
  precisionCentroid: { es: "ubicación a nivel ciudad", en: "city-level location" },
  beaconNote: {
    es: "Solo la sede; los miembros y proyectos del clúster están en todo el país.",
    en: "Head office only; cluster members and projects are across the country.",
  },
  wonderRank: { es: "Maravilla", en: "Wonder" },
  citations: { es: "citas recibidas 2021–2025", en: "citations received 2021–2025" },
  legend: { es: "Leyenda", en: "Legend" },
  noData: { es: "sin datos", en: "no data" },
  noDeals: { es: "sin operaciones", en: "no deals" },
  caEstimated: { es: "zona conurbada (no clasificada)", en: "conurbation (not ranked)" },
  outsideCma: { es: "fuera de una metrópoli", en: "outside a metropolis" },
  disclaimer: {
    es: "Proyecto personal; no es un producto oficial del Gobierno de México, INEGI, SECIHTI, SEDATU, CONAPO ni IMPI.",
    en: "Personal project, not an official product of the Government of Mexico, INEGI, SECIHTI, SEDATU, CONAPO or IMPI.",
  },
  skip: { es: "Ir al mapa", en: "Skip to the map" },
};

export function t(key: keyof typeof UI | string, lang: Lang): string {
  const e = UI[key];
  return e ? e[lang] : key;
}

export const LENSES: { id: LensId; es: string; en: string }[] = [
  { id: "terrain", es: "Relieve y cobertura", en: "Terrain" },
  { id: "economy_gdp", es: "Economía: PIB por persona", en: "Economy: GDP per person" },
  { id: "business_density", es: "Densidad de negocios", en: "Business density" },
  { id: "venture_capital", es: "Capital de riesgo", en: "Venture capital" },
  { id: "science", es: "Ciencia y citas", en: "Science & citations" },
  { id: "innovation_chain", es: "Dónde se rompe la cadena", en: "Where the chain breaks" },
  { id: "federal_reach", es: "Tecnología profunda y alcance federal", en: "Deep tech & federal reach" },
  { id: "patents_ip", es: "Patentes y propiedad intelectual", en: "Patents & IP ownership" },
  { id: "intl_patents", es: "Patentes internacionales (PCT)", en: "International patents (PCT)" },
  { id: "stem_workforce", es: "Fuerza laboral CTIM", en: "STEM workforce" },
  { id: "research_chairs", es: "Investigadores del SNII", en: "SNII researchers" },
  { id: "tech_funding", es: "Financiamiento IA, cuántica y chips", en: "AI, quantum & chips funding" },
  { id: "ai_talent", es: "Investigación en IA", en: "AI research" },
  { id: "digital_access", es: "Acceso digital", en: "Digital access" },
];

// Spanish versions of the reasons in layers.json (which the builder writes in English).
export const LAYER_REASON_ES: Record<string, string> = {
  innovation_chain: "La etapa de Patentes aún no tiene una fuente mexicana por lugar (IMPI), y el financiamiento de proyectos de SECIHTI (F002/F003) no está en el catálogo de datos.gob.mx.",
  federal_reach: "No existe un registro geocodificado de beneficiarios de programas federales de innovación.",
  patents_ip: "El IMPI no publica solicitudes por lugar del inventor en una tabla legible por máquina.",
  intl_patents: "Requiere los archivos REGPAT de la OCDE (el servidor responde 403 a los scripts; descarga del propietario).",
  tech_funding: "No existe un registro geocodificado del financiamiento federal a tecnología.",
  stem_workforce: "El campo de estudio está en la muestra del Censo 2020, no en ITER; aún no se construye.",
  research_chairs: "El padrón del SNII (SECIHTI) solo se publica en repodatos.atdt.gob.mx, que rechaza clientes automatizados; requiere descarga del propietario.",
  venture_capital: "No hay una serie pública de capital de riesgo por estado (AMEXCAP publica totales nacionales).",
  cluster_beacons: "No existe una lista nacional oficial de clústeres de innovación con sedes verificadas.",
  ai_compute: "No hay una lista verificada de organizaciones de cómputo e infraestructura de IA en México.",
};

// Reasons that apply to any layer (layers.json "reason" in English -> Spanish).
export const REASON_ES: Record<string, string> = {
  "data conditions are met; waiting for an independent audit verdict (SPEC §5.8)":
    "Los datos están listos; la capa espera el veredicto de una auditoría independiente (SPEC §5.8).",
};

/** A hidden layer's reason in the reader's language: shared reasons first, then the per-layer Spanish text. */
export function layerReason(id: string, reason: string | undefined, lang: Lang): string {
  if (lang !== "es") return reason ?? "";
  return (reason && REASON_ES[reason]) ?? LAYER_REASON_ES[id] ?? reason ?? "";
}

/** Re-audit R2: the part of a shown value's note a reader must see beside it (one dominant agreement, or a real 0). */
export function valueNote(note: string | null | undefined, lang: Lang): string | null {
  const one = /^one agreement is (\d+)% of this total/.exec(note ?? "");
  if (one) return lang === "es" ? `un solo convenio representa ${one[1]} % de este total` : `one agreement is ${one[1]}% of this total`;
  // A municipality created after 2020 from a member (MISSING_WORK E16).
  const succ = /^plus (.+), created after 2020 from a member; counted in every figure after 2020$/.exec(note ?? "");
  if (succ) return lang === "es"
    ? `más ${succ[1]}, creado después de 2020 a partir de un municipio miembro; se cuenta en toda cifra posterior a 2020`
    : `plus ${succ[1]}, created after 2020 from a member; counted in every figure after 2020`;
  const lost = /^part of (.+) after 2020; outside this metro's figures after 2020$/.exec(note ?? "");
  if (lost) return lang === "es"
    ? `parte de ${(lost[1] ?? "").replace(/ people in 2020, became part of /g, " habitantes en 2020, pasó a ")} después de 2020; fuera de las cifras posteriores a 2020 de esta metrópoli`
    : `part of ${lost[1]} after 2020; outside this metro's figures after 2020`;
  // Survey precision (ENDUTIH): coefficient of variation and 90% confidence interval as published by INEGI.
  const cv = /CV ([\d.]+)%, 90% interval ([\d.]+)-([\d.]+)%/.exec(note ?? "");
  if (cv) {
    const [a, b, c] = [1, 2, 3].map((i) => num(Number(cv[i]), lang, 1));
    return lang === "es" ? `encuesta: CV ${a} %, intervalo al 90 %: ${b}–${c} %` : `survey: CV ${a}%, 90% interval ${b}–${c}%`;
  }
  return null;
}

export const METRIC_LABELS: Dict = {
  population: { es: "Población", en: "Population" },
  // Metros: the CONAPO projection (sum of member municipalities) that rates divide by; "population" is the 2020 Census.
  population_2025: { es: "Población 2025 (proyección de CONAPO)", en: "Population 2025 (CONAPO projection)" },
  population_mean_2021_2025: { es: "Población media 2021–2025", en: "Mean population 2021–2025" },
  member_municipalities: { es: "Municipios", en: "Municipalities" },
  gdp_mmxn: { es: "PIB (millones de pesos de 2018)", en: "GDP (millions of 2018 pesos)" },
  gdp_per_capita: { es: "PIB por persona (pesos de 2018)", en: "GDP per person (2018 pesos)" },
  mining_share_vab_pct: { es: "Minería, incl. petróleo (% del valor agregado)", en: "Mining incl. oil (% of value added)" },
  vacb_mmxn: { es: "Valor agregado censal (millones de pesos)", en: "Census value added (millions of pesos)" },
  vacb_per_worker: { es: "Valor agregado censal por persona ocupada (pesos)", en: "Census value added per person employed (pesos)" },
  business_locations: { es: "Unidades económicas", en: "Economic units" },
  business_locations_per_1k: { es: "Unidades económicas por 1,000 hab.", en: "Economic units per 1,000" },
  ki_business_locations_per_1k: {
    es: "Unidades intensivas en conocimiento por 1,000 hab.",
    en: "Knowledge-intensive economic units per 1,000",
  },
  science_works_2021_2025: { es: "Trabajos de investigación distintos (2021–25)", en: "Distinct research works (2021–25)" },
  science_works_per_100k: { es: "Trabajos por 100 mil hab. (2021–25)", en: "Research works per 100k (2021–25)" },
  science_top10_share_pct: { es: "Parte en el 10 % más citado del mundo (%)", en: "Share in global top 10% cited (%)" },
  ai_works_2021_2025: { es: "Trabajos de investigación en IA (2021–25)", en: "AI research works (2021–25)" },
  ai_works_share_pct: { es: "Investigación en IA (% de los trabajos)", en: "AI research (% of works)" },
  household_internet_pct: { es: "Viviendas con internet (%)", en: "Homes with internet (%)" },
  household_internet_pct_2024: { es: "Hogares con internet, encuesta 2024 (%)", en: "Households with internet, 2024 survey (%)" },
  // Audit M4: an annual mean of applications; the period is shown with each value, so the label carries no years.
  patents_per_100k: { es: "Solicitudes de patente por 100 mil hab. al año (media anual)", en: "Patent applications per 100k per year (annual mean)" },
  pct_patents_per_100k: { es: "Solicitudes PCT por 100 mil hab. al año (media anual)", en: "PCT applications per 100k per year (annual mean)" },
  epo_patents_per_100k: { es: "Solicitudes ante la OEP por 100 mil hab. al año (media anual)", en: "EPO applications per 100k per year (annual mean)" },
  vc_per_capita: { es: "Capital de riesgo por persona (pesos)", en: "Venture capital per person (pesos)" },
  gerd_pct_gdp: { es: "Gasto en I+D (% del PIB)", en: "R&D spending (% of GDP)" },
  federal_reach: { es: "Financiamiento federal a la innovación por persona (pesos/año)", en: "Federal innovation funding per person (pesos/yr)" },
  research_funding_per_capita: { es: "Financiamiento de proyectos SECIHTI por persona (pesos/año)", en: "SECIHTI project funding per person (pesos/yr)" },
  research_chairs_per_100k: { es: "Investigadores del SNII por 100 mil hab.", en: "SNII researchers per 100k" },
  business_opening_rate: { es: "Nacimientos de negocios por 100 activos (12 meses)", en: "Business births per 100 active (12 months)" },
  large_employer_locations_per_10k: { es: "Establecimientos con 101+ personas por 10 mil hab.", en: "Establishments with 101+ people per 10k" },
  stem_share_pct: { es: "Personas ocupadas en profesiones CTIM (%)", en: "Workers in STEM occupations (%)" },
  tech_funding_per_capita: { es: "Financiamiento IA, cuántica y chips por persona (pesos/año)", en: "AI, quantum & chips funding per person (pesos/yr)" },
};

export const STAGES: Dict = {
  science: { es: "Ciencia", en: "Science" },
  patents: { es: "Patentes y PI", en: "Patents & IP" },
  startups: { es: "Emprendimiento", en: "Startups" },
  scaleup: { es: "Escalamiento y capital", en: "Scale-up & capital" },
};

export const OUTCOMES: Dict = {
  "not computable": { es: "No calculable", en: "Not computable" },
  "Chain works": { es: "La cadena funciona", en: "Chain works" },
  "Science ahead of startups": { es: "La ciencia va delante del emprendimiento", en: "Science ahead of startups" },
  "Patents leaking abroad": { es: "Patentes que se van al extranjero", en: "Patents leaking abroad" },
  "Startups ahead of scaleups": { es: "El emprendimiento va delante del escalamiento", en: "Startups ahead of scale-ups" },
  "Growth ahead of research": { es: "El crecimiento va delante de la investigación", en: "Growth ahead of research" },
  "Low across stages / No clear break": { es: "Bajo en todas las etapas / sin ruptura clara", en: "Low across stages / no clear break" },
};

export const BIOME_LABELS: Dict = {
  tropical_forest: { es: "Selva tropical", en: "Tropical forest" },
  temperate_forest: { es: "Bosque templado", en: "Temperate forest" },
  shrubland: { es: "Matorral", en: "Shrubland" },
  grassland: { es: "Pastizal", en: "Grassland" },
  cropland: { es: "Agricultura", en: "Cropland" },
  wetland: { es: "Humedal", en: "Wetland" },
  barren: { es: "Suelo desnudo", en: "Barren" },
  urban: { es: "Urbano", en: "Urban" },
  water: { es: "Agua", en: "Water" },
};

const NF: Record<Lang, Intl.NumberFormat[]> = {
  es: [0, 1, 2, 3].map((d) => new Intl.NumberFormat("es-MX", { minimumFractionDigits: d, maximumFractionDigits: d })),
  en: [0, 1, 2, 3].map((d) => new Intl.NumberFormat("en-US", { minimumFractionDigits: d, maximumFractionDigits: d })),
};

export function num(v: number, lang: Lang, digits = 0): string {
  // Up to 3 decimals: REGPAT rates (decimalsFor) are below 1 per 100k (audit 2, MJ1).
  const f = NF[lang][Math.max(0, Math.min(3, digits))];
  return f ? f.format(v) : String(v);
}

export function decimalsFor(metric: string): number {
  if (metric === "ki_business_locations_per_1k") return 2;
  // REGPAT rates in Mexico are below 1 per 100k: one decimal would print a measured 0.025 as 0.0.
  if (metric === "pct_patents_per_100k" || metric === "epo_patents_per_100k") return 3;
  if (metric === "business_locations_per_1k" || metric === "gerd_pct_gdp" || metric === "science_top10_share_pct") return 1;
  if (metric === "vc_per_capita" || metric === "ai_works_share_pct") return 2;
  if (["stem_share_pct", "business_opening_rate", "large_employer_locations_per_10k", "research_chairs_per_100k",
       "patents_per_100k", "household_internet_pct", "household_internet_pct_2024",
       "mining_share_vab_pct"].includes(metric)) return 1;
  return 0;
}

// Display a metric record: never shows a blocked or n/a value as a number, prefixes ≈ on estimates.
export function formatMetric(key: string, m: MetricRecord | undefined, lang: Lang): string {
  if (!m) return t("na", lang);
  if (m.status === "blocked") return t("notAvailable", lang);
  if (m.status === "na" || m.value === null) return t("na", lang);
  if (typeof m.value === "boolean") return m.value ? "✓" : "—";
  const s = num(m.value, lang, decimalsFor(key));
  // Audit m8: an imputed value carries is_estimated: true; either flag earns the ≈ (CLAUDE.md rule 6).
  return m.status === "estimated" || m.is_estimated === true ? `≈ ${s}` : s;
}

// Period labels come from the data in English ("2023 (CE 2024) / pop 2020", "2026-11 / pop 2026").
export function period(s: string | null | undefined, lang: Lang): string {
  if (!s) return "";
  if (lang === "en") return s;
  return s.replace(/\bpop\b/g, "pob.").replace(/\(revised\)/, "(revisado)");
}

export function colon(_lang: Lang): string {
  return ":";
}

export function statusLabel(s: Status, lang: Lang): string {
  return { ok: "", estimated: t("estimated", lang), na: t("na", lang), blocked: t("notAvailable", lang) }[s];
}

export function regionName(name: string, _lang: Lang): string {
  // Official Spanish names are kept in both languages (CLAUDE.md: official names unchanged).
  return name;
}

export function provinceName(p: PrRegion | undefined, _lang: Lang): string {
  return p ? p.name : "";
}
