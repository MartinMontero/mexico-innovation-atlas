// Words for the About card and the Field guide (ES/EN). No statistic is written here: every count
// shown next to these words is computed from the bundle in FieldGuide.tsx / AboutCard.tsx.
// Guidance under "On the ground" and "Questions to ask" is editorial, not data, and is labelled so.

import type { Lang } from "./types";

type T = Record<Lang, string>;

export const ABOUT = {
  title: { es: "Sobre este atlas", en: "About this atlas" } as T,
  lead: {
    es: "México forma talento y produce investigación, pero le cuesta convertir sus descubrimientos en empresas propias y empleos bien pagados. Este atlas gratuito muestra, ciudad por ciudad, dónde esa cadena se sostiene y dónde se rompe.",
    en: "Mexico trains talent and produces research, yet struggles to turn its discoveries into homegrown companies and well-paid jobs. This free atlas shows, city by city, where that chain holds and where it breaks.",
  } as T,
  stagesLabel: { es: "Cuatro etapas, de la idea a la empresa", en: "Four stages from idea to company" } as T,
  // Shown in full under the lead: the four stages (with the flow diagram after it), then the rest.
  stages: {
    es: "Hojas de cálculo oficiales se vuelven un mapa de juego de estrategia con casillas hexagonales que deja de lado los promedios estatales y sigue cuatro etapas, lugar por lugar: el descubrimiento en el laboratorio, las patentes, los nuevos negocios y la inversión para crecer.",
    en: "Official spreadsheets become a strategy-game map of honeycomb tiles that skips state averages and follows four stages, place by place: lab discovery, patents, startups and investment to scale up.",
  } as T,
  more: [
    {
      es: "Cada región recibe puntajes de estilo juego para riqueza e investigación, y se marcan sus principales universidades. Una alarma para inventos vendidos al extranjero está diseñada, pero ninguna fuente mexicana permite probarla todavía: no hay datos públicos de quién es dueño de las patentes por lugar.",
      en: "Each region gets game-style scores for wealth and research, with its leading universities marked. An alarm for inventions sold abroad is designed, but no Mexican source can test it yet: there is no public record of who owns patents by place.",
    },
    {
      es: "Úsalo para ver dónde prospera tu economía local, dónde deja escapar oportunidades y dónde un apoyo, como los estímulos fiscales a la investigación, haría más bien.",
      en: "Use it to see where your local economy is thriving, where it is leaking opportunity, and where support such as research tax incentives could do the most good.",
    },
  ] as T[],
  readMore: { es: "Leer más", en: "Read more" } as T,
  readLess: { es: "Mostrar menos", en: "Show less" } as T,
  example: {
    es: "Ejemplo: una ciudad fuerte en ciencia que pierde sus patentes en el extranjero",
    en: "Example: a city strong in science that loses its patents abroad",
  } as T,
  openGuide: { es: "Abrir la guía de campo", en: "Open the field guide" } as T,
  start: { es: "Para empezar: selecciona un hexágono, una ciudad o una Maravilla en el mapa.", en: "Start: select a hex, a city or a Wonder on the map." } as T,
};

export const STAGES4 = [
  { id: "science", icon: "lab", es: "Labs", en: "Labs", long: { es: "Ciencia: descubrimientos en laboratorios", en: "Science: discoveries in labs" } },
  { id: "patents", icon: "shield", es: "Patentes", en: "Patents", long: { es: "Patentes y PI: proteger los inventos", en: "Patents & IP: protecting inventions" } },
  { id: "startups", icon: "rocket", es: "Negocios nuevos", en: "Startups", long: { es: "Emprendimiento: lanzar empresas", en: "Startups: launching companies" } },
  { id: "scaleup", icon: "growth", es: "Escalar", en: "Scale-up", long: { es: "Escalamiento y capital: hacer crecer las empresas", en: "Scale-up & capital: helping firms grow" } },
] as const;

export type GuideTab = "chain" | "reach" | "yields" | "read" | "limits";

