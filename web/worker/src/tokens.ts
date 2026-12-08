// Structured fragments that are literal tokens, not quotable figures (fix1 C1, fix2 R2-I1/I7). They are blanked (same
// length) out of the text before number extraction and recorded as normalised keys; an answer's keys must appear in a
// cited entry. Separators are written as u00a0 (NO-BREAK SPACE) and u202f (NARROW NO-BREAK SPACE) escapes inside
// strings so they stay visible in review.

export const SEP = "[\\u00a0\\u202f ]";
const NUMP = `\\d{1,3}(?:[,\\u00a0\\u202f ]\\d{3}(?!\\d))+(?:[.,]\\d+)?|\\d+(?:[.,]\\d+)?`;
// Denominator unit classes (R3-U2): an answer's explicit class must match the entry's.
const UNIT_CLASS: Record<string, string> = {
  pop: "hab|habitantes?|inhabitants|people|persons|personas|residents|residentes|population|población|pop|capita|cápita",
  work: "workers|employees|employed|trabajador(?:es|as)|emplead[oa]s|ocupad[oa]s|personas\\s+ocupadas",
  active: "actives?|activ[oa]s|empresas\\s+activas",
  biz: "businesses|firms|companies|establishments|locations|employers|establecimientos|empresas|negocios|" +
    "unidades(?:\\s+económicas)?",
};
const UNITS = Object.values(UNIT_CLASS).join("|");
const classOf = (unit: string | undefined) => {
  const u = unit?.trim();
  if (!u) return "";
  return Object.keys(UNIT_CLASS).find((k) => new RegExp(`^(?:${UNIT_CLASS[k]})$`, "iu").test(u)) ?? "";
};

export const TABLE_ID = /(?<![\d-])\d{2}-\d{2}-\d{4}-\d{2}(?![\d-])/g;
const SECTION = /§\s?\d+(?:\.\d+)*/g;
const PERIOD = /(?<![\d-])(\d{4})(-(?:0[1-9]|1[0-2])(?:-(?:0[1-9]|[12]\d|3[01]))?)(?![\d-])/g;
const LEGEND = /\([^()]*(?:median|mediana)[^()]*\)/giu;
const MEDIAN = /(?:median|mediana)\s*(\d+)/iu;
// Quarters, optionally "YTD" / "acumulado (al)": Q3 and T3 (trimestre) are the same quarter; the year after them stays
// quotable. Keyed on quarter and year only (R3-U3): "YTD", "year to date", "through", "acumulado al" are plain words.
const QUARTER = /(?<![\p{L}\p{N}])[QT]([1-4])(?![\p{L}\p{N}])(?:\s+(\d{4})(?!\d))?/gu;
// Quarters in words (fix4 minor): "the third quarter of 2026", "3rd quarter of 2026", "tercer trimestre de 2026". The
// ordinal and "quarter" are blanked (they are not a rank or a number word); the year stays quotable.
const QWORD: Record<string, number> = { first: 1, "1st": 1, second: 2, "2nd": 2, third: 3, "3rd": 3, fourth: 4, "4th": 4,
  primer: 1, "1er": 1, segundo: 2, "2o": 2, "2º": 2, tercer: 3, "3er": 3, cuarto: 4, "4o": 4, "4º": 4 };
