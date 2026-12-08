import { BIOME_COLORS, NO_DATA, RAMP, mute, quantiles } from "./colors";
import { BIOME_LABELS, METRIC_LABELS, OUTCOMES, colon, num, decimalsFor, t } from "./i18n";
import type { Bundle, Lang, LensId } from "./types";

export interface LegendItem {
  color: string;
  label: string;
}

export interface LensStyle {
  colorOf: (cma: string | null, pr: string, biome: number) => string;
  legend: (lang: Lang) => LegendItem[];
  metric: string | null;
  level: "cma" | "pr" | null;
}

// Context hexes (outside the measured places) fade toward the dark map ground so the data colours stand out.
const MUTE_TOWARD = "#1d3440";

export function buildLens(bundle: Bundle, lens: LensId): LensStyle {
  const order = bundle.grid.meta.biome_order ?? [];
  const biomeColor = (b: number) => BIOME_COLORS[order[b] ?? ""] ?? NO_DATA;
  const muted = (b: number) => mute(biomeColor(b), MUTE_TOWARD, 0.72);

  const stateMetric = STATE_LENSES[lens];
  if (stateMetric) {
    // One official measure per state (er records carry every state metric; the hex's pr column is the state).
    // GDP is published by state only (INEGI PIBE), and research works per 100k need a 2021-2025 population,
    // which CONAPO publishes by state; metropolises show their values in the inspector and as city points.
    const metric = stateMetric;
    const byId = new Map(bundle.regions.er.map((r) => [r.id, r]));
    const vals = bundle.regions.er
      .filter((r) => r.metrics[metric]?.status === "ok")
      .map((r) => r.metrics[metric]?.value as number);
    const q = quantiles(vals);
    return {
      metric,
      level: "pr",
      colorOf: (_cma, pr) => {
        const m = byId.get(pr)?.metrics[metric];
        if (!m || m.status !== "ok" || typeof m.value !== "number") return NO_DATA;
        return RAMP[q.classOf(m.value)] ?? NO_DATA;
      },
      legend: (lang) => [...rampLegend(q.breaks, metric, lang), { color: NO_DATA, label: t("noData", lang) }],
    };
  }

  if (lens === "business_density") {
    const metric = "business_locations_per_1k";
    const byId = new Map(bundle.regions.cma.map((c) => [c.id, c]));
    const vals = bundle.regions.cma
      .filter((c) => c.cmatype === "B" && c.metrics[metric]?.status === "ok")
      .map((c) => c.metrics[metric]?.value as number);
    const q = quantiles(vals);
    return {
      metric,
      level: "cma",
      colorOf: (cma, _pr, b) => {
        if (!cma) return muted(b);
        const c = byId.get(cma);
        if (!c) return muted(b);
        if (c.cmatype !== "B") return NO_DATA;
        const m = c.metrics[metric];
        if (!m || m.status !== "ok" || typeof m.value !== "number") return NO_DATA;
        return RAMP[q.classOf(m.value)] ?? NO_DATA;
      },
      legend: (lang) => [
        ...rampLegend(q.breaks, metric, lang),
        { color: NO_DATA, label: t("caEstimated", lang) },
        { color: muted(0), label: t("outsideCma", lang) },
      ],
    };
  }

  const measure = MEASURE_LENSES[lens];
  if (measure) {
    // One measure per metropolis: five equal-sized classes from the 70 scored metropolises; conurbations with a
    // measured value use the same classes; places with no value are grey (N/A, never 0); land outside every
    // metropolis stays muted.
    const metric = measure;
    const byId = new Map(bundle.regions.cma.map((c) => [c.id, c]));
    const vals = bundle.regions.cma
      .filter((c) => c.cmatype === "B" && c.metrics[metric]?.status === "ok")
      .map((c) => c.metrics[metric]?.value as number);
    const q = quantiles(vals);
    return {
      metric,
      level: "cma",
      colorOf: (cma, _pr, b) => {
        if (!cma) return muted(b);
        const m = byId.get(cma)?.metrics[metric];
        if (!m || m.status !== "ok" || typeof m.value !== "number") return NO_DATA;
        return RAMP[q.classOf(m.value)] ?? NO_DATA;
      },
      legend: (lang) => [
        ...rampLegend(q.breaks, metric, lang),
        { color: NO_DATA, label: t("noData", lang) },
        { color: muted(0), label: t("outsideCma", lang) },
      ],
    };
  }

  if (lens === "innovation_chain") {
    // Track 1 diagnosis per metropolis (scores.json). Categories, not a ranking: Okabe-Ito colours (colourblind-safe).
    const byId = new Map(bundle.scores.cma.regions.map((r) => [r.id, r.track1.outcome.label]));
    return {
      metric: null,
      level: "cma",
      colorOf: (cma, _pr, b) => {
        if (!cma) return muted(b);
        const label = byId.get(cma);
        return label ? OUTCOME_COLORS[label] ?? NO_DATA : NO_DATA;
      },
      legend: (lang) => [
        ...Object.entries(OUTCOME_COLORS).map(([k, color]) => ({ color, label: OUTCOMES[k]?.[lang] ?? k })),
        { color: NO_DATA, label: OUTCOMES["not computable"]?.[lang] ?? "Not computable" },
        { color: muted(0), label: t("outsideCma", lang) },
      ],
    };
  }

  // Terrain (and the fallback for any lens that may not display yet).
  return {
    metric: null,
    level: null,
    colorOf: (_cma, _pr, b) => biomeColor(b),
    legend: (lang) => order.map((b) => ({ color: BIOME_COLORS[b] ?? NO_DATA, label: BIOME_LABELS[b]?.[lang] ?? b })),
  };
}

