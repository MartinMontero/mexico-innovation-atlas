// "Ask the atlas" side panel. Words only: every figure in an answer comes from the Worker, which has
// checked it against the cited sources. Answer text is rendered as text nodes, never as HTML, and
// nothing typed or returned is stored (no localStorage, no analytics).
import { useEffect, useRef, useState } from "react";
import { ASK_MAX, ASK_OFF, ask, askBody, answerParts, followAction, sourceByN, type AskResult, type AskSource } from "../ask";
import type { Lang, LensId, Selection } from "../types";

const T = {
  title: { en: "Ask the atlas", es: "Pregunta al atlas" },
  placeholder: { en: "Ask about a place or a measure", es: "Pregunte por un lugar o una medida" },
  send: { en: "Ask", es: "Preguntar" },
  close: { en: "Close", es: "Cerrar" },
  thinking: { en: "Checking the sources…", es: "Verificando las fuentes…" },
  sources: { en: "Sources", es: "Fuentes" },
  showOnMap: { en: "Show on map", es: "Ver en el mapa" },
  source: { en: "Source", es: "Fuente" },
  opensNew: { en: "opens in a new tab", es: "se abre en una pestaña nueva" },
  suggested: { en: "Suggested questions", es: "Preguntas sugeridas" },
  scope: { en: "Answers use only the atlas's data, its method notes and approved policy documents. Every number is checked against its source.",
    es: "Las respuestas usan solo los datos del atlas, sus notas de método y documentos de política aprobados. Cada número se verifica contra su fuente." },
  no_match: { en: "The atlas has nothing on that. Try one of the suggested questions.", es: "El atlas no tiene nada sobre eso. Pruebe una de las preguntas sugeridas." },
  unchecked: { en: "Here is what the atlas has on this.", es: "Esto es lo que el atlas tiene sobre el tema." },
  allowance: { en: "Answers resume at 00:00 UTC. Matching sources:", es: "Las respuestas se reanudan a las 00:00 UTC. Fuentes relacionadas:" },
  busy: { en: "The service is busy. Matching sources:", es: "El servicio está ocupado. Fuentes relacionadas:" },
  error: { en: "Something went wrong. Please try again.", es: "Algo salió mal. Inténtelo de nuevo." },
  rate_limited: { en: "Too many questions, try again in a minute.", es: "Demasiadas preguntas; inténtelo de nuevo en un minuto." },
  off: { en: "Ask the atlas is not available here.", es: "Pregunta al atlas no está disponible aquí." },
  label: { "Atlas data": { en: "Atlas data", es: "Datos del atlas" }, "Atlas method": { en: "Atlas method", es: "Método del atlas" },
    "Policy document": { en: "Policy document", es: "Documento de política" } },
} as const;

const SUGGESTED = {
  en: ["What does this atlas measure?", "Why are some values N/A?", "Why is GDP shown by state only?", "Where does the innovation chain break here?"],
  es: ["¿Qué mide este atlas?", "¿Por qué algunos valores son N/D?", "¿Por qué el PIB solo se muestra por estado?", "¿Dónde se rompe aquí la cadena de innovación?"],
};