export const GUIDE = {
  title: { es: "Guía de campo", en: "Field guide" } as T,
  subtitle: {
    es: "Tres modelos, una pregunta: ¿dónde se convierten en empresas las ideas mexicanas y dónde se atoran?",
    en: "Three models, one question: where do Mexican ideas become companies, and where do they stall?",
  } as T,
  tabs: {
    chain: { es: "1 · La cadena", en: "1 · The chain" },
    reach: { es: "2 · Base y alcance", en: "2 · Base & reach" },
    yields: { es: "3 · Rendimientos", en: "3 · City yields" },
    read: { es: "Leer el mapa", en: "Read the map" },
    limits: { es: "Límites y fuentes", en: "Limits & sources" },
  } as Record<GuideTab, T>,
  live: { es: "En servicio", en: "Live now" } as T,
  pending: { es: "Pendiente", en: "Pending" } as T,
  editorial: { es: "Orientación, no datos", en: "Guidance, not data" } as T,
  onGround: { es: "En el terreno", en: "On the ground" } as T,
  ask: { es: "Preguntas para hacer", en: "Questions to ask" } as T,
  rule: { es: "Regla", en: "Rule" } as T,
  regionsNow: { es: "Regiones con este resultado hoy", en: "Regions with this result today" } as T,
  illustrative: { es: "Forma ilustrativa, no datos de una región", en: "Illustrative shape, not a region's data" } as T,
  showOnMap: { es: "Usarlo en el mapa", en: "Use it on the map" } as T,
  whyPending: { es: "Por qué aún no puede activarse", en: "Why it cannot fire yet" } as T,
};

