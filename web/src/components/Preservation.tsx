// Preservation record: what was done to every file, and a fixity check the reader can run.
//
// Adapted from digital-archive practice (Archivematica, PREMIS, BagIt): checksums taken when the
// official files were downloaded are checked again at build time, and every published data file has a
// SHA-256 that this panel re-computes in the browser. Numbers shown here are counts read from
// preservation.json; nothing is estimated.
import { useEffect, useState } from "react";
import { loadPreservation } from "../data";
import { num } from "../i18n";
import type { Lang, Preservation, PreservationEvent } from "../types";

const T = {
  title: { en: "Preservation record", es: "Registro de preservación" },
  lead: {
    en: "Like a digital archive, the atlas logs every check made on its files. Each official download is hashed again and compared with the checksum taken when it was fetched, and every map data file has its own SHA-256, so you can confirm that what you received is what was built.",
    es: "Como un archivo digital, el atlas registra cada verificación hecha sobre sus archivos. Cada descarga oficial se vuelve a resumir y se compara con la suma de verificación tomada al descargarla, y cada archivo de datos del mapa tiene su propio SHA-256: puede confirmar que lo que recibió es lo que se generó.",
  },
  loading: { en: "Loading the record…", es: "Cargando el registro…" },
  failed: { en: "The preservation record could not be loaded.", es: "No se pudo cargar el registro de preservación." },
  summary: {
    en: "{p} of {n} source files unchanged since download · {b} map data files · record made {d}",
    es: "{p} de {n} archivos fuente sin cambios desde la descarga · {b} archivos de datos del mapa · registro creado el {d}",
  },
  events: { en: "What was done, in order", es: "Lo que se hizo, en orden" },
  check: { en: "Check the map data in your browser", es: "Verificar los datos del mapa en su navegador" },
  checking: { en: "Checking…", es: "Verificando…" },
  checked: { en: "{m} of {n} files match their SHA-256.", es: "{m} de {n} archivos coinciden con su SHA-256." },
  noCrypto: {
    en: "This browser cannot compute SHA-256 here (it needs a secure https page).",
    es: "Este navegador no puede calcular el SHA-256 aquí (necesita una página https segura).",
  },
  file: { en: "File", es: "Archivo" },
  size: { en: "Size", es: "Tamaño" },
  result: { en: "In your browser", es: "En su navegador" },
  match: { en: "matches", es: "coincide" },
  differs: { en: "differs", es: "difiere" },
  unreachable: { en: "not loaded", es: "no cargado" },
  manifestNote: {
    en: "Standards: PREMIS 3 event types; a BagIt-style SHA-256 manifest (RFC 8493). Full record, including every source file:",
    es: "Normas: tipos de evento PREMIS 3; manifiesto SHA-256 al estilo BagIt (RFC 8493). Registro completo, con cada archivo fuente:",
  },
  ok: { en: "done", es: "hecho" },
  notOk: { en: "failed", es: "falló" },
} as const;

const TYPE: Record<string, { en: string; es: string }> = {
  "ingestion": { en: "Ingestion", es: "Ingesta" },
  "message digest calculation": { en: "Checksum", es: "Suma de verificación" },
  "fixity check": { en: "Fixity check", es: "Verificación de integridad" },
  "format identification": { en: "Format identification", es: "Identificación del formato" },
  "validation": { en: "Validation", es: "Validación" },
  "normalization": { en: "Normalization", es: "Normalización" },
  "information package creation": { en: "Package", es: "Paquete de información" },
};

/** Plain-language line per event, built from the record's own counts. */
function describe(e: PreservationEvent, r: Preservation, lang: Lang): string {
  const s = r.summary;
  const n = (v: number) => num(v, lang);
  const lines: Record<string, { en: string; es: string }> = {
    "ev-ingestion": { en: `${n(s.sources)} official files downloaded`, es: `${n(s.sources)} archivos oficiales descargados` },
    "ev-digest-sources": { en: "a SHA-256 noted for each at download", es: "un SHA-256 anotado para cada uno al descargarlo" },
    "ev-fixity": {
      en: `${n(s.fixity_pass)} of ${n(s.sources)} still match that checksum`,
      es: `${n(s.fixity_pass)} de ${n(s.sources)} siguen coincidiendo con esa suma`,
    },
    "ev-format": { en: "each file identified by its first bytes", es: "cada archivo identificado por sus primeros bytes" },
    "ev-validation-sources": {
      en: `${n(s.format_valid)} of ${n(s.sources)} are well-formed for their format`,
      es: `${n(s.format_valid)} de ${n(s.sources)} están bien formados según su formato`,
    },
    "ev-normalization": {
      en: `${n(s.sources_feeding_map)} of them turned into ${n(s.bundle_files)} map data files`,
      es: `${n(s.sources_feeding_map)} de ellos transformados en ${n(s.bundle_files)} archivos de datos del mapa`,
    },
    "ev-validation-bundle": {
      en: "map data checked: N/A is never a number, estimates are flagged, every place joins a known region",
      es: "datos verificados: N/D nunca es un número, las estimaciones están marcadas, cada lugar se une a una región conocida",
    },
    "ev-digest-bundle": { en: "a SHA-256 for each map data file (below)", es: "un SHA-256 para cada archivo de datos del mapa (abajo)" },
    "ev-package": { en: "this record", es: "este registro" },
  };
  return lines[e.id]?.[lang] ?? e.detail;
}

