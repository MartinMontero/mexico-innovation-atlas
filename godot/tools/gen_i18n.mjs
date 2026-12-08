// Writes the dictionaries at the top of godot/scripts/i18n.gd from web/src/i18n.ts, so the 4X view and the 2D
// atlas say the same thing. Only the Godot-only keys (GODOT_UI below) are written here. Words only: no figures.
//   node godot/tools/gen_i18n.mjs        (Node 22.18+ imports the .ts file directly)
import { readFileSync, writeFileSync } from "node:fs";
import { BIOME_LABELS, LAYER_REASON_ES, LENSES, METRIC_LABELS, OUTCOMES, STAGES, UI } from "../../web/src/i18n.ts";

const GODOT_UI = {
  subtitle4x: { es: "Vista hexagonal 4X · mismos datos, mismas reglas que el atlas 2D", en: "4X hex view · same bundle, same rules as the 2D atlas" },
  language: { es: "English", en: "Español" },
  view2d: { es: "Atlas 2D", en: "2D atlas" },
  selectHint: { es: "Seleccione un hexágono, el estandarte de una ciudad o una Maravilla para examinar una región.", en: "Select a hex, a city banner or a Wonder to inspect a region." },
  home: { es: "Ver todo México", en: "Fit Mexico" },
  sourceShow: { es: "fuente", en: "source" },
  sourceTitle: { es: "De dónde viene esta cifra", en: "Where this figure comes from" },
  fetched: { es: "descargado el", en: "fetched" },
  openSource: { es: "Abrir la fuente", en: "Open the source" },
  vintage: { es: "edición", en: "vintage" },
  noProvenance: { es: "No hay insumo bruto registrado para esta fuente", en: "No raw input recorded for this source" },
  sources: { es: "Fuentes", en: "Sources" },
  sourcesIntro: {
    es: "Cada cifra de este mapa se construye con estos insumos públicos. Cada uno indica su editor, su tabla, su edición, cuándo se descargó y su SHA-256, para que los números puedan rehacerse y verificarse.",
    en: "Every figure on this map is built from these public inputs. Each one lists its publisher, table, vintage, when it was fetched and its SHA-256, so the numbers can be rebuilt and checked.",
  },
  builtAt: { es: "Datos generados el", en: "Bundle built" },
  knownGaps: { es: "Lagunas conocidas", en: "Known gaps" },
  knownGapsIntro: { es: "Capas que aún no se muestran, y por qué. Los datos faltantes se muestran como N/D, nunca como cero.", en: "Layers not shown yet, and why. Missing data is shown as N/A, never as zero." },
  caveats: { es: "Advertencias sobre las capas mostradas", en: "Caveats on the layers shown" },
  sourceLanguage: { es: " (texto de la fuente, en inglés)", en: "" },
  conditions: { es: "Condiciones", en: "Conditions" },
  aiTalent: { es: "Investigación en IA (OpenAlex)", en: "AI research (OpenAlex)" },
  peers: { es: "Comparación con metrópolis de tamaño similar", en: "Compared with metropolises of similar size" },
  peersIntro: {
    es: "Mediana de las metrópolis de {band}. Solo cuentan los valores publicados: se excluyen las estimaciones (≈) y los N/D.",
    en: "Median of the metropolises with {band}. Only published values count: estimates (≈) and N/A are left out.",
  },
  median: { es: "mediana", en: "median" },
  aboveMedian: { es: "por encima de la mediana", en: "above the median" },
  belowMedian: { es: "por debajo de la mediana", en: "below the median" },
  atMedian: { es: "en la mediana", en: "at the median" },
  dataVintage: { es: "Datos", en: "Data" },
  compareWith: { es: "Comparar con otra ciudad", en: "Compare with another city" },
  pickSecond: { es: "Elija una segunda ciudad en el mapa (Esc para cancelar).", en: "Pick a second city on the map (Esc to cancel)." },
  cancel: { es: "Cancelar", en: "Cancel" },
  compareTitle: { es: "Comparar", en: "Compare" },
  compareIntro: {
    es: "Valores publicados, lado a lado; nada se clasifica ni se combina. Cada cifra indica si las dos son comparables.",
    en: "Values as published, side by side; nothing is ranked or combined. Each figure says whether the two can be compared.",
  },
  verdict_ok: { es: "Comparables en todas las cifras mostradas", en: "Comparable on every figure shown" },
  verdict_care: { es: "Comparables con cuidado: lea la nota bajo cada cifra", en: "Comparable with care: read the note under each figure" },
  verdict_cannot: { es: "No se pueden comparar con estas cifras", en: "Cannot be compared on these figures" },
  state_ok: { es: "Comparable", en: "Comparable" },
  state_care: { es: "Con cuidado", en: "With care" },
  state_cannot: { es: "No comparable", en: "Cannot compare" },
  reasonMissing: { es: "no disponible para {x}", en: "not available for {x}" },
  reasonEstimated: { es: "un valor es una estimación (≈)", en: "one value is an estimate (≈)" },
  reasonYears: { es: "años distintos: {a} y {b}", en: "different years: {a} and {b}" },
  reasonSource: { es: "fuentes distintas", en: "different sources" },
  reasonBoundary: { es: "al menos una usa límites distintos para la cifra y la población", en: "at least one of them uses different boundaries for the figure and the population" },
  endCompare: { es: "Terminar la comparación", en: "End comparison" },
  lessMotion: { es: "Menos animación", en: "Less motion" },
  coverageTitle: { es: "Cobertura", en: "Coverage" },
  coverageIntro: {
    es: "Cuántos lugares tienen cada cifra, contados a partir de los datos. Las estimaciones llevan ≈; N/D significa que la fuente no publica nada para ese lugar; No disponible significa que la fuente está bloqueada.",
    en: "How many places have each figure, counted from the bundle. Estimated values carry ≈; N/A means the source publishes nothing for that place; not available means the source is blocked.",
  },
  lvl_cma: { es: "Metrópolis", en: "Metropolises" },
  lvl_ca: { es: "Zonas conurbadas", en: "Conurbations" },
  lvl_er: { es: "Estados", en: "States" },
  lvl_pr: { es: "Entidades federativas", en: "States" },
  col_figure: { es: "Cifra", en: "Figure" },
  col_where: { es: "Lugares", en: "Places" },
  col_ok: { es: "publicados", en: "published" },
  col_est: { es: "≈", en: "≈" },
  col_na: { es: "N/D", en: "N/A" },
  col_blocked: { es: "no disp.", en: "not avail." },
  yields: { es: "Rendimientos de la ciudad", en: "City yields" },
  yieldKey: { es: "Rendimientos: ≈ estimación · N/D no disponible · … pendiente de verificación", en: "City yields: ≈ estimated · N/A not available · … pending verification" },
  population: { es: "Población", en: "Population" },
};

