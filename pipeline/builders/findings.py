"""Phase 4: Key Findings cards, generated from verified data (CUSTOM_SPEC C7).

No hand-written numbers: every figure in a card is read from data/processed/metrics/*.json at build time,
and only from layers that layers.json allows to display. Text templates are bilingual (ES/EN); the numbers
are formatted per language (es-MX and en-US both use a comma for thousands and a point for decimals).

Usage:  .venv\\Scripts\\python -m pipeline.builders.findings
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROC = os.path.join(ROOT, "data", "processed")
MINING_NOTE_PCT = 25  # name a state's mining share in the GDP card when it is at least this large


def fmt(v, lang, decimals=0):
    return f"{v:,.{decimals}f}"


def cap(text):
    return text[:1].upper() + text[1:]


def ok(r, key):
    v = r["metrics"].get(key) or {}
    return v.get("status") == "ok" and v.get("value") is not None


def val(r, key):
    return r["metrics"][key]["value"]


def build():
    cma = json.load(open(os.path.join(PROC, "metrics", "cma.json"), encoding="utf-8"))
    er = json.load(open(os.path.join(PROC, "metrics", "er.json"), encoding="utf-8"))
    metros = [r for r in cma if r["peer_set"]]
    cards = []

    # 1. GDP per person by state (constant 2018 pesos, same-year population).
    st = sorted([r for r in er if ok(r, "gdp_per_capita")], key=lambda r: -val(r, "gdp_per_capita"))
    hi, lo = st[0], st[-1]
    year = hi["metrics"]["gdp_per_capita"]["year"].split(" / pop ")[0]  # GDP year; the population is the same year
    # Audit m2: PIBE's latest year is preliminary and ranks differently; say the year used is the revised one.
    year_es = year_en = year
    if "revised" in (hi["metrics"]["gdp_mmxn"].get("year") or ""):
        year_es, year_en = f"{year} (cifras revisadas)", f"{year} (revised figures)"
    mining = [r for r in st[:3] if ok(r, "mining_share_vab_pct") and val(r, "mining_share_vab_pct") >= MINING_NOTE_PCT]
    cav_es = "Pesos constantes de 2018; población de CONAPO del mismo año."
    cav_en = "Constant 2018 pesos; CONAPO population for the same year."
    if mining:  # one more sentence, starting with a capital
        cav_es += " " + cap("; ".join(f"en {r['name']} la minería, incluida la extracción de petróleo, aporta "
                                  f"{fmt(val(r, 'mining_share_vab_pct'), 'es', 1)} % del valor agregado" for r in mining)) + "."
        cav_en += " " + cap("; ".join(f"in {r['name']}, mining including oil extraction is "
                                  f"{fmt(val(r, 'mining_share_vab_pct'), 'en', 1)}% of value added" for r in mining)) + "."
    cards.append({
        "id": "gdp_per_capita_range", "layer": "economy_gdp", "metric": "gdp_per_capita",
        "highlight": {"level": "pr", "ids": [hi["id"], lo["id"]]}, "year": year,
        "source": "INEGI PIBE (base 2018) / CONAPO",
        "title": {"es": "PIB por persona", "en": "GDP per person"},
        "text": {
            "es": f"{hi['name']} tiene el PIB por persona más alto ({fmt(val(hi, 'gdp_per_capita'), 'es')} pesos de "
                  f"2018 en {year_es}), {fmt(val(hi, 'gdp_per_capita') / val(lo, 'gdp_per_capita'), 'es', 1)} veces el de "
                  f"{lo['name']} ({fmt(val(lo, 'gdp_per_capita'), 'es')}).",
            "en": f"{hi['name']} has the highest GDP per person ({fmt(val(hi, 'gdp_per_capita'), 'en')} 2018 pesos in "
                  f"{year_en}), {fmt(val(hi, 'gdp_per_capita') / val(lo, 'gdp_per_capita'), 'en', 1)}× that of "
                  f"{lo['name']} ({fmt(val(lo, 'gdp_per_capita'), 'en')}).",
        },
        "caveat": {"es": cav_es, "en": cav_en},
    })

    # 2. Knowledge-intensive economic units among the 70 scored metropolises.
    ki = sorted([r for r in metros if ok(r, "ki_business_locations_per_1k")],
                key=lambda r: -val(r, "ki_business_locations_per_1k"))
    a, b = ki[0], ki[-1]
    va, vb = val(a, "ki_business_locations_per_1k"), val(b, "ki_business_locations_per_1k")
    ki_year = a["metrics"]["ki_business_locations_per_1k"]["year"]
    pop_year = ki_year.split("pop ")[-1] if "pop " in ki_year else ki_year
    cards.append({
        "id": "ki_density_range", "layer": "business_density", "metric": "ki_business_locations_per_1k",
        "highlight": {"level": "cma", "ids": [a["id"], b["id"]]}, "year": a["metrics"]["ki_business_locations_per_1k"]["year"],
        "source": "INEGI Censos Económicos 2024, SCIAN 51 + 54 + 334",
        "title": {"es": "Unidades intensivas en conocimiento", "en": "Knowledge-intensive businesses"},
        "text": {
            "es": f"La metrópoli de {a['name']} tiene {fmt(va, 'es', 2)} unidades económicas de información, servicios "
                  f"profesionales, científicos y técnicos, y fabricación de equipo de cómputo, comunicación y "
                  f"electrónico por cada 1,000 habitantes, {fmt(va / vb, 'es', 1)} veces la tasa de la metrópoli de "
                  f"{b['name']} ({fmt(vb, 'es', 2)}).",
            "en": f"The {a['name']} metropolis has {fmt(va, 'en', 2)} information, professional, scientific and "
                  f"technical, and computer and electronic product manufacturing establishments per 1,000 people, "
                  f"{fmt(va / vb, 'en', 1)}× the rate in the {b['name']} metropolis ({fmt(vb, 'en', 2)}).",
        },
        "caveat": {"es": f"Cuenta establecimientos (unidades económicas), no empresas; metrópolis puntuadas; "
                         f"población de {pop_year}.",
                   "en": f"Counts establishments (economic units), not firms; scored metropolises; {pop_year} "
                         f"population."},
    })

    # 3. Research output per person by state.
    sc = sorted([r for r in er if ok(r, "science_works_per_100k")], key=lambda r: -val(r, "science_works_per_100k"))
    hi, lo = sc[0], sc[-1]
    cards.append({
        "id": "science_range", "layer": "science", "metric": "science_works_per_100k",
        "highlight": {"level": "pr", "ids": [hi["id"], lo["id"]]}, "year": "2021-2025",
        "source": "OpenAlex / CONAPO",
        "title": {"es": "Producción científica", "en": "Research output"},
        "text": {
            "es": f"Las instituciones de {hi['name']} firmaron {fmt(val(hi, 'science_works_per_100k'), 'es')} trabajos "
                  f"distintos por cada 100,000 habitantes en 2021-2025; las de {lo['name']}, "
                  f"{fmt(val(lo, 'science_works_per_100k'), 'es')}.",
            "en": f"Institutions in {hi['name']} produced {fmt(val(hi, 'science_works_per_100k'), 'en')} distinct works per "
                  f"100,000 people in 2021-2025; those in {lo['name']}, {fmt(val(lo, 'science_works_per_100k'), 'en')}.",
        },
        "caveat": {"es": "Los organismos de gobierno con sede en una metrópoli con capital estatal se reportan como "
                         "totales de gobierno, no se acreditan al estado; los sistemas con varios planteles se acreditan "
                         "a la ciudad de su sede; en los estados más grandes solo se cuentan las 100 instituciones más "
                         "activas, así que su total es un mínimo.",
                   "en": "Government bodies located in a metropolis with a state capital are reported as government "
                         "totals, not credited to the state; multi-campus systems are credited to their head office's "
                         "city; in the largest states only the 100 most active institutions are counted, so their "
                         "totals are lower bounds."},
    })

    # 4. Digital access: share of homes with internet by state (2020 Census).
    net = sorted([r for r in er if ok(r, "household_internet_pct")], key=lambda r: -val(r, "household_internet_pct"))
    hi, lo = net[0], net[-1]
    cards.append({
        "id": "internet_range", "layer": "digital_access", "metric": "household_internet_pct",
        "highlight": {"level": "pr", "ids": [hi["id"], lo["id"]]}, "year": "2020",
        "source": "INEGI Censo 2020 (ITER)",
        "title": {"es": "Acceso digital", "en": "Digital access"},
        "text": {
            "es": f"En 2020, {fmt(val(hi, 'household_internet_pct'), 'es', 1)} % de las viviendas de {hi['name']} tenía "
                  f"internet, frente a {fmt(val(lo, 'household_internet_pct'), 'es', 1)} % en {lo['name']}.",
            "en": f"In 2020, {fmt(val(hi, 'household_internet_pct'), 'en', 1)}% of homes in {hi['name']} had internet, "
                  f"against {fmt(val(lo, 'household_internet_pct'), 'en', 1)}% in {lo['name']}.",
        },
        "caveat": {"es": "Viviendas particulares habitadas; mide acceso, no uso ni inteligencia artificial.",
                   "en": "Inhabited private dwellings; it measures access, not use or artificial intelligence."},
    })
    return cards


def main() -> int:
    path = os.path.join(ROOT, "web", "public", "data", "layers.json")
    layers = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None
    cards = build()
    if layers:
        hidden = [c["id"] for c in cards if not layers.get(c["layer"], {}).get("display")]
        if hidden:
            raise RuntimeError(f"findings use hidden layers: {hidden}")
    os.makedirs(os.path.join(PROC, "findings"), exist_ok=True)
    with open(os.path.join(PROC, "findings", "findings.json"), "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=1)
    for c in cards:
        print(" ", c["id"], "|", c["text"]["en"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
