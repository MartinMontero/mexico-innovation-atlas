"""Audit 2, step 2: SNII register (first semester 2026) counted by state of the accrediting institution.

Reads data/raw/secihti/snii/s191_snii_01s_2026.csv with the csv module. Names are never read into the output:
only counts by entidad, nivel, categoria, and duplicate-cvu counts are written.
Also tallies the 2025 base file (entidad_federativa_inst_adscrip) to compare the two place fields' totals.
Output: qa/audit2/out/snii_counts.json
Run: .venv/Scripts/python -I -X utf8 qa/audit2/b02_snii.py
"""
import collections, csv, json, pathlib, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
F = ROOT / "data/raw/secihti/snii/s191_snii_01s_2026.csv"
F25 = ROOT / "data/raw/secihti/snii/base_snii-s191_2025.csv"
OUT = ROOT / "qa/audit2/out/snii_counts.json"

with open(F, encoding="utf-8-sig", newline="") as f:
    rd = csv.DictReader(f)
    rows = [{k: r[k] for k in ("cvu", "nivel", "categoria", "entidad_acreditacion_comision",
                                "institucion_acreditacion_comision", "inicio_vigencia", "fin_vigencia")} for r in rd]

ent = collections.Counter(r["entidad_acreditacion_comision"] for r in rows)
niv = collections.Counter(r["nivel"] for r in rows)
cat = collections.Counter(r["categoria"] for r in rows)
cvu = collections.Counter(r["cvu"] for r in rows)
dups = sum(c - 1 for c in cvu.values() if c > 1)
inst_for_sin = collections.Counter(r["institucion_acreditacion_comision"] for r in rows
                                   if "SIN INSTITU" in unicodedata.normalize("NFD", r["entidad_acreditacion_comision"].upper()).encode("ascii", "ignore").decode())
ent_by_niv = collections.defaultdict(collections.Counter)
for r in rows:
    ent_by_niv[r["entidad_acreditacion_comision"]][r["nivel"]] += 1
vig = collections.Counter((r["inicio_vigencia"][:4], r["fin_vigencia"][:4]) for r in rows)
# Same institution name appearing under more than one state (multi-campus institutions accredited in a state)
inst_states = collections.defaultdict(collections.Counter)
for r in rows:
    inst_states[r["institucion_acreditacion_comision"]][r["entidad_acreditacion_comision"]] += 1
multi_state_inst = {k: dict(v) for k, v in inst_states.items() if len(v) > 1}

with open(F25, encoding="utf-8-sig", newline="") as f:
    rd = csv.DictReader(f)
    r25 = [(r["anio"], r["entidad_federativa_inst_adscrip"], r["nivel_distincion"]) for r in rd]
ent25 = collections.Counter(e for _, e, _ in r25)

out = {"rows": len(rows), "duplicate_cvu_rows": dups, "entidad": dict(ent.most_common()), "nivel": dict(niv.most_common()),
       "categoria": dict(cat.most_common()), "institutions_when_entidad_is_sin_institucion": dict(inst_for_sin.most_common(20)),
       "entidad_by_nivel": {k: dict(v) for k, v in ent_by_niv.items()},
       "vigencia_start_end_years": {f"{a}-{b}": c for (a, b), c in vig.most_common()},
       "institutions_in_more_than_one_state": len(multi_state_inst),
       "institutions_in_more_than_one_state_top": sorted(((k, sum(v.values()), v) for k, v in multi_state_inst.items()),
                                                         key=lambda x: -x[1])[:15],
       "base_2025_rows": len(r25), "base_2025_years": dict(collections.Counter(a for a, _, _ in r25)),
       "base_2025_entidad": dict(ent25.most_common())}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: out[k] for k in ("rows", "duplicate_cvu_rows", "nivel", "categoria", "institutions_in_more_than_one_state")}, ensure_ascii=False))
print(json.dumps(out["entidad"], ensure_ascii=False))
print(json.dumps(out["institutions_when_entidad_is_sin_institucion"], ensure_ascii=False))
print(json.dumps(out["vigencia_start_end_years"], ensure_ascii=False))
print(json.dumps(out["institutions_in_more_than_one_state_top"][:8], ensure_ascii=False))
print(json.dumps(out["base_2025_entidad"], ensure_ascii=False))
