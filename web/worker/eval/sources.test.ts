import { describe, expect, it } from "vitest";
import { langIndex, summarize } from "./sources";

const corpus = [
  { id: "card:er:19:gdp_per_capita:es", lang: "es" },
  { id: "card:er:19:gdp_per_capita:en", lang: "en" },
  { id: "policy:pnd:es-plan:0", lang: "es" },
].map((e) => JSON.stringify(e)).join("\n") + "\n";

describe("eval source summary", () => {
  it("reads each id's language from the corpus", () => {
    const langs = langIndex(corpus);
    expect(langs.get("policy:pnd:es-plan:0")).toBe("es");
    expect(langs.size).toBe(3);
  });

  it("counts sources in the question's language and marks the cited ones", () => {
    const langs = langIndex(corpus);
    const s = summarize(
      [{ id: "card:er:19:gdp_per_capita:es" }, { id: "card:er:19:gdp_per_capita:en" }, { id: "unknown:id" }],
      [{ id: "card:er:19:gdp_per_capita:es" }], "es", langs);
    expect(s.total).toBe(3);
    expect(s.same_lang).toBe(1);
    expect(s.ids).toEqual([
      { id: "card:er:19:gdp_per_capita:es", lang: "es", cited: true },
      { id: "card:er:19:gdp_per_capita:en", lang: "en", cited: false },
      { id: "unknown:id", lang: null, cited: false },
    ]);
  });

  it("handles a reply with no sources", () => {
    expect(summarize(undefined, undefined, "en", new Map())).toEqual({ ids: [], same_lang: 0, total: 0 });
  });
});