// "the first three quarters of 2026" / "los tres primeros trimestres de 2026" is year to date through that quarter.
const QCOUNT: Record<string, number> = { two: 2, three: 3, four: 4, dos: 2, tres: 3, cuatro: 4, "2": 2, "3": 3, "4": 4 };
const FIRST_QUARTERS = /(?<![\p{L}\p{N}])(?:first\s+(two|three|four|[234])\s+quarters|(dos|tres|cuatro|[234])\s+primeros\s+trimestres)(?:\s+(?:of|de))?(?:\s+(\d{4})(?!\d))?/giu;
// "per person", "per capita", "por habitante", "por persona" are a denominator of one person (R5-5); so are "per
// resident/inhabitant", "for every resident" and their ES forms (final review A2).
const PER_PERSON = /(?<![\p{L}])(?:per\s+(?:person|capita|cápita|head|resident|inhabitant)|for\s+every\s+(?:person|resident|inhabitant)|por\s+(?:habitante|persona|residente)|por\s+cada\s+(?:habitante|persona|residente))(?![\p{L}])/giu;
const QUARTER_WORDS = /(?<![\p{L}\p{N}])(first|1st|second|2nd|third|3rd|fourth|4th|primer|1er|segundo|2o|2º|tercer|3er|cuarto|4o|4º)\s+(?:quarter|trimestre)(?:\s+(?:of|de|del))?(?:\s+(\d{4})(?!\d))?/giu;
// "per 1,000", "por 1,000 hab.", "por 100 mil hab.", "per 100k", "/ 100k": a denominator only when the number is a power
// of ten or is followed by a unit word. "Por 2025", "for 2026" are years.
const DEN = new RegExp(`((?<![\\p{L}])(?:per|por(?:\\s+cada)?|for)\\s+|/\\s*)(${NUMP})(\\s?(?:[kM]|mil)(?![\\p{L}\\p{N}]))?` +
  `(?=(\\s+(?:${UNITS})(?![\\p{L}\\p{N}]))?)`, "giu");

export const blank = (s: string) => " ".repeat(s.length);
/** Lower-case, one kind of space, collapsed. */
export const norm = (s: string) => s.toLowerCase().replace(new RegExp(SEP, "g"), " ").replace(/\s+/g, " ").trim();

function denValue(num: string, suffix: string | undefined): number {
  let s = num.replace(new RegExp(SEP, "g"), "");
  s = /^\d{1,3}(,\d{3})+(\.\d+)?$/.test(s) ? s.replace(/,/g, "") : s.replace(",", ".");
  const k = suffix?.trim().toLowerCase();
  return Number(s) * (k === "k" || k === "mil" ? 1e3 : k === "m" ? 1e6 : 1);
}

export interface Masked { text: string; literals: Set<string>; }

export function mask(source: string): Masked {
  const literals = new Set<string>();
  let text = source.replace(/\u2011/g, "-");   // NON-BREAKING HYPHEN is a hyphen (same length)
  text = text.replace(LEGEND, (m) => {
    literals.add(`legend:${(m.match(/\d+/g) ?? []).join(",")}|${MEDIAN.exec(m)?.[1] ?? ""}`);
    return blank(m);
  });
  text = text.replace(TABLE_ID, (m) => { literals.add(`tid:${m}`); return blank(m); });
  text = text.replace(SECTION, (m) => { literals.add(`sec:${m.replace(/[§\s]/g, "")}`); return blank(m); });
  text = text.replace(QUARTER, (m, q: string, y: string | undefined) => { literals.add(`qtr:${q}:${y ?? ""}`); return blank(m.slice(0, 2)) + m.slice(2); });
  text = text.replace(FIRST_QUARTERS, (m, en: string | undefined, es: string | undefined, y: string | undefined) => {
    literals.add(`qtr:${QCOUNT[(en ?? es)!.toLowerCase()]}:${y ?? ""}`);
    return y ? blank(m.slice(0, m.length - 4)) + y : blank(m);
  });
  for (const _ of text.matchAll(PER_PERSON)) literals.add("den:1:pop");
  text = text.replace(QUARTER_WORDS, (m, w: string, y: string | undefined) => {
    literals.add(`qtr:${QWORD[w.toLowerCase()]}:${y ?? ""}`);
    return y ? blank(m.slice(0, m.length - 4)) + y : blank(m);
  });
  text = text.replace(PERIOD, (_m, y: string, rest: string) => { literals.add(`per:${y}${rest}`); return y + blank(rest); });
  text = text.replace(DEN, (m, prep: string, num: string, suf: string | undefined, unit: string | undefined) => {
    const v = denValue(num, suf);
    if (!unit && !/^10+$/.test(String(v))) return m;
    literals.add(`den:${v}:${classOf(unit)}`);
    return prep + blank(num) + blank(suf ?? "");
  });
  return { text, literals };
}
