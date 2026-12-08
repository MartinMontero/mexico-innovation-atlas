"""Worker D (Mexico): OpenAlex institutions and distinct works per metropolis and state, 2021-2025.

Two steps:
  institutions   every OpenAlex institution with country_code MX (paged with page=, no key needed),
                 saved whole as data/raw/openalex/institutions_mx.json.
  works          distinct works per metro and per state, after pipeline.builders.mx_boundaries has
                 written data/processed/boundaries/{metro,state}.geojson.

Method (the Canadian audit's rulings F1/F2, N1, M3 carried over unchanged):
  * Regional counts are DISTINCT works with at least one author directly affiliated
    (authorships.institutions.id) with an institution located in the region. Institution counts are
    never summed.
  * Institution -> region: point-in-polygon of the OpenAlex geocode.
  * Government bodies: a government-typed institution is jurisdiction-wide (not attributed to any metro
    or state) when it is a jurisdiction root ("Gobierno de ...", "Secretaría de ...", "Government of
    Mexico") or is geocoded inside a metropolis that contains a state capital or Ciudad de México.
  * Umbrella networks (UNAM, IPN, TecNM and the like): a non-government record's own works are excluded
    when less than half of its children's output is in its own metro AND it is non-academic or its
    children out-publish it.
  * Records located only to a state or country centroid are not placed.
  * AI research works: the same distinct-works query restricted to works whose primary topic is in
    OpenAlex subfield 1702 (Artificial Intelligence).
  * OR filters take at most 100 ids; each region uses its top 100 institutions by own output and records
    coverage_pct.

Usage:  .venv\\Scripts\\python -m pipeline.sources.mx_openalex institutions|works
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse

from pipeline.sources.fetch import RAW, ROOT, get_json, log_issue, now_iso, record

WORKER = "D"
OA = "https://api.openalex.org"
OR_LIMIT = 100
YEARS = "publication_year:2021-2025"
TOP10 = ",citation_normalized_percentile.is_in_top_10_percent:true"
# Atlas of AI talent (research pack A01): works whose PRIMARY topic is in OpenAlex subfield 1702,
# "Artificial Intelligence" (field Computer Science). The taxonomy is OpenAlex's own topic classifier.
AI = ",primary_topic.subfield.id:1702"
ACADEMIC = {"education"}

# State names as OpenAlex writes them in geo.city when it has no city (centroid geocodes).
NOT_A_CITY = {"Mexico", "México", "Aguascalientes State", "Baja California", "Baja California Sur",
              "Coahuila", "Chiapas", "Guerrero", "Hidalgo", "Jalisco", "Michoacán", "Michoacan", "Morelos",
              "Nayarit", "Oaxaca", "Quintana Roo", "Sinaloa", "Sonora", "Tabasco", "Tamaulipas",
              "Veracruz", "Yucatán", "Yucatan", "State of Mexico", "Estado de México"}
GOV_ROOT = re.compile(r"^(Gobierno (de|del)|Secretar[ií]a de|Government of)\b", re.I)


def openalex_key():
    key = os.environ.get("OPENALEX_API_KEY")
    if key:
        return key.strip()
    try:
        with open(os.path.join(ROOT, ".env"), encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("OPENALEX_API_KEY="):
                    return line.split("=", 1)[1].strip()
    except FileNotFoundError:
        pass
    return None


def _headers():
    k = openalex_key()
    return {"Authorization": f"Bearer {k}"} if k else {}


def _get(url, retries=6):
    for attempt in range(retries):
        try:
            return get_json(url, headers=_headers())[1]
        except urllib.error.HTTPError as exc:
            if exc.code == 429 or exc.code >= 500:
                time.sleep(min(5 * (attempt + 1), 60))
                continue
            raise
    raise RuntimeError(f"gave up after {retries} retries: {url}")


def short(i):
    return i["id"].rsplit("/", 1)[-1]


def works_2021_2025(i):
    return sum(c.get("works_count", 0) for c in i.get("counts_by_year", []) if 2021 <= c["year"] <= 2025)


# Audit m7: OpenAlex has no table ids; name the endpoint and query each file comes from (CLAUDE.md rule 1).
TABLE_IDS = {
    "openalex/institutions_mx.json": "OpenAlex /institutions (country_code:mx)",
    "openalex/metro_distinct_works_2021_2025.json": "OpenAlex /works (distinct, institution groups by metropolis)",
    "openalex/state_distinct_works_2021_2025.json": "OpenAlex /works (distinct, institution groups by state)",
}


def save_json(rel, obj, *, source, url, notes=None, data_year=None):
    path = os.path.join(RAW, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, ensure_ascii=False)
    record({"local_path": "data/raw/" + rel, "source": source, "source_url": url, "table_id": TABLE_IDS.get(rel),
            "data_year": data_year, "fetched_at": now_iso(), "http_status": 200, "sha256": None,
            "bytes": os.path.getsize(path), "is_estimated": False, "worker": WORKER, "notes": notes})
    return path


def oa_count(flt):
    url = f"{OA}/works?{urllib.parse.urlencode({'filter': flt, 'per_page': 1, 'select': 'id'})}"
    return _get(url)["meta"]["count"]


def fetch_institutions():
    out, page = [], 1
    while True:
        q = urllib.parse.urlencode({"filter": "country_code:MX", "per_page": 200, "page": page})
        data = _get(f"{OA}/institutions?{q}")
        batch = data.get("results") or []
        out.extend(batch)
        if not batch or len(out) >= data["meta"]["count"]:
            break
        page += 1
    expected = data["meta"]["count"]
    if len(out) != expected:
        log_issue(WORKER, "OpenAlex institutions MX", f"{OA}/institutions?filter=country_code:MX",
                  f"paged {len(out)} of {expected}")
    save_json("openalex/institutions_mx.json", out, source="OpenAlex",
              url=f"{OA}/institutions?filter=country_code:MX", data_year="snapshot",
              notes=f"{len(out)} institutions with country_code MX")
    print(f"OpenAlex: {len(out)} Mexican institutions")
    return 0


def _assign(inst, layer, key):
    from shapely.geometry import Point, shape
    from shapely.strtree import STRtree

    feats = json.load(open(os.path.join(ROOT, "data", "processed", "boundaries", f"{layer}.geojson"),
                           encoding="utf-8"))["features"]
    geoms = [shape(f["geometry"]) for f in feats]
    tree = STRtree(geoms)
    props = {f["properties"][key]: f["properties"] for f in feats}
    out = {}
    for i in inst:
        g = i.get("geo") or {}
        if g.get("latitude") is None:
            out[short(i)] = None
            continue
        pt = Point(g["longitude"], g["latitude"])
        hits = sorted({feats[k]["properties"][key] for k in tree.query(pt) if geoms[k].covers(pt)})
        out[short(i)] = hits[0] if hits else None
    return out, props


def unlocated(by_id):
    out = {}
    for iid, i in by_id.items():
        city = ((i.get("geo") or {}).get("city") or "").strip()
        if not city or city in NOT_A_CITY:
            out[iid] = {"display_name": i["display_name"], "type": i.get("type"), "geo_city": city or None,
                        "own_works_2021_2025": works_2021_2025(i),
                        "reason": "located only to a state or country centroid"}
    return out


def government_excluded(by_id, metro, capital_metros):
    out = {}
    for iid, i in by_id.items():
        if i.get("type") != "government":
            continue
        root = bool(GOV_ROOT.match(i.get("display_name") or ""))
        if root or metro[iid] in capital_metros:
            out[iid] = {"display_name": i["display_name"], "own_works_2021_2025": works_2021_2025(i),
                        "geocoded_metro": metro[iid],
                        "reason": "jurisdiction root" if root else "government body geocoded in a capital metropolis"}
    return out


def umbrellas(by_id, metro):
    found = {}
    for iid, i in by_id.items():
        if i.get("type") == "government":
            continue
        kids = [short(a) for a in i.get("associated_institutions", [])
                if a.get("relationship") == "child" and short(a) in by_id]
        kid_works = sum(works_2021_2025(by_id[k]) for k in kids)
        if not kids or not kid_works:
            continue
        local = sum(works_2021_2025(by_id[k]) for k in kids if metro[k] and metro[k] == metro[iid]) / kid_works
        own = works_2021_2025(i)
        if local < 0.5 and (i.get("type") not in ACADEMIC or own < kid_works):
            found[iid] = {"display_name": i["display_name"], "type": i.get("type"), "own_works_2021_2025": own,
                          "children": len(kids), "children_share_in_own_metro": round(local, 3),
                          "geocoded_metro": metro[iid]}
    return found


def fetch_works():
    inst = json.load(open(os.path.join(RAW, "openalex", "institutions_mx.json"), encoding="utf-8"))
    by_id = {short(i): i for i in inst}
    metro, metro_props = _assign(inst, "metro", "metro_id")
    state, state_props = _assign(inst, "state", "state_id")
    capital_metros = {m for m, p in metro_props.items() if p.get("has_capital")}
    umb = umbrellas(by_id, metro)
    gov = government_excluded(by_id, metro, capital_metros)
    unloc = unlocated(by_id)
    excluded = set(umb) | set(gov) | set(unloc)

    def run(assign, props, keyname):
        members = {}
        for iid, c in assign.items():
            if c and iid not in excluded and works_2021_2025(by_id[iid]) > 0:
                members.setdefault(c, []).append(iid)
        rows = []
        for c, ids in sorted(members.items()):
            ids.sort(key=lambda k: (-works_2021_2025(by_id[k]), k))
            chosen = ids[:OR_LIMIT]
            total = sum(works_2021_2025(by_id[k]) for k in ids)
            covered = sum(works_2021_2025(by_id[k]) for k in chosen)
            flt = f"authorships.institutions.id:{'|'.join(chosen)},{YEARS}"
            works, top, ai = oa_count(flt), oa_count(flt + TOP10), oa_count(flt + AI)
            rows.append({keyname: c, "name": props[c]["name"], "institutions": len(ids),
                         "institutions_queried": len(chosen),
                         "coverage_pct": round(100 * covered / total, 2) if total else None,
                         "distinct_works_2021_2025": works, "distinct_top10pct_works_2021_2025": top,
                         "distinct_ai_works_2021_2025": ai,
                         "queried_ids": chosen})
            print(f"  {keyname} {c} {props[c]['name'][:34]:34s} works={works:7d} top10={top:6d}")
        return rows

    common = {"method": __doc__.split("Usage:")[0].strip(), "generated_at": now_iso(),
              "umbrellas_excluded": umb, "government_excluded": gov,
              "government_excluded_total_works_2021_2025": sum(v["own_works_2021_2025"] for v in gov.values()),
              "unlocated_excluded": unloc}
    url = f"{OA}/works?filter=authorships.institutions.id:...,{YEARS}"
    m_rows = run(metro, metro_props, "metro_id")
    outside = [k for k, c in metro.items() if not c and k not in excluded and works_2021_2025(by_id[k]) > 0]
    save_json("openalex/metro_distinct_works_2021_2025.json",
              dict(common, metros=m_rows, institutions_outside_metro={
                  "count": len(outside), "own_works_2021_2025": sum(works_2021_2025(by_id[k]) for k in outside)}),
              source="OpenAlex", url=url, data_year="2021-2025",
              notes=f"distinct works for {len(m_rows)} metropolises")
    s_rows = run(state, state_props, "state_id")
    save_json("openalex/state_distinct_works_2021_2025.json", dict(common, states=s_rows), source="OpenAlex",
              url=url, data_year="2021-2025", notes=f"distinct works for {len(s_rows)} states")
    print(f"distinct works: {len(m_rows)} metros, {len(s_rows)} states; excluded {len(umb)} umbrella, "
          f"{len(gov)} government, {len(unloc)} unlocated records")
    return 0


def main(argv=None) -> int:
    argv = argv or sys.argv[1:]
    step = argv[0] if argv else "institutions"
    return fetch_institutions() if step == "institutions" else fetch_works()


if __name__ == "__main__":
    raise SystemExit(main())
