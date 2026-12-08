import { LENS_MEASURES } from "../../src/shown";
import type { AskRequest } from "./types";

export function validate(body: unknown): AskRequest | null {
  if (typeof body !== "object" || body === null) return null;
  const b = body as Record<string, unknown>;
  const q = typeof b.question === "string" ? b.question.trim() : "";
  if (!q || q.length > 500) return null;
  if (b.lang !== "en" && b.lang !== "es") return null;
  const region = b.region ?? null;
  // Mexican region ids: state "19", metropolis "19.1.01" (Metrópolis de México 2020 key), municipality "19039".
  if (region !== null && (typeof region !== "string" || !/^(?:\d{2}|\d{5}|\d{2}\.[1-3]\.\d{2})$/.test(region))) return null;
  const lens = b.lens ?? null;
  if (lens !== null && (typeof lens !== "string" || !Object.hasOwn(LENS_MEASURES, lens))) return null;
  return { question: q, lang: b.lang, region, lens };
}
