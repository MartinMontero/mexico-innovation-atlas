import { useState } from "react";
import { FEEDBACK_URL } from "../config";
import { layerReason, LENSES, num, t } from "../i18n";
import { computeStats, type Stats } from "../stats";
import type { Bundle, Lang } from "../types";
import { PRESERVATION_TITLE, PreservationRecord } from "./Preservation";
import SuggestForm from "./SuggestForm";


// Prose templates: every count comes from computeStats(bundle). The 5 km inset spacing and the
// 10%/20% high-growth thresholds are published definitions, not statistics.
const method = (s: Stats, lang: Lang): string[] => lang === "en" ? [
  `Every hexagon covers the same ground area: ${num(s.hexKm2, lang)} km² (${num(s.spacingKm, lang)} km across), drawn in an Albers equal-area projection fitted to Mexico, so the large northern states are not exaggerated. The Centro (Valle de México–Puebla–Toluca), Bajío, Monterrey–Saltillo and Guadalajara corridors also have a 5 km detail layer.`,
  `Each region measure is ranked as a percentile within its peer group (the ${num(s.nCma, lang)} metropolitan zones and municipal metropolises, or the ${num(s.nEr, lang)} states), so 50 is the median. Missing or confidential values are left out, never counted as zero.`,
  "Terrain comes from the 2020 North American Land Change Monitoring System (NALCMS) land cover for Mexico. Cities are placed on the hex nearest the centre of their metropolis (Metrópolis de México 2020, SEDATU, CONAPO and INEGI).",
] : [
  `Cada hexágono cubre la misma superficie: ${num(s.hexKm2, lang)} km² (${num(s.spacingKm, lang)} km de ancho), en una proyección cónica equivalente de Albers ajustada a México; así los grandes estados del norte no se ven exagerados. Los corredores Centro (Valle de México–Puebla–Toluca), Bajío, Monterrey–Saltillo y Guadalajara tienen además una capa de detalle de 5 km.`,
  `Cada medida se clasifica en percentil dentro de su grupo de comparación (las ${num(s.nCma, lang)} zonas metropolitanas y metrópolis municipales, o las ${num(s.nEr, lang)} entidades federativas); la mediana vale 50. Los valores faltantes o confidenciales se excluyen; nunca se cuentan como cero.`,
  "El relieve proviene de la cobertura del suelo 2020 del Sistema de Monitoreo del Cambio en la Cobertura de Suelo de América del Norte (NALCMS) para México. Las ciudades se ubican en el hexágono más cercano al centro de su metrópoli (Metrópolis de México 2020, SEDATU, CONAPO e INEGI).",
];

const caveats = (s: Stats, lang: Lang): string[] => lang === "en" ? [
  `INEGI publishes GDP by state only (PIBE ${s.gdpYear}, constant 2018 pesos). Metropolises show census gross value added (${s.censusYear}) instead, which is not GDP.`,
  `The ${num(s.nConurb, lang)} conurbations are mapped but not ranked against the metropolises.`,
  "Business counts are economic-census establishments, not firms. Cells INEGI keeps confidential are left out, never counted as zero.",
  "Metropolitan ratios divide by the 2020 Census population: CONAPO's municipal projections are not machine-readable for this atlas yet. State ratios use CONAPO projections.",
  "Federal and state research bodies and national institutes are headquartered mostly in Mexico City and state capitals; their output is reported as government totals rather than credited to one city.",
  "Large employers count DENUE establishments with 101 or more people, excluding education, health and public administration; DENUE reports employment in bands, not exact counts.",
  "High-growth firm definitions differ: Eurostat uses more than 10% a year, the OECD more than 20% a year.",
] : [
  `El INEGI publica el PIB solo por entidad federativa (PIBE ${s.gdpYear}, pesos constantes de 2018). Las metrópolis muestran en su lugar el valor agregado censal bruto (${s.censusYear}), que no es PIB.`,
  `Las ${num(s.nConurb, lang)} conurbaciones aparecen en el mapa pero no se clasifican junto a las metrópolis.`,
  "Los conteos de negocios son establecimientos de los Censos Económicos, no empresas. Las celdas que el INEGI mantiene confidenciales se excluyen; nunca se cuentan como cero.",
  "Las razones metropolitanas dividen entre la población del Censo 2020: las proyecciones municipales de CONAPO todavía no son legibles por máquina para este atlas. Las razones estatales usan las proyecciones de CONAPO.",
  "Los organismos de investigación federales y estatales y los institutos nacionales tienen su sede sobre todo en la Ciudad de México y en las capitales estatales; su producción se presenta como total gubernamental en lugar de atribuirse a una ciudad.",
  "Los grandes empleadores cuentan establecimientos del DENUE con 101 o más personas, sin educación, salud ni administración pública; el DENUE reporta el personal por estratos, no cifras exactas.",
  "Las definiciones de empresa de alto crecimiento difieren: más de 10 % al año para Eurostat, más de 20 % al año para la OCDE.",
];

