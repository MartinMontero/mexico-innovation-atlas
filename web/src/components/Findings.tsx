import { READ } from "../guide";
import { colon, num, period, t } from "../i18n";
import type { Finding, Lang } from "../types";
import { Icon } from "./GuideVisuals";

interface Props {
  findings: Finding[];
  lang: Lang;
  nCma: number;
  active: Finding | null;
  onPick: (f: Finding | null) => void;
}

// The full wording of each way in stays available as the step's tooltip.
const ways = (nCma: string) => [
  {
    en: "Switch between terrain, GDP per person, business density, research output and home internet. Lenses that are not verified yet are listed, with the reason.",
    es: "Cambie entre relieve, PIB por persona, densidad de negocios, producción científica e internet en el hogar. Las capas aún no verificadas aparecen en una lista, con la razón.",
  },
  {
    en: "Select a hex or a city to see every figure for that region, with its year and source. Estimates are marked ≈.",
    es: "Seleccione un hexágono o una ciudad para ver cada dato de la región, con su año y su fuente. Las estimaciones se marcan con ≈.",
  },
  {
    en: `Use the rankings table or the Region Explorer to compare the ${nCma} metropolises on any two measures.`,
    es: `Use la tabla de clasificaciones o el Explorador de regiones para comparar las ${nCma} metrópolis en dos medidas cualesquiera.`,
  },
];

const SOURCE_TOGGLE = { en: "Source & caveat", es: "Fuente y advertencia" };
const SHOW_ON_MAP = { en: "Show on map", es: "Ver en el mapa" };
const SHOWN = { en: "Shown on map", es: "Mostrado en el mapa" };

export function Findings({ findings, lang, nCma, active, onPick }: Props) {
  const long = ways(num(nCma, lang));
  return (
    <div className="findings">
      <h3 className="visually-hidden">{t("intro", lang)}</h3>
      <ol className="ways compact">
        {READ.steps.map((st, i) => (
          <li key={i} className="way" title={long[i]?.[lang]}>
            <span className="way-icon" aria-hidden="true"><Icon name={st.icon} /></span>
            <span><strong>{st[lang][0]}</strong> <span className="way-line">{st[lang][1]}</span></span>
          </li>
        ))}
      </ol>
      <h3>{t("findings", lang)}</h3>
      <div className="cards">
        {findings.map((f) => {
          const on = active?.id === f.id;
          return (
            <article key={f.id} className={`card${on ? " active" : ""}`}>
              <strong>{f.title[lang]}</strong>
              <span>{f.text[lang]}</span>
              <div className="card-actions">
                <button type="button" className="chip-btn" aria-pressed={on} onClick={() => onPick(on ? null : f)}>
                  {on ? SHOWN[lang] : SHOW_ON_MAP[lang]}
                </button>
                <details>
                  <summary>{SOURCE_TOGGLE[lang]}</summary>
                  <span className="small caveat">{f.caveat[lang]}</span>
                  <span className="small source">{t("source", lang)}{colon(lang)} {f.source} · {period(f.year, lang)}</span>
                </details>
              </div>
            </article>
          );
        })}
      </div>
    </div>
  );
}
