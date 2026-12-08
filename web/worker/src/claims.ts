// Claim shapes the cards never state on their own: ranks, comparisons, ratios and changes over time (spec §4 rules 2 and
// 5; fix2 R2-I4, fix4 R4-1/R4-2, fix5 R5-1..R5-3). Classes are closed by word shape and stems, with short exclusion lists
// for common words of the same shape. No I/O.

// JavaScript's \b is ASCII-only even with the u flag ("élevé," has no \b after é), so word edges use Unicode lookarounds.
export const B0 = "(?<![\\p{L}\\p{N}])";
export const B1 = "(?![\\p{L}\\p{N}])";
export const W = (alt: string) => new RegExp(`${B0}(?:${alt})${B1}`, "iu");
const L = "\\p{L}*";   // the rest of a stem's word
const NUMBER_AHEAD = "[$€£≈−-]?\\s*\\d";

// ---- Ranks (R2-I4, R5-1) ----
// Any "-est" word of 6+ letters is a superlative, except these non-superlatives of the same shape.
const NOT_EST = "interest|forest|request|honest|modest|earnest|contest|protest|suggest|invest|harvest|manifest|digest|priest|" +
  "arrest|conquest|inquest|behest|everest|budapest|bucharest|southwest|northwest|southeast|northeast|midwest|attest|detest|" +
  "divest|infest|unrest|bequest|tempest|pretest|retest";
export const SUPERLATIVE = W(`(?!(?:${NOT_EST})${B1})\\p{L}{3,}est|` +
  "most|least|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|\\d+(?:st|nd|rd|th)|" +
  "last|top|leading|best|worst|ranks?|ranked|no\\.\\s*1|number one|número uno|" +
  "(?:el|la|los|las|lo)\\s+(?:más|menos)\\s+\\p{L}+|(?:el|la|los|las)\\s+(?:mejor|peor|mayor|menor)(?:es)?|" +
  // Spanish puts the noun between article and "más" ("el PIB más alto", "la ciudad más rica del país"): a bare
  // "más/menos <word>" with no "que" after it is read as a superlative ("más de 5" is a quantity, not a rank);
  // comparisons with "que" are judged as comparisons (GREATER/LESSER).
  "(?:más|menos)\\s+(?!(?:que|de|del)(?![\\p{L}]))\\p{L}+(?!\\s+que(?![\\p{L}]))|" +
  "\\p{L}{3,}ísim[oa]s?|a la cabeza|encabeza\\p{L}*|lidera\\p{L}*|líder(?:es)?|" +
  "primer[oa]?s?|segund[oa]s?|tercer[oa]?s?|cuart[oa]s?|quint[oa]s?|sext[oa]s?|séptim[oa]s?|octav[oa]s?|noven[oa]s?|" +
  "décim[oa]s?|\\d+(?:º|ª|o|a|er|vo|va)|últim[oa]s?|clasificad[oa]s?");
/** "79th percentile", "percentil 79": an ordinal that names a percentile value, not a rank (R5-6). */
export const PERCENTILE_ORDINAL = /^(\d+)(?:st|nd|rd|th|º|o)\s+(?:percentile|percentil)/iu;

// ---- Comparisons with a direction (R4-1, R5-2) ----
// "out-" verbs (outpace, outrank, out-earn ...) are one class: any "out" word except common nouns of the same shape.
const OUT_VERB = "out-\\p{L}+|out(?!come|put|side|look|line|reach|lier|standing|let|break|door|fit|sourc|law|rage|right|set|" +
  "skirt|post|patient|bound|cast|dated|going|spoken|ward|er|most|age|flow|ta|cry|landish)\\p{L}{3,}";
export const GREATER = W(`${OUT_VERB}|exceed${L}|surpass${L}|overtak${L}|overtook|overshadow${L}|overshoot${L}|domin${L}|` +
  `beat(?:s|ing)?|leads?|led|top(?:s|ped|ping)|dwarf${L}|eclips${L}|leapfrog${L}|edg(?:e|es|ed|ing)(?:\\s+out)?|` +
  `best(?:s|ed)|better(?:s|ed)?|trump${L}|preced${L}|superior to|(?:is|are|was|were)\\s+(?:well\\s+)?over|` +
  `tower${L}\\s+over|ahead of|above|higher|greater|larger|bigger|richer|stronger|faster|more[^.]{0,40}?than|` +
  `super(?:a|an|ó|aron|ando|aba|aban|ará|e|en|ad[oa]s?)|exced${L}|rebas${L}|aventaj${L}|sobrepas${L}|adelant${L}|` +
  `por (?:encima|delante) de|delante de|gana(?:n|ba|ndo)?|ganó|mejor que|mayor(?:es)? que|superior(?:es)?|` +
  "más(?!\\s+(?:baj[oa]s?|pequeñ[oa]s?|débil(?:es)?|lent[oa]s?|pobres?))[^.]{0,40}?que");