const TEXT = {
  scienceTitle: { en: "How research output is counted", es: "Cómo se cuenta la producción de investigación" },
  scienceRule: {
    en: "Science counts distinct research works (2021–2025, OpenAlex) with at least one author at an institution located in the region. A paper co-written by two local institutions counts once.",
    es: "La ciencia cuenta publicaciones distintas (2021-2025, OpenAlex) con al menos un autor en una institución ubicada en la región. Un artículo escrito por dos instituciones locales cuenta una sola vez.",
  },
  govLine: {
    en: "{n} federal and state government bodies ({w} of their own works) are headquartered in capitals and work across their jurisdiction, so they are reported as government totals rather than credited to one city.",
    es: "{n} organismos gubernamentales federales y estatales ({w} publicaciones propias) tienen su sede en capitales y trabajan en todo su territorio; se presentan como total gubernamental en lugar de atribuirse a una ciudad.",
  },
  umbLine: {
    en: "{n} umbrella networks and multi-campus systems ({w} of their own works) whose members are mostly in other cities are not credited to their head office.",
    es: "{n} redes y sistemas multisede ({w} publicaciones propias) cuyos miembros están sobre todo en otras ciudades no se atribuyen a su sede.",
  },
  unlocLine: {
    en: "{n} institutions ({w} of their own works) are located only to a state or the country, so they cannot be placed in a city.",
    es: "{n} instituciones ({w} publicaciones propias) solo están localizadas a nivel estatal o nacional; no pueden ubicarse en una ciudad.",
  },
  capLine: {
    en: "In the largest regions only the {n} most active institutions are counted; the inspector shows the share of output this covers.",
    es: "En las regiones más grandes solo se cuentan las {n} instituciones más activas; el inspector indica la parte de la producción que cubren.",
  },
  largestGov: { en: "Largest government bodies reported as totals", es: "Principales organismos gubernamentales presentados como total" },
  ownWorksNote: {
    en: "Excluded totals count each body's own works; they overlap with city counts through co-authorship.",
    es: "Los totales excluidos cuentan las publicaciones propias de cada organismo; se traslapan con los conteos de las ciudades por coautoría.",
  },
  hiddenTitle: { en: "Not shown yet, and why", es: "Aún no se muestra, y por qué" },
  methodTitle: { en: "Method", es: "Método" },
  caveatTitle: { en: "Read with care", es: "Leer con cuidado" },
  vintageTitle: { en: "Data and vintages", es: "Datos y ediciones" },
  feedbackTitle: { en: "Send a suggestion", es: "Enviar una sugerencia" },
  feedbackNone: { en: "The suggestion channel has not been set up yet.", es: "El canal de sugerencias todavía no está configurado." },
  feedbackLink: { en: "Send a suggestion or report a mistake", es: "Enviar una sugerencia o reportar un error" },
  built: { en: "Built", es: "Generado el" },
  aboutTitle: { en: "About", es: "Acerca de" },
  about: {
    en: "This atlas shows, region by region, where Mexico turns science into companies, and where that chain breaks. It uses public data only.",
    es: "Este atlas muestra, región por región, dónde México convierte la ciencia en empresas y dónde se rompe esa cadena. Solo usa datos públicos.",
  },
};

