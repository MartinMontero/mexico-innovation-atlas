// Audit 3: feed the notes actually in the published bundle (web/public/data/regions.json) to the web
// valueNote() parser and check what a reader would see. Run from web/: npx vitest run --root .. qa/audit3/c06_notes.test.ts
import { describe, expect, it } from "vitest";
import { readFileSync } from "node:fs";
import { valueNote } from "../../web/src/i18n";

const regions = JSON.parse(readFileSync(new URL("../../web/public/data/regions.json", import.meta.url), "utf-8"));

describe("bundle notes through valueNote", () => {
  it("ENDUTIH notes on all 32 states parse to the CV and interval in the note", () => {
    const out: string[] = [];
    for (const r of regions.er) {
      const m = r.metrics.household_internet_pct_2024;
      const v = valueNote(m.note, "en");
      const mm = /CV ([\d.]+)%, 90% interval ([\d.]+)-([\d.]+)%/.exec(m.note)!;
      expect(v).toBe(`survey: CV ${mm[1]}%, 90% interval ${mm[2]}–${mm[3]}%`);
      expect(valueNote(m.note, "es")).toBe(`encuesta: CV ${mm[1]} %, intervalo al 90 %: ${mm[2]}–${mm[3]} %`);
      out.push(`${r.id} ${m.value} ${v}`);
    }
    expect(out.length).toBe(32);
    console.log(out.join("\n"));
  });

  it("successor notes on the three metros (what the bundle shows today)", () => {
    const res: Record<string, string | null> = {};
    for (const r of regions.cma) {
      const m = r.metrics.member_municipalities;
      if (m && m.note) res[`${r.id} | ${m.note}`] = valueNote(m.note, "en");
    }
    console.log(JSON.stringify(res, null, 1));
    expect(Object.keys(res).length).toBe(3);
  });
});