export const LESSER = W(`trail${L}|lag${L}|underperform${L}|short of|behind|below|lower|smaller|poorer|weaker|slower|worse|` +
  `inferior to|(?:less|fewer)[^.]{0,40}?than|inferior(?:es)?|por debajo|detrás de|rezag${L}|a la zaga|queda(?:n)? atrás|` +
  `peor que|menor(?:es)? que|menos[^.]{0,40}?que|` +
  "más\\s+(?:baj[oa]s?|pequeñ[oa]s?|débil(?:es)?|lent[oa]s?|pobres?)\\s+que");
/** Any other "<word>er than" is a comparison of unknown direction (R4-1); "other than", "rather than" are not. */
export const UNKNOWN_CMP = W("(?!(?:oth|rath|high|great|larg|bigg|rich|strong|fast|low|small|poor|weak|slow|few)er\\s)\\p{L}+er\\s+than");
export const RATIO = W("twice|double|half|doble|mitad|triple");
/** Words that put the compared item before the subject ("Compared with A, B is higher"): the subject-first direction rule
 *  cannot be applied, so a comparison with one of these fails (found in round-4 probing). */
export const COMPARE_FRAME = W(`compar${L}|relative to|versus|vs\\.?|unlike|against|whereas|while|frente a|` +
  "respecto (?:a|de)|en relación (?:a|con)|a diferencia de|mientras que|en tanto que|en cambio");
/** A negator turns a comparison around ("not higher", "no lower"): never checkable (R5-2). */
export const NEGATION = new RegExp(`${W("not|no|never|nunca|jamás|tampoco|ni").source}|n['’]t${B1}`, "iu");
/** Equality between two values (R5-2): fails when two cited entries supply values. */
export const EQUAL = W("on par|similar|comparable|close to|equal to|the same as|identical|roughly equal|a la par|" +
  "similares|comparables|parecid[oa]s?|cercan[oa]s? a|igual(?:es)? (?:a|que)|(?:el|la|lo|los|las)\\s+mism[oa]s?\\s+que");
// Shape-level comparatives (R5-2), judged only in a sentence whose values come from two different cited entries: any
// "-er" adjective (EN) or "more/less/plus/moins <word>" counts unless it is followed by its "than"/"que". Common "-er"
// words that are not comparatives, and any word a cited entry itself uses, are skipped.
const NOT_ER = "other|rather|number|under|after|over|never|ever|however|whether|either|neither|together|quarter|order|" +
  "member|partner|paper|water|border|center|register|minister|cluster|customer|manager|employer|owner|worker|researcher|" +
  "matter|letter|power|offer|consumer|provider|producer|leader|computer|cancer|summer|winter|september|october|november|" +
  "december|chapter|officer|transfer|master|corner|answer|founder|investor|lender|frontier|premier|per|" +
  "deliver|consider|cover|discover|gather|enter|encounter|remember|" +   // final review A1
  "layer|marker|filter|header|user";   // live test 2026-12-07: "the International patents layer"
export const ER_WORD = W(`(?!(?:${NOT_ER})${B1})\\p{L}{3,}er`);
export const MORE_WORD = W("(?:more|less|plus|moins)\\s+\\p{L}+");
/** Bare position words with no "of"/"de" after them ("Testville is ahead", "comes out on top", "va adelante"): a
 *  comparison whose other side is unstated (final review A1). */
export const BARE_LEAD = W("ahead(?!\\s+of)|in\\s+front(?!\\s+of)|on\\s+top(?!\\s+of)|en\\s+avance(?!\\s+sur)");
export const THAN_AFTER = /^[^.;]{0,60}?(?<![\p{L}])(?:than|que)(?![\p{L}])/iu;

