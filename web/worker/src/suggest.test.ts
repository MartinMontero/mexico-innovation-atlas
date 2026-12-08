import { describe, expect, it } from "vitest";
import { handleSuggest, quote, render, validateSuggestion, type SuggestDeps } from "./suggest";

const good = {
  kind: "correction", title: "Población de Mérida", text: "La cifra de población de Mérida no coincide con CONAPO 2025.",
  place: "Mérida", source: "https://www.gob.mx/conapo", credit: "Ana", lang: "es", consent: true, token: "tok", website: "",
};

describe("validateSuggestion", () => {
  it("accepts a complete submission", () => {
    const v = validateSuggestion(good);
    expect(v.ok).toBe(true);
    if (v.ok) expect(v.s).toMatchObject({ kind: "correction", place: "Mérida", lang: "es" });
  });
  it("rejects a missing consent, a bad kind, short text and a filled honeypot", () => {
    expect(validateSuggestion({ ...good, consent: false })).toEqual({ ok: false, error: "consent" });
    expect(validateSuggestion({ ...good, kind: "spam" })).toEqual({ ok: false, error: "kind" });
    expect(validateSuggestion({ ...good, text: "corto" })).toEqual({ ok: false, error: "text" });
    expect(validateSuggestion({ ...good, website: "http://x" })).toEqual({ ok: false, error: "honeypot" });
  });
  it("accepts only http(s) source links", () => {
    expect(validateSuggestion({ ...good, source: "javascript:alert(1)" })).toEqual({ ok: false, error: "source" });
    expect(validateSuggestion({ ...good, source: "" }).ok).toBe(true);
  });
  it("rejects a multi-line title", () => {
    expect(validateSuggestion({ ...good, title: "a\nb c d e" })).toEqual({ ok: false, error: "title" });
  });
});

describe("render", () => {
  it("quotes the text and silences mentions and issue references", () => {
    const v = validateSuggestion({ ...good, text: "Hola @owner, ver #12\n# Encabezado" });
    if (!v.ok) throw new Error("invalid");
    const r = render(v.s, "abcd1234", "2026-12-08");
    expect(r.path).toBe("contributions/2026-12-08-abcd1234.md");
    expect(r.body).toContain("> Hola @​owner, ver #​12");
    expect(r.body).toContain("> # Encabezado");
    expect(r.body).not.toMatch(/^# Encabezado/m);
    expect(quote("a\nb")).toBe("> a\n> b");
  });
});

function deps(over: Partial<SuggestDeps> = {}, calls: string[] = []): SuggestDeps {
  return {
    repo: "o/r", token: "t", turnstileSecret: "s", limit: async () => true, dayCount: async () => 0, addDay: async () => {},
    now: () => new Date("2026-12-08T12:00:00Z"), randomId: () => "abcd1234",
    fetch: (async (input: string, init?: RequestInit) => {
      calls.push(`${init?.method ?? "GET"} ${input}`);
      if (input.includes("turnstile")) return Response.json({ success: true });
      if (input.endsWith("/git/ref/heads/main")) return Response.json({ object: { sha: "abc" } });
      if (input.endsWith("/pulls")) return Response.json({ number: 7, html_url: "https://github.com/o/r/pull/7" }, { status: 201 });
      return Response.json({}, { status: 201 });
    }) as typeof fetch,
    ...over,
  };
}

describe("handleSuggest", () => {
  it("creates a branch, a file and a pull request", async () => {
    const calls: string[] = [];
    const r = await handleSuggest(good, deps({}, calls));
    expect(r).toEqual({ status: 201, body: { ok: true, number: 7, url: "https://github.com/o/r/pull/7" } });
    expect(calls).toEqual([
      "POST https://challenges.cloudflare.com/turnstile/v0/siteverify",
      "GET https://api.github.com/repos/o/r/git/ref/heads/main",
      "POST https://api.github.com/repos/o/r/git/refs",
      "PUT https://api.github.com/repos/o/r/contents/contributions/2026-12-08-abcd1234.md",
      "POST https://api.github.com/repos/o/r/pulls",
    ]);
  });
  it("stops before GitHub when Turnstile, the rate limit or the daily cap says no", async () => {
    const calls: string[] = [];
    const noTs = deps({ fetch: (async (i: string) => { calls.push(i); return Response.json({ success: false }); }) as typeof fetch });
    expect((await handleSuggest(good, noTs)).status).toBe(403);
    expect(calls.every((c) => c.includes("turnstile"))).toBe(true);
    expect((await handleSuggest(good, deps({ limit: async () => false }))).status).toBe(429);
    expect((await handleSuggest(good, deps({ dayCount: async () => 40 }))).body).toEqual({ ok: false, error: "daily_cap" });
  });
  it("reports a GitHub failure without details", async () => {
    const d = deps({ fetch: (async (i: string) => i.includes("turnstile") ? Response.json({ success: true })
      : new Response("no", { status: 401 })) as typeof fetch });
    expect(await handleSuggest(good, d)).toEqual({ status: 502, body: { ok: false, error: "github" } });
  });
});
