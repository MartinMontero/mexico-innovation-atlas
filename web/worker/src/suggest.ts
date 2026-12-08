// "Send a suggestion" (owner decision O2, 2026-12-08): POST /api/suggest turns a form submission into a pull
// request on the public repository. The submission becomes public there; the form says so before sending.
// Nothing is logged here. The IP is used only as a one-way hash for the rate limit, never stored or sent.
// Abuse controls: Cloudflare Turnstile (required), a honeypot field, a per-client rate limit and a daily cap.

export type SuggestKind = "suggestion" | "contribution" | "correction" | "request";
export const KINDS: SuggestKind[] = ["suggestion", "contribution", "correction", "request"];
export const KIND_ES: Record<SuggestKind, string> = {
  suggestion: "Sugerencia", contribution: "Contribución", correction: "Corrección", request: "Solicitud",
};
export const LIMITS = { title: [5, 120], text: [20, 5000], place: 120, source: 500, credit: 80 } as const;
export const DAILY_PR_CAP = 40;

export interface Suggestion {
  kind: SuggestKind; title: string; text: string; place: string | null; source: string | null;
  credit: string | null; lang: "es" | "en";
}

export type Validated = { ok: true; s: Suggestion; token: string } | { ok: false; error: string };

const str = (v: unknown) => (typeof v === "string" ? v.replace(/\r\n?/g, "\n").trim() : "");
// Control characters other than newline and tab are dropped.
const clean = (v: string) => v.replace(/[\u0000-\u0008\u000B-\u001F\u007F]/g, "");

/** Pure validation of the JSON body. Never throws. */
export function validateSuggestion(body: unknown): Validated {
  if (!body || typeof body !== "object") return { ok: false, error: "body" };
  const b = body as Record<string, unknown>;
  if (str(b.website)) return { ok: false, error: "honeypot" };
  if (b.consent !== true) return { ok: false, error: "consent" };
  const kind = str(b.kind) as SuggestKind;
  if (!KINDS.includes(kind)) return { ok: false, error: "kind" };
  const lang = b.lang === "en" ? "en" : "es";
  const title = clean(str(b.title));
  const text = clean(str(b.text));
  if (title.length < LIMITS.title[0] || title.length > LIMITS.title[1] || title.includes("\n")) return { ok: false, error: "title" };
  if (text.length < LIMITS.text[0] || text.length > LIMITS.text[1]) return { ok: false, error: "text" };
  const place = clean(str(b.place)) || null;
  if (place && (place.length > LIMITS.place || place.includes("\n"))) return { ok: false, error: "place" };
  const credit = clean(str(b.credit)) || null;
  if (credit && (credit.length > LIMITS.credit || credit.includes("\n"))) return { ok: false, error: "credit" };
  let source = str(b.source) || null;
  if (source) {
    let u: URL | null = null;
    try { u = new URL(source); } catch { /* invalid */ }
    if (!u || (u.protocol !== "https:" && u.protocol !== "http:") || source.length > LIMITS.source) return { ok: false, error: "source" };
    source = u.href;
  }
  const token = str(b.token);
  if (!token || token.length > 4096) return { ok: false, error: "token" };
  return { ok: true, s: { kind, title, text, place, source, credit, lang }, token };
}