// Stays mounted once opened (hidden when closed) so the last answer survives a close on phones.
export function AskPanel({ lang, selection, lens, open, onSelect, onClose }: {
  lang: Lang; selection: Selection; lens: LensId; open: boolean; onSelect: (s: Selection) => void; onClose: () => void;
}) {
  const [q, setQ] = useState("");
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<AskResult | null>(null);
  const [off, setOff] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  // Drop answers that arrive after a newer question or after the panel closed.
  const seq = useRef(0);
  useEffect(() => () => { seq.current++; }, []);
  // Focus moves to the input on open. Esc closes from anywhere unless a modal dialog is showing.
  useEffect(() => {
    if (!open) return;
    input.current?.focus();
    const esc = (e: KeyboardEvent) => {
      if (e.key !== "Escape" || e.defaultPrevented || document.querySelector("dialog[open]")) return;
      onClose();
    };
    document.addEventListener("keydown", esc);
    return () => document.removeEventListener("keydown", esc);
  }, [open, onClose]);

  const submit = async (question: string) => {
    if (!question.trim() || busy) return;
    const mine = ++seq.current;
    setBusy(true); setRes(null); setOff(false);
    let out: AskResult | null = null;
    let isOff = false;
    try { out = await ask(askBody(question, lang, selection, lens)); }
    catch (e) { if (e instanceof Error && e.message === ASK_OFF) isOff = true; else out = { mode: "sources", reason: "error", sources: [] }; }
    if (mine !== seq.current) return;
    setRes(out); setOff(isOff); setBusy(false);
  };

  const follow = (s: AskSource) => {
    const a = followAction(s);
    if (a.kind === "map") onSelect(a.selection);
    else if (a.kind === "open") window.open(a.url, "_blank", "noopener,noreferrer");
  };

  const sourceItem = (s: AskSource) => (
    <li key={s.id}>
      <span className="ask-n">{s.n}</span> <span className="ask-label">{T.label[s.label][lang]}</span>{" "}
      {s.url ? <a href={s.url} target="_blank" rel="noopener noreferrer">{s.title}</a> : <span>{s.title}</span>}
      {s.vintage ? ` (${s.vintage})` : ""}
      {s.region && s.level && (
        <button type="button" className="ask-map" onClick={() => follow(s)}>{T.showOnMap[lang]}</button>
      )}
    </li>
  );

  const lists = res ? [res.mode === "answer" ? res.citations : [], res.sources] : [];

  return (
    <aside className="ask-panel" role="dialog" aria-modal="false" aria-labelledby="ask-title" hidden={!open}>
      <header>
        <h2 id="ask-title">{T.title[lang]}</h2>
        <button type="button" className="round-btn" onClick={onClose} aria-label={T.close[lang]}>×</button>
      </header>
      <p className="small">{T.scope[lang]}</p>
      <form onSubmit={(e) => { e.preventDefault(); void submit(q); }}>
        <input ref={input} type="text" value={q} maxLength={ASK_MAX} placeholder={T.placeholder[lang]} aria-label={T.placeholder[lang]}
               onChange={(e) => setQ(e.target.value)} />
        <button type="submit" disabled={busy || !q.trim()}>{T.send[lang]}</button>
      </form>
      <p className="small ask-count" aria-hidden="true">{q.length}/{ASK_MAX}</p>
      {!res && !busy && !off && (
        <ul className="ask-suggested" aria-label={T.suggested[lang]}>
          {SUGGESTED[lang].map((s) => <li key={s}><button type="button" onClick={() => { setQ(s); void submit(s); }}>{s}</button></li>)}
        </ul>
      )}
      <div aria-live="polite" aria-busy={busy}>
        {busy && <p>{T.thinking[lang]}</p>}
        {off && <p>{T.off[lang]}</p>}
        {res && (
          <>
            {res.mode === "answer"
              ? <p className="ask-answer">{answerParts(res.text).map((p, i) => {
                  if (p.kind === "text") return <span key={i}>{p.text}</span>;
                  const s = sourceByN(lists, p.n);
                  if (!s) return <span key={i}>[{p.n}]</span>;
                  const toMap = Boolean(s.region && s.level);
                  return (
                    <button key={i} type="button" className="ask-cite" onClick={() => follow(s)}
                            aria-label={`${T.source[lang]} ${p.n}: ${s.title}${toMap ? ` (${T.showOnMap[lang]})` : ` (${T.opensNew[lang]})`}`}>[{p.n}]</button>
                  );
                })}</p>
              : <p>{T[res.reason][lang]}</p>}
            {res.sources.length > 0 && <><h3>{T.sources[lang]}</h3><ol className="ask-sources">{res.sources.map(sourceItem)}</ol></>}
          </>
        )}
      </div>
    </aside>
  );
}
