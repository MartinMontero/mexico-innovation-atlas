import { useEffect, useRef, useState } from "react";
import type { Lang } from "../types";

// "Send a suggestion" (owner decision O2): suggestions, contributions, corrections and requests become a public
// pull request on the atlas repository (POST /api/suggest). Cloudflare Turnstile guards it; its script loads only
// when this form opens. Without a site key (VITE_TURNSTILE_SITE_KEY) the form says the channel is not set up.
const SITE_KEY: string | null = (import.meta.env.VITE_TURNSTILE_SITE_KEY as string | undefined)?.trim() || null;
const TS_SRC = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit";

type Kind = "suggestion" | "contribution" | "correction" | "request";
const KINDS: Kind[] = ["suggestion", "contribution", "correction", "request"];

export const SUGGEST_TEXT = {
  intro: {
    es: "Envíe una sugerencia, una contribución, una corrección o una solicitud. Cada envío se publica como una propuesta (pull request) en el repositorio público del atlas, donde se revisa. Ninguna cifra entra al atlas sin una fuente primaria.",
    en: "Send a suggestion, a contribution, a correction or a request. Each submission is published as a proposal (pull request) in the atlas's public repository, where it is reviewed. No figure enters the atlas without a primary source.",
  },
  kind: { es: "Tipo", en: "Type" },
  kinds: {
    suggestion: { es: "Sugerencia", en: "Suggestion" }, contribution: { es: "Contribución", en: "Contribution" },
    correction: { es: "Corrección", en: "Correction" }, request: { es: "Solicitud", en: "Request" },
  },
  title: { es: "Título", en: "Title" },
  text: { es: "Descripción (mínimo 20 caracteres)", en: "Description (at least 20 characters)" },
  place: { es: "Lugar (opcional)", en: "Place (optional)" },
  source: { es: "Enlace a la fuente (opcional; para correcciones, la fuente primaria)", en: "Source link (optional; for corrections, the primary source)" },
  credit: { es: "Nombre para el crédito (opcional; será público)", en: "Name for credit (optional; it will be public)" },
  consent: {
    es: "Entiendo que mi envío, incluido el nombre si lo escribo, será público en GitHub. No incluyo datos personales de nadie.",
    en: "I understand that my submission, including the name if I give one, will be public on GitHub. I include no one's personal data.",
  },
  send: { es: "Enviar", en: "Send" },
  sending: { es: "Enviando…", en: "Sending…" },
  done: { es: "Gracias. Su envío quedó registrado como la propuesta", en: "Thank you. Your submission was filed as proposal" },
  notSetUp: { es: "El canal de sugerencias todavía no está configurado.", en: "The suggestion channel has not been set up yet." },
  errors: {
    rate_limited: { es: "Demasiados envíos seguidos. Intente de nuevo en un minuto.", en: "Too many submissions in a row. Try again in a minute." },
    daily_cap: { es: "Se alcanzó el límite de envíos de hoy. Intente mañana.", en: "Today's submission limit was reached. Try again tomorrow." },
    turnstile: { es: "No se pudo confirmar que es una persona. Vuelva a intentarlo.", en: "We could not confirm you are a person. Please try again." },
    github: { es: "El repositorio no respondió. Intente más tarde.", en: "The repository did not respond. Please try later." },
    invalid: { es: "Revise los campos: título de 5 a 120 caracteres, descripción de 20 a 5,000.", en: "Check the fields: title 5 to 120 characters, description 20 to 5,000." },
    off: { es: "El canal de sugerencias todavía no está configurado.", en: "The suggestion channel has not been set up yet." },
  },
} as const;

type TurnstileApi = { render: (el: HTMLElement, o: Record<string, unknown>) => string; reset: (id?: string) => void };
declare global { interface Window { turnstile?: TurnstileApi } }

function loadTurnstile(): Promise<TurnstileApi> {
  return new Promise((resolve, reject) => {
    if (window.turnstile) return resolve(window.turnstile);
    const s = document.createElement("script");
    s.src = TS_SRC; s.async = true;
    s.onload = () => (window.turnstile ? resolve(window.turnstile) : reject(new Error("turnstile")));
    s.onerror = () => reject(new Error("turnstile"));
    document.head.appendChild(s);
  });
}