export const CHAIN = {
  question: {
    es: "¿Dónde se atora una idea en su camino del laboratorio a una empresa que crece?",
    en: "Where does an idea stall on its way from a lab to a growing company?",
  } as T,
  how: {
    es: "Cada etapa recibe un puntaje de 0 a 100: su lugar entre sus pares (las metrópolis o los estados). 50 es la mitad.",
    en: "Each stage gets a 0–100 score: its place among peers (the metropolises, or the states). 50 is the middle.",
  } as T,
  strong: { es: "Fuerte: más de 60", en: "Strong: above 60" } as T,
  break: { es: "Ruptura: una caída de 20 o más después de una etapa por encima de 50", en: "Break: a drop of 20 or more after a stage above 50" } as T,
  status: {
    es: "Un diagnóstico necesita las cuatro etapas. {live} tienen puntaje hoy; {pending} esperan datos bloqueados, así que ninguna región tiene diagnóstico todavía.",
    en: "A diagnosis needs all four stages. {live} are scored now; {pending} wait on blocked data, so no region has a diagnosis yet.",
  } as T,
  // Audit 4 M3: every stage is scored for states, but metros have no Patents value.
  statusStates: {
    es: "Las cuatro etapas tienen puntaje para los estados, así que cada estado tiene un diagnóstico. Las metrópolis no tienen valor de Patentes (el IMPI publica por estado, no por municipio), así que su diagnóstico no se puede calcular.",
    en: "All four stages are scored for states, so each state has a diagnosis. Metropolises have no Patents value (IMPI publishes by state, not by municipality), so their diagnosis is not computable.",
  } as T,
  // Shown instead of `status` once every stage is scored (audit M8).
  statusLive: {
    es: "Las cuatro etapas tienen puntaje, así que cada metrópoli tiene un diagnóstico.",
    en: "All four stages are scored, so each metropolis has a diagnosis.",
  } as T,
  leakNotAssessable: {
    es: "No se puede evaluar con los datos del atlas: ninguna fuente pública mexicana muestra quién es dueño de las patentes por lugar ni sus ventas al extranjero. Ninguna región recibe este diagnóstico.",
    en: "Cannot be assessed with the data the atlas has: no public Mexican source shows who owns patents by place or their sales abroad. No region is given this diagnosis.",
  } as T,
  scored: { es: "{n} de {total} metrópolis con puntaje", en: "{n} of {total} metropolises scored" } as T,
  stageWhat: {
    science: { es: "Trabajos de investigación distintos por persona (OpenAlex, 2021–2025), la parte en el 10 % más citado del mundo, investigadores del SNII y financiamiento de proyectos de SECIHTI.", en: "Distinct research works per person (OpenAlex, 2021–2025), the share in the world's top 10% most cited, SNII researchers and SECIHTI project funding." },
    patents: { es: "Solicitudes de patente por persona y por año (IMPI).", en: "Patent applications per person each year (IMPI)." },
    startups: { es: "Unidades económicas intensivas en conocimiento por cada 1,000 habitantes (Censos Económicos 2024), y la tasa de nacimiento de negocios.", en: "Knowledge-intensive economic units per 1,000 people (Economic Census 2024), and the rate at which businesses are born." },
    scaleup: { es: "Establecimientos con 101 o más personas por cada 10,000 habitantes, sin escuelas, hospitales ni gobierno (DENUE; una medida de tamaño: el capital de riesgo no se publica por ciudad).", en: "Establishments with 101 or more people per 10,000 people, leaving out schools, hospitals and government (DENUE; a size measure: city-level venture capital is not published)." },
  } as Record<string, T>,
  diagnoses: [
    {
      id: "Chain works", shape: [75, 72, 70, 68],
      rule: { es: "Todas las etapas por encima de 60.", en: "Every stage above 60." },
      ground: { es: "Laboratorios, patentes, negocios nuevos y grandes empleadores están por encima de la mitad nacional.", en: "Labs, patents, new firms and large employers all run above the national middle." },
      ask: { es: "¿Qué etapa está más cerca de caer por debajo de 60? ¿Qué retiene aquí al talento y al capital?", en: "Which stage is closest to slipping under 60? What keeps talent and capital here?" },
    },
    {
      id: "Science ahead of startups", shape: [78, 45, 40, 38],
      rule: { es: "Una ruptura de Ciencia a Patentes, o de Patentes a Emprendimiento.", en: "A break from Science to Patents, or from Patents to Startups." },
      ground: { es: "Mucha investigación pero pocas empresas nuevas: los descubrimientos se quedan en las revistas.", en: "Strong research output but few new firms: discoveries stay in journals." },
      ask: { es: "¿Quién ayuda a los investigadores a patentar, licenciar o crear una empresa? ¿Hay capital semilla y mentoría locales?", en: "Who helps researchers file, license or spin out? Is there local pre-seed money and mentoring?" },
    },
    {
      id: "Patents leaking abroad", shape: [70, 72, 45, 40], leak: true,
      rule: { es: "Intensidad de patentes por encima de 60 mientras menos de 40 % de la PI sigue siendo de dueños mexicanos.", en: "Patent intensity above 60 while less than 40% of the IP stays owned in Mexico." },
      ground: { es: "Los inventos se patentan aquí pero terminan en manos de otros, vendidos o cedidos a empresas extranjeras antes de volverse empresas locales.", en: "Inventions are patented here but end up owned elsewhere, sold or assigned to foreign firms before they become local companies." },
      ask: { es: "¿Quién compra la PI de la región? ¿Podría retenerla una empresa ancla local, un fondo de patentes o un programa de retención?", en: "Who buys the region's IP? Could a local anchor firm, patent pool or retention programme keep it?" },
    },
    {
      id: "Startups ahead of scaleups", shape: [55, 52, 72, 42],
      rule: { es: "Una ruptura de Emprendimiento a Escalamiento.", en: "A break from Startups to Scale-up." },
      ground: { es: "Muchas empresas jóvenes y pocas que crecen: se estancan, se venden pronto o se mudan.", en: "Plenty of young firms, few that grow large: they stall, sell early or move." },
      ask: { es: "¿Hay capital de crecimiento local? ¿Hay primeros clientes, incluidas las compras públicas?", en: "Is growth capital available locally? Are there first customers, including public procurement?" },
    },
    {
      id: "Growth ahead of research", shape: [35, 45, 55, 62],
      rule: { es: "Escalamiento al menos 20 por encima de Ciencia, con Ciencia en 50 o menos.", en: "Scale-up at least 20 above Science, with Science at 50 or below." },
      ground: { es: "Las empresas crecen, pero la base de investigación local es delgada: ideas y talento vienen de fuera.", en: "Firms grow, but the local research base is thin: ideas and talent come from elsewhere." },
      ask: { es: "¿Podrían las empresas locales asociarse con tecnológicos y universidades, aquí o en otras regiones?", en: "Could local firms partner with technological institutes and universities, here or in other regions?" },
    },
    {
      id: "Low across stages / No clear break", shape: [42, 40, 44, 41],
      rule: { es: "Ninguna etapa fuerte y ninguna ruptura clara.", en: "No stage strong and no clear break." },
      ground: { es: "Ninguna etapa destaca; la cadena es débil en todo su largo, no rota en un punto.", en: "No stage stands out; the chain is weak throughout rather than broken at one point." },
      ask: { es: "¿Qué etapa, si mejorara, levantaría más a las demás?", en: "Which single stage would lift the others most if it improved?" },
    },
  ],
};

