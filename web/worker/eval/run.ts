// Runs eval/questions.json against a local Worker started with --var EVAL:true and writes qa/ask_eval_<model>.json.
// Not run by the build or the tests. A person then reads every answer and marks any wrong figure
// (the "reader" column in qa/ask_eval_2026-12.md). See eval/README.md.
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { langIndex, summarize } from "./sources";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..");
const BASE = process.env.ASK ?? "http://127.0.0.1:8787";
const MODEL = process.argv[2] ?? "unknown-model";
type Q = { q: string; lang: "en" | "es"; region: string | null; expect: "answer" | "sources" | "no_match" };
type Body = { mode?: string; reason?: string; text?: string; debug?: { best: number; draft?: string; failures?: { rule: number; detail: string }[] }; sources?: { id: string }[]; citations?: { id: string }[] };

async function main() {
  const qs = JSON.parse(readFileSync(join(ROOT, "web", "worker", "eval", "questions.json"), "utf-8")) as Q[];
  // Source languages come from the corpus the index was built from (README step 5, "language of the sources").
  const langs = langIndex(readFileSync(join(ROOT, "data", "processed", "chat", "corpus.jsonl"), "utf-8"));
  const out = join(ROOT, "qa", `ask_eval_${MODEL.replace(/[^a-z0-9.-]+/gi, "_")}.json`);
  mkdirSync(dirname(out), { recursive: true });
  // RESUME=1 keeps the rows an interrupted run saved and asks only the remaining questions.
  const rows: Record<string, unknown>[] = process.env.RESUME === "1" && existsSync(out) ? JSON.parse(readFileSync(out, "utf-8")) : [];
  const done = new Set(rows.map((r) => `${r.lang}|${r.q}`));
  for (const q of qs) {
    if (done.has(`${q.lang}|${q.q}`)) continue;
    const t0 = Date.now();
    let status = 0;
    let body: Body | null = null;
    let net = false;
    try {
      const r = await fetch(`${BASE}/api/ask`, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q.q, lang: q.lang, region: q.region, lens: null }) });
      status = r.status;
      // A non-JSON body (an HTML error page) or a 429 is recorded, not fatal.
      try { body = (await r.json()) as Body; } catch { body = null; }
    } catch { net = true; }
    const mode = body?.mode;
    const got = net ? "network_error"
      : status === 429 || (mode !== "answer" && mode !== "sources") ? `http_${status}`
      : mode === "answer" ? "answer" : (body?.reason ?? "unknown");
    const pass = q.expect === "sources" ? mode === "sources" : q.expect === got;
    const src = summarize(body?.sources, body?.citations, q.lang, langs);
    rows.push({ ...q, got, pass, best: body?.debug?.best ?? null, text: body?.text ?? null,
      draft: body?.debug?.draft ?? null, failures: body?.debug?.failures ?? null, sources: src.total,
      same_lang_sources: src.same_lang, source_ids: src.ids, ms: Date.now() - t0 });
    // Partial results survive an interrupted run; Windows can lock the file for a moment, so retry the write.
    for (let i = 0; ; i++) {
      try { writeFileSync(out, JSON.stringify(rows, null, 1)); break; }
      catch (e) { if (i >= 5) throw e; await new Promise((res) => setTimeout(res, 2000)); }
    }
    await new Promise((res) => setTimeout(res, 11000));   // stay under the 6-per-minute rate limit
  }
  console.log(`${rows.filter((r) => r.pass).length}/${rows.length} matched expectation -> ${out}`);
}

main().catch((e) => { console.error(String(e)); process.exit(1); });
