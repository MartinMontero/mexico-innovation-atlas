"""Audit 2, step 8 (adapted from audit-1 a17; adds OECD REGPAT and SECIHTI SNII source keys). Provenance and fixity: SHA-256 of every file in data/raw vs data/manifest.json and provenance.json; every manifest
entry has source_url, table_id, data_year, fetched_at, is_estimated; every displayed metric's source string maps to a
provenance input; display gating vs blocked metrics; is_estimated values; vintages."""
import hashlib, json, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parents[2]
man = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))["datasets"]
prov = json.loads((ROOT / "web/public/data/provenance.json").read_text(encoding="utf-8"))
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
lay = json.loads((ROOT / "web/public/data/layers.json").read_text(encoding="utf-8"))
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
res = {}
raw = sorted(str(p.relative_to(ROOT)).replace("\\", "/") for p in (ROOT / "data/raw").rglob("*") if p.is_file())
latest = {}
for e in man:
    latest[e["local_path"]] = e  # last entry wins
hashes = {p: sha(ROOT / p) for p in raw}
res["raw_files"] = len(raw)
res["raw_not_in_manifest"] = [p for p in raw if p not in latest]
res["manifest_sha_mismatch"] = [p for p in raw if p in latest and latest[p].get("sha256") != hashes[p]]
res["manifest_missing_fields"] = [(e["local_path"], k) for e in man for k in ("source_url", "table_id", "data_year", "fetched_at", "is_estimated", "sha256") if k not in e]
res["manifest_null_table_id"] = sorted({e["local_path"] for e in man if e.get("table_id") in (None, "")})
res["manifest_entries"] = len(man); res["manifest_duplicate_paths"] = [p for p, c in collections.Counter(e["local_path"] for e in man).items() if c > 1]
res["prov_sha_mismatch"] = [i["path"] for i in prov["inputs"] if hashes.get(i["path"]) != i["sha256"]]
res["prov_not_in_manifest_flag"] = [i["path"] for i in prov["inputs"] if not i.get("in_manifest")]
res["raw_used_not_in_provenance"] = [p for p in raw if p not in {i["path"] for i in prov["inputs"]}]
# metric source strings
prov_sources = " || ".join((i.get("source") or "") + " " + (i.get("table_id") or "") for i in prov["inputs"])
srcs = collections.Counter()
for lvl in ("cma", "er", "pr"):
    for r in reg[lvl]:
        for k, m in r["metrics"].items():
            if m["status"] in ("ok", "estimated"):
                srcs[m["source"]] += 1
KEYS = {"Censo de Población y Vivienda 2020": "ITER", "Censos Económicos 2024": "Censos Económicos 2024", "DENUE": "DENUE",
        "PIB por Entidad Federativa": "PIB por entidad federativa", "CONAPO": "CONAPO", "OpenAlex": "OpenAlex", "Metrópolis de México 2020": "Metrópolis de México 2020", "REGPAT": "REGPAT", "Sistema Nacional de Investigadoras": "SNII"}
unmapped = []
for s in srcs:
    import re as _re
    parts = [p.strip() for p in _re.split(r" / (?=INEGI|CONAPO|SEDATU|OpenAlex|OECD|SECIHTI)", s)]
    for p in parts:
        hit = [v for k, v in KEYS.items() if k.lower() in p.lower()]
        if not hit or not all(h.lower() in prov_sources.lower() for h in hit):
            unmapped.append(p)
res["metric_sources"] = dict(srcs); res["metric_sources_without_provenance_input"] = sorted(set(unmapped))
# is_estimated
res["is_estimated_true"] = [(lvl, r["id"], k) for lvl in ("cma", "er", "pr") for r in reg[lvl] for k, m in r["metrics"].items() if m["is_estimated"]]
res["status_estimated"] = [(lvl, r["id"], k) for lvl in ("cma", "er", "pr") for r in reg[lvl] for k, m in r["metrics"].items() if m["status"] == "estimated"]
# layers
res["layers"] = {k: {"display": v["display"], "conditions": v["conditions"], "has_reason": bool(v.get("reason")), "has_audit_key": "audit" in v} for k, v in lay.items()}
# displayed-layer metrics that are all blocked
SHOWN = {"economy_gdp": ["gdp_per_capita", "vacb_mmxn", "vacb_per_worker"], "business_density": ["business_locations_per_1k", "ki_business_locations_per_1k", "large_employer_locations_per_10k"],
         "science": ["science_works_2021_2025", "science_works_per_100k", "science_top10_share_pct"], "ai_talent": ["ai_works_2021_2025", "ai_works_share_pct"],
         "digital_access": ["household_internet_pct"], "intl_patents": ["pct_patents_per_100k", "epo_patents_per_100k"], "research_chairs": ["research_chairs_per_100k", "research_chairs"]}
res["displayed_layer_ok_counts"] = {L: {k: sum(1 for lvl in ("cma", "er") for r in reg[lvl] if r["metrics"].get(k, {}).get("status") == "ok") for k in ks} for L, ks in SHOWN.items()}
# year labels
yrs = collections.Counter((k, m["year"]) for lvl in ("cma", "er", "pr") for r in reg[lvl] for k, m in r["metrics"].items() if m["status"] == "ok")
res["metric_year_labels"] = sorted([f"{k} | {y} | n={n}" for (k, y), n in yrs.items()])
json.dump(res, open(ROOT / "qa/audit2/out/provenance_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:7000])