export const REACH = {
  question: {
    es: "¿El apoyo federal llega a los lugares que ya tienen una base local fuerte?",
    en: "Does federal support reach the places that already have a strong local base?",
  } as T,
  base: { es: "Base: el promedio de Ciencia, Patentes y Emprendimiento", en: "Base: the average of Science, Patents and Startups" } as T,
  reachDef: {
    es: "Alcance: compromisos federales de innovación por persona, como puntaje de 0 a 100. No existe un registro público geocodificado de beneficiarios de programas federales de innovación, así que hoy no se puede calcular.",
    en: "Reach: federal innovation commitments per person, as a 0–100 score. There is no public geocoded register of federal innovation programme recipients, so it cannot be computed today.",
  } as T,
  status: {
    es: "Aún no se muestra ({reason}).",
    en: "Not shown yet ({reason}).",
  } as T,
  categories: [
    { id: "Strong base, strong reach", rule: { es: "Base y alcance por encima de 60.", en: "Base and reach both above 60." }, ground: { es: "La fuerza local y el apoyo federal se alinean.", en: "Local strength and federal support line up." }, ask: { es: "¿El apoyo llega a la siguiente generación de empresas y no solo a las establecidas?", en: "Is the support reaching the next generation of firms, not only established ones?" } },
    { id: "Base ahead of reach", rule: { es: "Base al menos 25 por encima del alcance.", en: "Base at least 25 above reach." }, ground: { es: "Una base local fuerte a la que los programas federales aún no llegan.", en: "A strong local base that federal programmes have not yet reached." }, ask: { es: "¿Los fundadores locales conocen estos programas? ¿Quién podría ayudarles a solicitarlos?", en: "Do local founders know these programmes? Who could help them apply?" } },
    { id: "Reach ahead of base", rule: { es: "Alcance al menos 25 por encima de la base, con al menos 3 proyectos activos.", en: "Reach at least 25 above base, with at least 3 active projects." }, ground: { es: "El dinero federal llega más rápido que la capacidad local para usarlo.", en: "Federal money arrives faster than local capacity to use it." }, ask: { es: "¿Qué capacidad local (talento, laboratorios, mentores) haría que este apoyo eche raíz?", en: "What local capacity (talent, labs, mentors) would let this support stick?" } },
    { id: "Small base", rule: { es: "Base por debajo de 40.", en: "Base below 40." }, ground: { es: "Todavía hay poca investigación o emprendimiento sobre el cual construir.", en: "Little research or startup activity to build on yet." }, ask: { es: "¿Cuál es la fortaleza distintiva de la región para empezar?", en: "What is the region's one distinctive strength to start from?" } },
    { id: "In line", rule: { es: "Ninguno de los anteriores.", en: "None of the above." }, ground: { es: "El apoyo corresponde más o menos a la base local.", en: "Support roughly matches the local base." }, ask: { es: "¿Qué palanca movería ambas cosas juntas?", en: "Which lever would move both together?" } },
  ],
};

export const YIELDS = {
  question: {
    es: "¿Qué aporta hoy cada ciudad, en cuatro rendimientos de estilo juego?",
    en: "What does each city bring to the table today, in four game-style yields?",
  } as T,
  names: {
    gold: { es: "Oro", en: "Gold" },
    science: { es: "Ciencia", en: "Science" },
    industry: { es: "Industria", en: "Industry" },
    growth: { es: "Crecimiento", en: "Growth" },
  } as Record<string, T>,
  rule: {
    es: "Un rendimiento nunca es un número inventado: ≈ marca una estimación, N/D significa que la fuente no publica nada para ese lugar, y No disponible que la fuente está bloqueada.",
    en: "A yield is never shown as a made-up number: ≈ marks an estimate, N/A means the source publishes nothing for that place, and Not available means the source is blocked.",
  } as T,
  extra: {
    es: "Los rombos morados son las Maravillas universitarias (las 25 universidades más citadas). En la vista 4X, cada ciudad muestra sus rendimientos en un estandarte.",
    en: "Purple diamonds are University Wonders (the 25 most-cited universities). In the 4X view, each city shows its yields on a banner.",
  } as T,
  open4x: { es: "Abrir la vista 4X", en: "Open the 4X view" } as T,
  cities: { es: "ciudades", en: "cities" } as T,
};