export default function SuggestForm({ lang, active }: { lang: Lang; active: boolean }) {
  const T = SUGGEST_TEXT;
  const [kind, setKind] = useState<Kind>("suggestion");
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [place, setPlace] = useState("");
  const [source, setSource] = useState("");
  const [credit, setCredit] = useState("");
  const [website, setWebsite] = useState("");
  const [consent, setConsent] = useState(false);
  const [token, setToken] = useState("");
  const [state, setState] = useState<{ busy?: boolean; done?: { number: number; url: string }; error?: string }>({});
  const box = useRef<HTMLDivElement>(null);
  const widget = useRef<string | null>(null);

  useEffect(() => {
    if (!active || !SITE_KEY || !box.current || widget.current) return;
    let alive = true;
    loadTurnstile().then((ts) => {
      if (!alive || !box.current) return;
      widget.current = ts.render(box.current, {
        sitekey: SITE_KEY, language: lang, callback: (t: string) => setToken(t),
        "expired-callback": () => setToken(""), "error-callback": () => setToken(""),
      });
    }).catch(() => setState({ error: "turnstile" }));
    return () => { alive = false; };
  }, [active, lang]);

  if (!SITE_KEY) return <p>{T.notSetUp[lang]}</p>;
  if (state.done) {
    return <p role="status">{T.done[lang]}{" "}
      <a href={state.done.url} target="_blank" rel="noreferrer">#{state.done.number}</a>.</p>;
  }

  const valid = title.trim().length >= 5 && title.trim().length <= 120 && text.trim().length >= 20
    && text.trim().length <= 5000 && consent && !!token;

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!valid || state.busy) return;
    setState({ busy: true });
    try {
      const r = await fetch("/api/suggest", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ kind, title, text, place, source, credit, website, consent, token, lang }),
      });
      if (r.status === 404) return setState({ error: "off" });
      const b = (await r.json()) as { ok: boolean; number?: number; url?: string; error?: string };
      if (b.ok && b.number && b.url) return setState({ done: { number: b.number, url: b.url } });
      setState({ error: b.error ?? "github" });
    } catch {
      setState({ error: "github" });
    }
    setToken("");
    if (widget.current) window.turnstile?.reset(widget.current);
  };

  const errKey = (state.error && state.error in T.errors ? state.error : state.error ? "invalid" : null) as keyof typeof T.errors | null;
  return (
    <form className="suggest-form" onSubmit={submit}>
      <p className="small">{T.intro[lang]}</p>
      <label>{T.kind[lang]}
        <select value={kind} onChange={(e) => setKind(e.target.value as Kind)}>
          {KINDS.map((k) => <option key={k} value={k}>{T.kinds[k][lang]}</option>)}
        </select>
      </label>
      <label>{T.title[lang]}<input value={title} maxLength={120} required onChange={(e) => setTitle(e.target.value)} /></label>
      <label>{T.text[lang]}<textarea value={text} maxLength={5000} rows={6} required onChange={(e) => setText(e.target.value)} /></label>
      <label>{T.place[lang]}<input value={place} maxLength={120} onChange={(e) => setPlace(e.target.value)} /></label>
      <label>{T.source[lang]}<input type="url" value={source} maxLength={500} onChange={(e) => setSource(e.target.value)} /></label>
      <label>{T.credit[lang]}<input value={credit} maxLength={80} onChange={(e) => setCredit(e.target.value)} /></label>
      {/* Honeypot: hidden from people and assistive technology; bots that fill every field are dropped. */}
      <input className="suggest-hp" tabIndex={-1} autoComplete="off" aria-hidden="true" value={website}
        onChange={(e) => setWebsite(e.target.value)} name="website" />
      <label className="suggest-consent">
        <input type="checkbox" checked={consent} onChange={(e) => setConsent(e.target.checked)} /> {T.consent[lang]}
      </label>
      <div ref={box} />
      {errKey && <p role="alert" className="suggest-error">{T.errors[errKey][lang]}</p>}
      <button type="submit" disabled={!valid || !!state.busy}>{state.busy ? T.sending[lang] : T.send[lang]}</button>
    </form>
  );
}