/** Every method note, caveat, science-counting rule, hidden layer, vintage and the feedback link,
 *  as expandable sections (progressive disclosure) for the Field guide's "Limits & sources" tab. */
export function Reference({ bundle, lang }: { bundle: Bundle; lang: Lang }) {
  const stats = computeStats(bundle);
  const hidden = Object.entries(bundle.layers).filter(([, l]) => !l.display);
  const lensName = (id: string) => LENSES.find((l) => l.id === id)?.[lang] ?? id.replace(/_/g, " ");
  const inputs = bundle.provenance.inputs.filter((i) => i.table_id || i.source);
  const [preservationOpen, setPreservationOpen] = useState(false);
  const [feedbackOpen, setFeedbackOpen] = useState(false);

  return (
    <>
      <details open>
        <summary>{TEXT.caveatTitle[lang]}</summary>
        <ul>{caveats(stats, lang).map((c, i) => <li key={i}>{c}</li>)}</ul>
      </details>
      <details>
        <summary>{TEXT.hiddenTitle[lang]}</summary>
        <ul>
          {hidden.map(([id, l]) => (
            <li key={id}><strong>{lensName(id)}</strong> — {layerReason(id, l.reason, lang)}</li>
          ))}
        </ul>
      </details>
      <details>
        <summary>{TEXT.methodTitle[lang]}</summary>
        {method(stats, lang).map((p, i) => <p key={i}>{p}</p>)}
      </details>
      <details>
        <summary>{TEXT.scienceTitle[lang]}</summary>
        <p>{TEXT.scienceRule[lang]}</p>
        <ul>
          <li>{TEXT.govLine[lang].replace("{n}", num(bundle.science.government.records, lang))
            .replace("{w}", num(bundle.science.government.own_works_2021_2025, lang))}</li>
          <li>{TEXT.umbLine[lang].replace("{n}", num(bundle.science.umbrellas.records, lang))
            .replace("{w}", num(bundle.science.umbrellas.own_works_2021_2025, lang))}</li>
          <li>{TEXT.unlocLine[lang].replace("{n}", num(bundle.science.unlocated.records, lang))
            .replace("{w}", num(bundle.science.unlocated.own_works_2021_2025, lang))}</li>
          <li>{TEXT.capLine[lang].replace("{n}", num(bundle.science.top_n_cap, lang))}</li>
        </ul>
        <details>
          <summary>{TEXT.largestGov[lang]}</summary>
          <ul className="small">
            {bundle.science.government.top.map((r) => (
              <li key={r.name}>{r.name}: {num(r.own_works_2021_2025, lang)}</li>
            ))}
          </ul>
        </details>
        <p className="small">{TEXT.ownWorksNote[lang]}</p>
      </details>
      <details>
        <summary>{TEXT.vintageTitle[lang]}</summary>
        <div className="table-scroll">
          <table className="vintages">
            <tbody>
              {inputs.map((i) => (
                <tr key={i.path}>
                  <th scope="row">{i.table_id ?? i.path.split("/").pop()}</th>
                  <td>{i.source}</td>
                  <td>{i.data_year ?? ""}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="small">{TEXT.built[lang]} {bundle.provenance.built_at}</p>
      </details>
      <details onToggle={(e) => setPreservationOpen(e.currentTarget.open)}>
        <summary>{PRESERVATION_TITLE[lang]}</summary>
        <PreservationRecord lang={lang} active={preservationOpen} />
      </details>
      <details>
        <summary>{TEXT.aboutTitle[lang]}</summary>
        <p>{TEXT.about[lang]}</p>
        <p className="disclaimer">{t("disclaimer", lang)}</p>
      </details>
      <details onToggle={(e) => setFeedbackOpen(e.currentTarget.open)}>
        <summary>{TEXT.feedbackTitle[lang]}</summary>
        {FEEDBACK_URL
          ? <p><a href={`${FEEDBACK_URL}?lang=${lang}`} target="_blank" rel="noreferrer">{TEXT.feedbackLink[lang]}</a></p>
          : <SuggestForm lang={lang} active={feedbackOpen} />}
      </details>
    </>
  );
}