export const READ = {
  hex: { es: "Cada hexágono cubre la misma superficie: {km} km² ({w} km de ancho). Los estados grandes del norte no se exageran.", en: "Every hexagon covers the same ground: {km} km² ({w} km across). Big northern states are not exaggerated." } as T,
  percentile: { es: "Los puntajes son lugares entre pares, de 0 a 100. 50 es la mitad, no una calificación aprobatoria.", en: "Scores are ranks among peers, 0 to 100. 50 is the middle, not a pass mark." } as T,
  est: { es: "≈ una estimación, nunca se clasifica", en: "≈ an estimate, never ranked" } as T,
  na: { es: "N/D nada publicado para este lugar, nunca un cero", en: "N/A nothing published for this place, never a zero" } as T,
  blocked: { es: "No disponible la fuente está bloqueada; se indica la razón", en: "Not available the source is blocked; the reason is listed" } as T,
  dagger: { es: "† el PIB y la población usan límites distintos", en: "† GDP and population use different boundaries" } as T,
  insetBtn: { es: "Abrir la vista a 5 km del Centro", en: "Open the Centre 5 km view" } as T,
  insets: { es: "Cuatro corredores (Centro, Bajío, Monterrey–Saltillo, Guadalajara) tienen una capa de detalle a 5 km: usa los botones ·5.", en: "Four corridors (Centre, Bajío, Monterrey–Saltillo, Guadalajara) have a 5 km detail layer: use the ·5 buttons." } as T,
  steps: [
    { icon: "lens", es: ["Elige una lente", "Colorea el mapa con una medida."], en: ["Pick a lens", "Colour the map by one measure."] },
    { icon: "pin", es: ["Examina un lugar", "Cada cifra, con año y fuente."], en: ["Inspect a place", "Every figure, with year and source."] },
    { icon: "compare", es: ["Compara", "Clasificaciones y el explorador de regiones."], en: ["Compare", "Rankings and the Region Explorer."] },
  ],
};