function when(d: PreservationEvent["date"]): string {
  if (!d) return "";
  if (typeof d === "string") return d.slice(0, 10);
  const a = d.from.slice(0, 10);
  const b = d.to.slice(0, 10);
  return a === b ? a : `${a} – ${b}`;
}

const kb = (bytes: number, lang: Lang) => `${num(bytes / 1024, lang, bytes < 10240 ? 1 : 0)} kB`;

async function sha256Hex(buf: ArrayBuffer): Promise<string> {
  const hash = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, "0")).join("");
}

type Result = "match" | "differs" | "unreachable";

export function PreservationRecord({ lang, active }: { lang: Lang; active: boolean }) {
  const [rec, setRec] = useState<Preservation | null>(null);
  const [error, setError] = useState(false);
  const [results, setResults] = useState<Record<string, Result>>({});
  const [running, setRunning] = useState(false);
  const canHash = typeof crypto !== "undefined" && !!crypto.subtle;

  useEffect(() => {
    if (!active || rec) return;
    let alive = true;
    loadPreservation().then((r) => { if (alive) setRec(r); }).catch(() => { if (alive) setError(true); });
    return () => { alive = false; };
  }, [active, rec]);

  if (error) return <p>{T.failed[lang]}</p>;
  if (!rec) return <p className="small">{T.loading[lang]}</p>;

  const s = rec.summary;
  const runCheck = async () => {
    setRunning(true);
    setResults({});
    for (const f of rec.bundle) {
      let res: Result;
      try {
        const r = await fetch(f.path, { cache: "no-store" });
        res = r.ok ? ((await sha256Hex(await r.arrayBuffer())) === f.sha256 ? "match" : "differs") : "unreachable";
      } catch {
        res = "unreachable";
      }
      setResults((prev) => ({ ...prev, [f.path]: res }));
    }
    setRunning(false);
  };
  const done = Object.values(results);
  const matched = done.filter((x) => x === "match").length;

  return (
    <div className="preservation">
      <p>{T.lead[lang]}</p>
      <p className="small">
        {T.summary[lang].replace("{p}", num(s.fixity_pass, lang)).replace("{n}", num(s.sources, lang))
          .replace("{b}", num(s.bundle_files, lang)).replace("{d}", rec.created.slice(0, 10))}
      </p>
      <h4>{T.events[lang]}</h4>
      <ol className="premis-events">
        {rec.events.map((e) => (
          <li key={e.id}>
            <span className={e.outcome === "success" ? "ev-ok" : "ev-fail"} aria-hidden="true">{e.outcome === "success" ? "✓" : "✗"}</span>
            <span className="visually-hidden">{e.outcome === "success" ? T.ok[lang] : T.notOk[lang]}: </span>
            <strong>{TYPE[e.type]?.[lang] ?? e.type}</strong> — {describe(e, rec, lang)}
            {when(e.date) && <span className="ev-date"> · {when(e.date)}</span>}
          </li>
        ))}
      </ol>
      {canHash
        ? <button type="button" className="fixity-btn" onClick={runCheck} disabled={running}>
            {running ? T.checking[lang] : T.check[lang]}
          </button>
        : <p className="small">{T.noCrypto[lang]}</p>}
      {done.length === rec.bundle.length && (
        <p className={matched === done.length ? "fixity-ok" : "fixity-bad"} role="status">
          {T.checked[lang].replace("{m}", num(matched, lang)).replace("{n}", num(done.length, lang))}
        </p>
      )}
      <div className="table-scroll">
        <table className="fixity">
          <thead>
            <tr><th scope="col">{T.file[lang]}</th><th scope="col">{T.size[lang]}</th><th scope="col">SHA-256</th><th scope="col">{T.result[lang]}</th></tr>
          </thead>
          <tbody>
            {rec.bundle.map((f) => {
              const r = results[f.path];
              return (
                <tr key={f.path}>
                  <th scope="row">{f.path.replace(/^data\//, "")}</th>
                  <td>{kb(f.bytes, lang)}</td>
                  <td><code title={f.sha256}>{f.sha256.slice(0, 12)}…</code></td>
                  <td className={r === "match" ? "fixity-ok" : r ? "fixity-bad" : ""}>
                    {r ? (r === "match" ? `✓ ${T.match[lang]}` : r === "differs" ? `✗ ${T.differs[lang]}` : T.unreachable[lang]) : ""}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="small">{T.manifestNote[lang]} <a href="data/preservation.json" target="_blank" rel="noreferrer">preservation.json</a></p>
    </div>
  );
}

export const PRESERVATION_TITLE = T.title;
