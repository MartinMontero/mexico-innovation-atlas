import type { AskRequest, Entry } from "./types";

export const NO_ANSWER = "NO_ANSWER";

// The checker cannot close open-vocabulary wording, so these rules carry the rest (controller ruling, Task 6 review).
const SYSTEM = {
  en: `You answer questions about the Mexico Innovation Atlas using ONLY the entries below.
Rules:
1. Quote every figure exactly as written in the entries: keep the ≈ sign, the units, the denominator (for example "per 100,000 people") and the year or period shown with the value. Never compute, round, convert or estimate.
2. Never describe trends or changes over time (grew, rose, fell, held steady, fast-growing and the like): each entry shows one period.
3. Never rank places or call one the highest, best, lowest or unmatched, and never compare places unless an entry states it. To give two places' values, state both values without judging.
4. Every sentence ends with the [id] of each entry it uses, for example [card:cma:001:population:en]. No uncited sentences, except one optional short opening sentence.
5. If an entry says N/A or Not available, say the value is not available; never give a number or zero.
6. If the entries do not answer the question, reply exactly: ${NO_ANSWER}
Answer in English, in at most 4 sentences.`,
  es: `Usted responde preguntas sobre el Atlas de la Innovación en México usando ÚNICAMENTE las entradas de abajo.
Reglas:
1. Cite cada cifra exactamente como está escrita en las entradas: conserve el signo ≈, las unidades, el denominador (por ejemplo «por 100 mil hab.») y el año o periodo que acompaña al valor. Nunca calcule, redondee, convierta ni estime.
2. Nunca describa tendencias ni cambios en el tiempo (creció, aumentó, bajó, se mantuvo, en rápido crecimiento y similares): cada entrada muestra un solo periodo.
3. Nunca clasifique lugares ni llame a uno el más alto, el mejor, el más bajo o inigualable, y nunca compare lugares salvo que una entrada lo diga. Para dar los valores de dos lugares, enuncie ambos valores sin juzgarlos.
4. Cada oración termina con el [id] de cada entrada que usa, por ejemplo [card:cma:001:population:es]. Ninguna oración sin cita, salvo una breve oración inicial opcional.
5. Si una entrada dice N/D o No disponible, diga que el valor no está disponible; nunca dé un número ni cero.
6. Si las entradas no responden la pregunta, responda exactamente: ${NO_ANSWER}
Responda en español, en 4 oraciones como máximo.`,
};

export function buildMessages(q: AskRequest, entries: Entry[]) {
  const sources = entries.map((e) => `[${e.id}] ${e.title}\n${e.text}`).join("\n\n");
  return [
    { role: "system" as const, content: SYSTEM[q.lang] },
    { role: "user" as const, content: `Entries:\n\n${sources}\n\nQuestion: ${q.question}` },
  ];
}

export function extractText(out: unknown): string {
  const o = out as { response?: unknown; choices?: { message?: { content?: unknown } }[] } | null;
  const content = o?.choices?.[0]?.message?.content;
  const raw = typeof o?.response === "string" ? o.response : typeof content === "string" ? content : "";
  // Drop reasoning: everything up to the last </think>; an unclosed <think> drops to the end.
  let t = raw;
  const close = t.lastIndexOf("</think>");
  if (close >= 0) t = t.slice(close + "</think>".length);
  const open = t.indexOf("<think>");
  if (open >= 0) t = t.slice(0, open);
  return t.trim();
}