// "Reading the numbers": plain-language notes on how to read official statistics, adapted from the
// data-literacy entries of canciv's Codex (github.com/suhailkhalid/canciv, MIT; after Karpathy's usaciv).
// Words only: no figures here, so nothing to source beyond the definitions linked.
export const NUMBERS = {
  title: { es: "Leer los números", en: "Reading the numbers" } as T,
  intro: {
    es: "Siete hábitos para leer con honestidad un mapa de estadísticas oficiales.",
    en: "Seven habits that keep a map of official statistics honest.",
  } as T,
  credit: {
    es: "Adaptado del Codex de canciv de Suhail Khalid (MIT), a su vez inspirado en usaciv de Andrej Karpathy.",
    en: "Adapted from the Codex of canciv by Suhail Khalid (MIT), itself after Andrej Karpathy's usaciv.",
  } as T,
  items: [
    {
      id: "kinds",
      title: { es: "Censos, proyecciones y encuestas", en: "Counts, projections and surveys" },
      body: {
        es: "El censo cuenta a todas las personas cada diez años (con un conteo intermedio). Las proyecciones de CONAPO lo actualizan cada año con nacimientos, defunciones y migración. Las encuestas preguntan a una muestra y tienen error de muestreo. Cada lente dice qué tipo usa; el atlas solo muestra cifras publicadas y marca sus propias estimaciones con ≈.",
        en: "The census counts everyone every ten years (with a mid-decade count). CONAPO's projections update it each year from births, deaths and migration. Surveys ask a sample and carry sampling error. Each lens says which kind it uses; the atlas shows published figures only and marks its own estimates with ≈.",
      },
      link: { es: "https://www.inegi.org.mx/programas/ccpv/2020/", en: "https://www.inegi.org.mx/programas/ccpv/2020/" },
      linkLabel: { es: "INEGI: Censo de Población y Vivienda 2020", en: "INEGI: 2020 Population and Housing Census" },
    },
    {
      id: "places",
      title: { es: "Metrópoli, zona conurbada y estado", en: "Metropolis, conurbation and state" },
      body: {
        es: "Una zona metropolitana agrupa municipios unidos por la ciudad y los traslados al trabajo; una metrópoli municipal es una gran ciudad dentro de un solo municipio; una zona conurbada es una aglomeración más pequeña. Las metrópolis pueden cruzar límites estatales (la de la Ciudad de México incluye municipios del Estado de México e Hidalgo). Los estados cubren todo el país, incluido el territorio fuera de las ciudades.",
        en: "A metropolitan zone groups municipalities joined by the city and by commuting; a municipal metropolis is a large city within a single municipality; a conurbation is a smaller agglomeration. Metropolises can cross state lines (Mexico City's includes municipalities of the State of Mexico and Hidalgo). States cover the whole country, including the land outside cities.",
      },
      link: { es: "https://www.gob.mx/cms/uploads/sedatu/MM2020_06022024.pdf", en: "https://www.gob.mx/cms/uploads/sedatu/MM2020_06022024.pdf" },
      linkLabel: { es: "SEDATU, CONAPO, INEGI: Metrópolis de México 2020", en: "SEDATU, CONAPO, INEGI: Metrópolis de México 2020" },
    },
    {
      id: "rates",
      title: { es: "Por persona, no totales", en: "Per person, not totals" },
      body: {
        es: "Los lugares grandes tienen más de todo, así que el atlas divide entre la población (por persona, por 1,000, por 100,000). Las tasas de los lugares pequeños varían más de un año a otro: una sola empresa o un solo proyecto grande puede moverlas mucho.",
        en: "Big places have more of everything, so the atlas divides by population (per person, per 1,000, per 100,000). Rates for small places swing more from year to year: one large project or company can move them a lot.",
      },
    },
    {
      id: "classes",
      title: { es: "Cinco grupos del mismo tamaño", en: "Five equal-sized groups" },
      body: {
        es: "Cada color reúne más o menos el mismo número de lugares, ordenados por su valor. El grupo más oscuro es el quinto superior, no una calificación aprobatoria, y dos lugares a cada lado de un límite pueden ser casi iguales.",
        en: "Each colour holds about the same number of places, ranked by value. The darkest group is the top fifth, not a pass mark, and two places on either side of a boundary can be almost equal.",
      },
    },
    {
      id: "vintage",
      title: { es: "Cada cifra tiene un año", en: "Every figure has a year" },
      body: {
        es: "Las fuentes se publican en momentos distintos, así que un lugar puede mostrar el PIB de un año y la población de otro. El año aparece junto a cada cifra, y las instituciones revisan los datos pasados: una publicación posterior puede diferir.",
        en: "Sources are published at different times, so one place can show GDP for one year and population for another. The year sits next to every figure, and agencies revise past numbers: a later release can differ.",
      },
    },
    {
      id: "where",
      title: { es: "El dinero se cuenta donde se registra", en: "Money is counted where it is booked" },
      body: {
        es: "La producción científica se cuenta en la institución que firma y el valor agregado en el municipio donde está el establecimiento. La investigación de organismos de gobierno con sede en capitales se reporta como total de gobierno en lugar de atribuirse a esa ciudad. El trabajo hecho en otro lugar, en una estación de campo o un laboratorio foráneo, no se mueve a donde ocurre.",
        en: "Research output is counted at the institution that signs it and value added in the municipality where the establishment is. Research by government bodies headquartered in capitals is reported as a government total rather than credited to that city. Work done elsewhere, in a field station or a branch lab, is not moved to where it happens.",
      },
    },
    {
      id: "cause",
      title: { es: "Juntos no quiere decir por causa de", en: "Together is not because" },
      body: {
        es: "Dos medidas que suben juntas en los mismos lugares no muestran que una cause la otra; ambas pueden seguir al tamaño de la ciudad, a una universidad o a una industria. El atlas describe dónde están las cosas, no por qué.",
        en: "Two measures that rise together in the same places do not show that one causes the other; both may follow city size, a university or an industry. The atlas describes where things are, not why.",
      },
    },
  ] as { id: string; title: T; body: T; link?: T; linkLabel?: T }[],
};
