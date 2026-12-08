import type { Bundle } from "./types";

// Every number that appears in explanatory prose is derived here from the bundle,
// so the text can never drift from the data (CLAUDE.md rule 1).
export interface Stats {
  hexKm2: number;
  spacingKm: number;
  nCma: number;
  nConurb: number;
  nEr: number;
  gdpYear: string;
  censusYear: string;
}

export function computeStats(b: Bundle): Stats {
  const scored = b.regions.cma.filter((c) => c.cmatype === "B");
  const gdpYear = b.regions.er.map((r) => r.metrics.gdp_per_capita?.year).find((y) => !!y) ?? "";
  const censusYear = scored.map((c) => c.metrics.vacb_mmxn?.year).find((y) => !!y) ?? "";
  return {
    hexKm2: Math.round(b.grid.meta.hex_area_km2),
    spacingKm: b.grid.meta.spacing_m / 1000,
    nCma: scored.length,
    nConurb: b.regions.cma.length - scored.length,
    nEr: b.regions.er.length,
    gdpYear,
    censusYear,
  };
}