/** Lenses that colour states by one metric (regions.json "er"). */
const STATE_LENSES: Partial<Record<LensId, string>> = {
  economy_gdp: "gdp_per_capita",
  science: "science_works_per_100k",
  venture_capital: "vc_per_capita",
  // REGPAT and the SNII register place people by state only (layers.json scope "state only").
  research_chairs: "research_chairs_per_100k",
  intl_patents: "pct_patents_per_100k",
};

/** Lenses that colour metropolises by one metric from regions.json. */
const MEASURE_LENSES: Partial<Record<LensId, string>> = {
  stem_workforce: "stem_share_pct",
  ai_talent: "ai_works_share_pct",
  digital_access: "household_internet_pct",
  tech_funding: "tech_funding_per_capita",
  patents_ip: "patents_per_100k",
  federal_reach: "federal_reach",
};

/** Track 1 diagnoses (score_pipeline.py labels) -> Okabe-Ito colours. */
export const OUTCOME_COLORS: Record<string, string> = {
  "Chain works": "#009e73",
  "Science ahead of startups": "#e69f00",
  "Patents leaking abroad": "#d55e00",
  "Startups ahead of scaleups": "#cc79a7",
  "Growth ahead of research": "#56b4e9",
  "Low across stages / No clear break": "#f0e442",
};

function rampLegend(breaks: number[], metric: string, lang: Lang, ramp = RAMP): LegendItem[] {
  const d = decimalsFor(metric);
  const label = METRIC_LABELS[metric]?.[lang] ?? metric;
  const items: LegendItem[] = [];
  for (let i = 0; i <= breaks.length; i++) {
    const lo = i === 0 ? null : breaks[i - 1];
    const hi = i < breaks.length ? breaks[i] : null;
    const range = lo === null || lo === undefined
      ? `< ${num(hi ?? 0, lang, d)}`
      : hi === null || hi === undefined
        ? `≥ ${num(lo, lang, d)}`
        : `${num(lo, lang, d)} – ${num(hi, lang, d)}`;
    items.push({ color: ramp[i] ?? NO_DATA, label: i === 0 ? `${label}${colon(lang)} ${range}` : range });
  }
  return items;
}
