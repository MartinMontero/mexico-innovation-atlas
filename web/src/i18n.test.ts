import { describe, expect, it } from "vitest";
import { num, valueNote } from "./i18n";

describe("i18n number and note formatting", () => {
  it("prints REGPAT rates with three decimals (audit 2, MJ1)", () => {
    expect(num(0.025, "en", 3)).toBe("0.025");
    expect(num(0.322, "es", 3)).toBe("0.322");
  });

  it("shows ENDUTIH survey precision from the value note (E5)", () => {
    const note = "survey estimate of households with internet; CV 1.5%, 90% interval 80.3-84.4%; a different instrument";
    expect(valueNote(note, "en")).toBe("survey: CV 1.5%, 90% interval 80.3–84.4%");
    expect(valueNote(note, "es")).toBe("encuesta: CV 1.5 %, intervalo al 90 %: 80.3–84.4 %");
    expect(valueNote("no precision here", "en")).toBeNull();
  });

  it("names a municipality created after 2020 that a metro's figures include (E16)", () => {
    const note = "plus Villa de Pozos (24059), created after 2020 from a member; counted in every figure after 2020";
    expect(valueNote(note, "en")).toBe(note);
    expect(valueNote(note, "es")).toContain("más Villa de Pozos (24059)");
    const lost = "part of Ahome (25001), 6,332 people in 2020, became part of Juan José Ríos (25020) after 2020; outside this metro's figures after 2020";
    expect(valueNote(lost, "en")).toBe(lost);
    expect(valueNote(lost, "es")).toBe("parte de Ahome (25001), 6,332 habitantes en 2020, pasó a Juan José Ríos (25020) después de 2020; fuera de las cifras posteriores a 2020 de esta metrópoli");
  });
});