// ---- Ratios: computed values (R3-C5, R4-2) ----
export const RATIO_VERB = W(`doubl${L}|tripl${L}|quadrupl${L}|halv${L}|\\p{L}*fold|\\d+-fold|duplic${L}|triplic${L}|` +
  `cuadruplic${L}|multiplic${L}\\s+por|multipli${L}\\s+by|a la mitad|veces (?:más|mayor|menor)`);

// ---- Changes over time (R4-2, R5-3): no card states one (cards show one period) ----
const TREND_WORDS = `grew|grow(?:s|ing|th)?\\s+to|is growing|rose|ris(?:e|es|en|ing)|fell|fall(?:s|en|ing)?|declin${L}|` +
  `increas${L}|decreas${L}|jump${L}|dropp${L}|drops?|climb${L}|surg${L}|soar${L}|plung${L}|shrank|shrunk|shrink${L}|` +
  `expand${L}\\s+to|contract${L}\\s+to|slip${L}|dip(?:s|ped|ping)?|tumbl${L}|tick${L}\\s+(?:up|down)|slump${L}|spik${L}|` +
  `balloon${L}|soften${L}|accelerat${L}|slow${L}|retreat${L}|improv${L}|weaken${L}|strengthen${L}|gain${L}|` +
  `record|new high|new low|all-time|peak${L}|trough|bounced back|rebound${L}|recover${L}|` +
  `aument${L}|crec(?:e|en|ió|ieron|iendo|imiento\\s+de)|cayó|cayeron|cae|caen|descend${L}|descenso|disminu${L}|baj(?:ó|aron)|` +
  `sub(?:ió|ieron|e|en|iendo)|repunt${L}|se\\s+dispar${L}|desplom${L}|retroced${L}|retroceso|se\\s+contrajo|se\\s+expandió|` +
  `mejor(?:ó|aron)|empeor${L}|recuper${L}|alcanz(?:ó|aron|ando)|máximo histórico|mínimo histórico|récord|` +
  `en aumento|en descenso|en alza|en baja|al alza|a la baja|en crecimiento`;
// A verb-like word followed within three words by to/by/from and a number ("edged up to $21", "has grown to ...").
const NOT_VERB = "between|when|then|seven|eleven|even|often|open|women|citizen|given|been|seen|ten|men|kitchen|garden|" +
  "green|screen|queen|teen|thing|nothing|something|anything|everything|during|ceiling|king|spring|string|bring";
const VERB_TO_NUMBER = `(?!(?:${NOT_VERB})${B1})(?:\\p{L}{2,}(?:ed|en|ing)|rose|risen|fell|fallen|grew|grown|went|sank|sunk|` +
  `slid|shrank|shrunk|hit|reached|came)(?=(?:\\s+[^\\s\\d$€≈]+){0,3}?\\s+(?:to|by|from)\\s+${NUMBER_AHEAD})`;
// ES: auxiliary + participle followed within three words by de/a/hasta/en and a number ("ha pasado a 21").
const ES_PARTICIPLE = `(?:ha|han|había|habían|se\\s+ha|se\\s+han)\\s+(?!sido${B1})\\p{L}{2,}(?:ado|ada|ados|adas|ido|ida|idos|idas)` +
  `(?=(?:\\s+[^\\s\\d$€≈]+){0,3}?\\s+(?:de|a|hasta|en|por)\\s+${NUMBER_AHEAD})`;
// "up/down" as a change: "up from", "down on the year", "was down", ", down sharply".
const UP_DOWN = "(?:up|down|higher|lower)(?=\\s+(?:from|on|over|year))|(?<=(?:is|was|are|were|went|came)\\s+)(?:up|down)|" +
  "(?<=(?:^|[,;(])\\s*)(?:up|down)";
// "from <number> to <number>", unless both are years (a period such as "from 2021 to 2025").
const FROM_TO = `from(?=\\s+(?!(?:19|20)\\d\\d\\s+to\\s+(?:19|20)\\d\\d(?!\\d))${NUMBER_AHEAD}[^.;]{0,30}?\\s+to\\s+${NUMBER_AHEAD})`;
export const TREND = W([TREND_WORDS, VERB_TO_NUMBER, ES_PARTICIPLE, UP_DOWN, FROM_TO].join("|"));