// Keys the Godot client reads (the current i18n.gd UI keys), in this order.
const KEYS = ("title subtitle4x lens language view2d close loading loadError selectHint zoomIn zoomOut home detail10 hiddenLens nearestHex " +
  "estimated notAvailable na pending cma ca er pr economy business science chain unavailableData stageScores outcome " +
  "notComputable patentsFunding wonders beacons beaconNote govHq govHqRegion coverage aiCompute aiComputeCredit checked " +
  "precisionCentroid sourceShow sourceTitle fetched openSource vintage noProvenance sources sourcesIntro builtAt knownGaps " +
  "knownGapsIntro caveats sourceLanguage conditions aiTalent peers peersIntro median aboveMedian belowMedian atMedian " +
  "dataVintage compareWith pickSecond cancel compareTitle compareIntro verdict_ok verdict_care verdict_cannot state_ok " +
  "state_care state_cannot reasonMissing reasonEstimated reasonYears reasonSource reasonBoundary endCompare lessMotion " +
  "coverageTitle coverageIntro lvl_cma lvl_ca lvl_er lvl_pr col_figure col_where col_ok col_est col_na col_blocked " +
  "wonderRank citations legend noData noDeals caEstimated outsideCma yields yieldKey disclaimer population source").split(" ");

const q = (s) => JSON.stringify(s);
const pair = (v) => `{"es": ${q(v.es)}, "en": ${q(v.en)}}`;
const lines = [];
lines.push("const UI := {");
for (const k of KEYS) {
  const v = GODOT_UI[k] ?? UI[k];
  if (!v) throw new Error(`no string for ${k}`);
  lines.push(`\t${q(k)}: ${pair(v)},`);
}
lines.push("}", "");
lines.push("const LENSES := [");
for (const l of LENSES) lines.push(`\t{"id": ${q(l.id)}, "es": ${q(l.es)}, "en": ${q(l.en)}},`);
lines.push("]", "");
lines.push("const LAYER_REASON_ES := {");
for (const [k, v] of Object.entries(LAYER_REASON_ES)) lines.push(`\t${q(k)}: ${q(v)},`);
lines.push("}", "");
for (const [name, d] of [["METRIC_LABELS", METRIC_LABELS], ["STAGES", STAGES], ["OUTCOMES", OUTCOMES], ["BIOME_LABELS", BIOME_LABELS]]) {
  lines.push(`const ${name} := {`);
  for (const [k, v] of Object.entries(d)) lines.push(`\t${q(k)}: ${pair(v)},`);
  lines.push("}", "");
}
const GEN_START = "## --- generated by godot/tools/gen_i18n.mjs from web/src/i18n.ts: do not edit by hand ---";
const GEN_END = "## --- end of generated dictionaries ---";
const path = new URL("../scripts/i18n.gd", import.meta.url);
const src = readFileSync(path, "utf-8");
const a = src.indexOf(GEN_START);
const b = src.indexOf(GEN_END);
if (a < 0 || b < 0) throw new Error("generated markers not found in i18n.gd");
writeFileSync(path, src.slice(0, a + GEN_START.length) + "\n" + lines.join("\n") + src.slice(b));
console.log(`i18n.gd: ${KEYS.length} UI keys, ${LENSES.length} lenses, ${Object.keys(METRIC_LABELS).length} metric labels`);
