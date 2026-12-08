// Which metrics the Inspector shows, per region level and section, and which layer gates each.
// Shared by Inspector.tsx, the Ask corpus builder (web/worker/corpus) and the Ask Worker, so the bot
// can only see what the map shows. Words only: no figures here.
import type { Layers, LensId } from "./types";

export const CMA_SECTIONS = {
  economy: ["population", "population_2025", "member_municipalities", "vacb_mmxn", "vacb_per_worker", "household_internet_pct"],
  business: ["business_locations_per_1k", "ki_business_locations_per_1k", "business_opening_rate",
    "large_employer_locations_per_10k", "stem_share_pct"],
  science: ["science_works_2021_2025", "science_works_per_100k", "science_top10_share_pct", "research_funding_per_capita",
    "research_chairs_per_100k", "ai_works_2021_2025", "ai_works_share_pct"],
  patentsFunding: ["patents_per_100k", "pct_patents_per_100k", "epo_patents_per_100k", "federal_reach",
    "tech_funding_per_capita"],
  unavailableData: ["vc_per_capita"],
} as const;

// States are the scored regional level in Mexico (GDP is published by state only), so their economy block
// carries the business and digital measures that a sub-state economic region would otherwise carry.
export const ER_SECTIONS = {
  economy: ["population", "gdp_per_capita", "vacb_per_worker", "business_locations_per_1k", "ki_business_locations_per_1k",
    "large_employer_locations_per_10k", "household_internet_pct", "household_internet_pct_2024"],
  science: ["science_works_2021_2025", "science_works_per_100k", "science_top10_share_pct", "research_funding_per_capita",
    "research_chairs_per_100k", "ai_works_share_pct"],
  patentsFunding: ["patents_per_100k", "pct_patents_per_100k", "epo_patents_per_100k", "federal_reach",
    "tech_funding_per_capita"],
} as const;

export const PR_SECTIONS = {
  economy: ["population", "gdp_mmxn", "mining_share_vab_pct", "gerd_pct_gdp"],
  capital: ["vc_per_capita"],
} as const;

// Layer (layers.json key) that must be displayed for a metric to be shown to the bot. The Inspector
// gates the science block on "science"; the others mirror the lens that maps them.
export const METRIC_LAYER: Record<string, string> = {
  science_works_2021_2025: "science", science_works_per_100k: "science", science_top10_share_pct: "science",
  research_funding_per_capita: "science", research_chairs_per_100k: "research_chairs",
  ai_works_2021_2025: "ai_talent", ai_works_share_pct: "ai_talent",
  patents_per_100k: "patents_ip", pct_patents_per_100k: "intl_patents", epo_patents_per_100k: "intl_patents",
  federal_reach: "federal_reach", tech_funding_per_capita: "tech_funding",
  stem_share_pct: "stem_workforce", gdp_per_capita: "economy_gdp", business_locations_per_1k: "business_density",
  household_internet_pct: "digital_access", household_internet_pct_2024: "digital_access",
  vc_per_capita: "venture_capital",
};

// Measures each lens colours the map by (lens.ts), used to add the selected region's cards.
export const LENS_MEASURES: Record<LensId, readonly string[]> = {
  terrain: [], economy_gdp: ["gdp_per_capita"], business_density: ["business_locations_per_1k"],
  venture_capital: ["vc_per_capita"], science: ["science_works_per_100k"],
  innovation_chain: ["chain"], federal_reach: ["federal_reach"], patents_ip: ["patents_per_100k"],
  intl_patents: ["pct_patents_per_100k", "epo_patents_per_100k"],
  stem_workforce: ["stem_share_pct"], research_chairs: ["research_chairs_per_100k"], tech_funding: ["tech_funding_per_capita"],
  ai_talent: ["ai_works_share_pct"], digital_access: ["household_internet_pct"],
};

export function metricShown(layers: Layers, key: string): boolean {
  const layer = METRIC_LAYER[key];
  return !layer || layers[layer]?.display === true;
}

export function shownKeys(level: "cma" | "er" | "pr"): string[] {
  const s = level === "cma" ? CMA_SECTIONS : level === "er" ? ER_SECTIONS : PR_SECTIONS;
  return Object.values(s).flat();
}