/** Neutralises GitHub mentions and references in submitted text, so a submission notifies no one. */
export function quiet(v: string): string {
  return v.replace(/@/g, "@​").replace(/#(\d)/g, "#​$1");
}

/** Quotes text as a Markdown block quote: submitted Markdown cannot break out of it or add headings. */
export function quote(v: string): string {
  return quiet(v).split("\n").map((l) => `> ${l}`).join("\n");
}

export function prTitle(s: Suggestion): string {
  return `${KIND_ES[s.kind]}: ${quiet(s.title)}`.slice(0, 200);
}

/** The file committed to the branch, and the PR description (both public). */
export function render(s: Suggestion, id: string, date: string): { path: string; file: string; body: string } {
  const lines = [
    `Tipo / Type: ${KIND_ES[s.kind]} (${s.kind})`,
    `Lugar / Place: ${s.place ? quiet(s.place) : "—"}`,
    `Fuente / Source: ${s.source ? `<${s.source}>` : "—"}`,
    `Crédito / Credit: ${s.credit ? quiet(s.credit) : "anónimo / anonymous"}`,
    `Idioma / Language: ${s.lang}`,
    `Recibido / Received: ${date} (UTC)`,
  ];
  const file = [`# ${KIND_ES[s.kind]}: ${quiet(s.title)}`, "", ...lines.map((l) => `- ${l}`), "", quote(s.text), ""].join("\n");
  const body = [
    "Enviado desde el formulario «Enviar una sugerencia» del atlas. / Sent from the atlas's suggestion form.",
    "",
    ...lines.map((l) => `- ${l}`),
    "",
    quote(s.text),
    "",
    "---",
    "Revisión: ninguna cifra entra al atlas desde aquí sin una fuente primaria registrada en `data/raw/` " +
      "(CLAUDE.md, regla 1). / Review: no figure enters the atlas from here without a primary source in `data/raw/`.",
  ].join("\n");
  return { path: `contributions/${date}-${id}.md`, file, body };
}

export interface SuggestDeps {
  repo: string; token: string; turnstileSecret: string;
  limit: () => Promise<boolean>;
  dayCount: () => Promise<number>; addDay: () => Promise<void>;
  fetch: typeof fetch; now: () => Date; randomId: () => string;
}

export type SuggestResult = { status: number; body: { ok: true; number: number; url: string } | { ok: false; error: string; codes?: string[] } };

const GH = "https://api.github.com";
const TS_CODES = new Set(["missing-input-secret", "invalid-input-secret", "missing-input-response", "invalid-input-response",
  "bad-request", "timeout-or-duplicate", "internal-error"]);

export async function handleSuggest(body: unknown, d: SuggestDeps): Promise<SuggestResult> {
  const fail = (status: number, error: string): SuggestResult => ({ status, body: { ok: false, error } });
  const v = validateSuggestion(body);
  if (!v.ok) return fail(v.error === "honeypot" ? 200 : 400, v.error);
  if (!(await d.limit())) return fail(429, "rate_limited");
  if ((await d.dayCount()) >= DAILY_PR_CAP) return fail(429, "daily_cap");
  const ts = await d.fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ secret: d.turnstileSecret, response: v.token }).toString(),
  });
  // siteverify answers 400 with a JSON body for a bad secret or token, so read the body whatever the status.
  const tv = (await ts.json().catch(() => ({}))) as { success?: boolean; "error-codes"?: string[] };
  if (!tv.success) {
    // Cloudflare's documented siteverify codes only (no secret or token in them), so a failure can be told apart:
    // a wrong Worker secret ("invalid-input-secret") from an expired or reused token.
    const codes = (tv["error-codes"] ?? [`http-${ts.status}`]).filter((c) => TS_CODES.has(c) || /^http-\d{3}$/.test(c));
    return { status: 403, body: { ok: false, error: "turnstile", codes } };
  }

  const headers = {
    Authorization: `Bearer ${d.token}`, Accept: "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
    "User-Agent": "mexico-innovation-atlas-suggestions", "Content-Type": "application/json",
  };
  const gh = async (method: string, path: string, payload?: unknown) => {
    const r = await d.fetch(`${GH}/repos/${d.repo}${path}`, { method, headers, body: payload ? JSON.stringify(payload) : undefined });
    if (!r.ok) throw new Error(`github ${method} ${path} ${r.status}`);
    return r.json() as Promise<Record<string, unknown>>;
  };
  const now = d.now();
  const date = now.toISOString().slice(0, 10);
  const id = d.randomId();
  const branch = `suggestion/${date}-${id}`;
  const { path, file, body: prBody } = render(v.s, id, date);
  try {
    const ref = await gh("GET", "/git/ref/heads/main");
    const sha = (ref.object as { sha: string }).sha;
    await gh("POST", "/git/refs", { ref: `refs/heads/${branch}`, sha });
    const bytes = new TextEncoder().encode(file);
    let bin = "";
    for (const b of bytes) bin += String.fromCharCode(b);
    await gh("PUT", `/contents/${path}`, { message: prTitle(v.s), content: btoa(bin), branch });
    const pr = await gh("POST", "/pulls", { title: prTitle(v.s), head: branch, base: "main", body: prBody, maintainer_can_modify: true });
    await d.addDay();
    return { status: 201, body: { ok: true, number: pr.number as number, url: pr.html_url as string } };
  } catch {
    return fail(502, "github");
  }
}
