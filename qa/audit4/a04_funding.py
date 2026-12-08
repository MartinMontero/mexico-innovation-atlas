"""SECIHTI F002/F003 funding by state (O7). Independent of pipeline/. Never prints person names (resp_tec,
sexo columns are not read into the outputs)."""
import csv
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import PROC, RAW, WEB, fold, jdump, jload, mean_pop, state_names

F = RAW / "secihti/funding"
T = {
    2021: ("programa_presupuestario_f002_y_f003_2021_c.csv", "entidad_federativa_de_desarrollo",
           "monto_ministrado_en_ejercicio_fiscal", "id_del_proyecto", "etapa_a_desarrollar_en_ejercicio_fiscal"),
    2022: ("programa_presupuestario_f002_y_f003_2022_c.csv", "entidad_federativa_de_desarrollo",
           "monto_ministrado_en_ejercicio_fiscal", "id_del_proyecto", "etapa_a_desarrollar_en_ejercicio_fiscal"),
    2023: ("base_pp-f002-f003_2023.csv", "ent_fed_benef", "mont_minis_etapa", "num_proy", "etapa_des_ejer_fisc"),
    2024: ("base_pp-f002-f003_2024.csv", "ent_fed_benef", "mont_minis_etapa", "num_proy", "etapa_des_ejer_fisc"),
}
res = {}
names = state_names()
by_fold = {fold(v): k for k, v in names.items()}


def amt(v):
    v = (v or "").strip()
    if not v:
        return 0.0
    return float(v)


def pid(v):
    v = (v or "").strip()
    return v[:-2] if v.endswith(".0") else v


def stage(v):
    return pid(v)


tables = {}
for y, (f, sc, ac, ic, stc) in T.items():
    rows = list(csv.DictReader(open(F / f, encoding="utf-8-sig", newline="")))
    tables[y] = rows
    res.setdefault("headers", {})[y] = list(rows[0].keys())
    res.setdefault("rows", {})[y] = len(rows)
    if "anio_reporte" in rows[0]:
        res.setdefault("anio_reporte_values", {})[y] = dict(Counter(r["anio_reporte"] for r in rows))
    bad_amounts = [r[ac] for r in rows if r[ac].strip() and not re.fullmatch(r"-?\d+(\.\d+)?", r[ac].strip())]
    res.setdefault("non_numeric_amounts", {})[y] = bad_amounts[:10]
    res.setdefault("negative_amounts", {})[y] = sum(1 for r in rows if amt(r[ac]) < 0)

# --- classify every distinct state cell --------------------------------------------------------------------
cells = {}
for y, (f, sc, ac, ic, stc) in T.items():
    c = defaultdict(lambda: [0, 0.0])
    for r in tables[y]:
        c[r[sc]][0] += 1
        c[r[sc]][1] += amt(r[ac])
    cells[y] = c
exact, other = {}, {}
for y, c in cells.items():
    for v, (nrows, a) in c.items():
        k = by_fold.get(fold(v))
        if k:
            exact.setdefault(y, set()).add(v)
        else:
            other.setdefault(y, []).append((v, nrows, round(a, 2)))
res["non_exact_state_cells"] = {y: sorted(v, key=lambda t: -t[2]) for y, v in other.items()}

# My own classification of non-exact cells (reviewed by hand from the list above; rules, not guesses):
SHORT = {"veracruz": "30", "coahuila": "05", "michoacan": "16", "estado de mexico": "15", "cdmx": "09",
         "cuidad de mexico": "09", "aguacalientes": "01", "hodalgo": "13", "yucatan": "31", "queretaro": "22",
         "san luis": "24", "ciudad de mexico": "09", "distrito federal": "09", "edo. de mexico": "15"}
CAPITALS = {"cuernavaca": "17", "hermosillo": "26", "monterrey": "19", "guadalajara": "14"}
ABROAD = {"extranjero", "cuba"}
BLANK = {"", "sin datos", "no aplica"}


def classify(v):
    f = " ".join(fold(v).split())
    if f in by_fold:
        return "state", by_fold[f]
    if f in SHORT:
        return "alias_short", SHORT[f]
    if f in CAPITALS:
        return "alias_capital", CAPITALS[f]
    if f in BLANK:
        return "blank", None
    if f in ABROAD:
        return "abroad", None
    if any(s in v for s in (",", "|", " y ", ";", "/")):
        return "several", None
    return "unmatched", None


paid = defaultdict(lambda: defaultdict(float))
nproj = defaultdict(lambda: defaultdict(int))
left = {}
unmatched = {}
for y, (f, sc, ac, ic, stc) in T.items():
    tot = 0.0
    lo = defaultdict(float)
    for r in tables[y]:
        a = amt(r[ac])
        tot += a
        kind, k = classify(r[sc])
        if k:
            paid[k][y] += a
            if a:
                nproj[k][y] += 1
            if kind != "state":
                lo["(kept) " + kind] += a
        else:
            lo[kind] += a
            if kind == "unmatched":
                unmatched.setdefault(y, Counter())[r[sc]] += 1
    left[y] = {"total": round(tot, 2), **{k: round(v, 2) for k, v in lo.items()},
               "left_out_share_pct": round(100 * sum(v for k, v in lo.items() if not k.startswith("(kept)")) / tot, 2)}
res["left_out"] = left
res["unmatched_cells"] = {y: dict(c) for y, c in unmatched.items()}

# capitals written alone: are they really one state? Check the beneficiary in those rows (institution names only).
cap_rows = []
for y, (f, sc, ac, ic, stc) in T.items():
    for r in tables[y]:
        if fold(r[sc]) in CAPITALS:
            ben = r.get("beneficiario_de_los_recursos") or r.get("nom_benef")
            cap_rows.append({"year": y, "cell": r[sc], "beneficiary": ben[:80], "amount": amt(r[ac])})
res["capital_alias_rows"] = cap_rows

# --- repeats: 2024 vs 2023 and the earlier pairs -------------------------------------------------------
def keyed(y):
    f, sc, ac, ic, stc = T[y]
    d = defaultdict(list)
    for r in tables[y]:
        d[pid(r[ic])].append((round(amt(r[ac]), 2), stage(r[stc])))
    return d


K = {y: keyed(y) for y in T}
rep = {}
for y in (2022, 2023, 2024):
    prev, cur = K[y - 1], K[y]
    tot = sum(a for v in cur.values() for a, _ in v)
    same_proj = [p for p, v in cur.items() if p in prev and sorted(v) == sorted(prev[p]) and sum(a for a, _ in v) > 0]
    amt_same = sum(a for p in same_proj for a, _ in cur[p])
    # row-level: (project, stage, amount) tuples of y that also occur in y-1
    prev_rows = Counter((p, s, a) for p, v in prev.items() for a, s in v)
    row_hits = 0.0
    for p, v in cur.items():
        for a, s in v:
            if a > 0 and prev_rows[(p, s, a)] > 0:
                prev_rows[(p, s, a)] -= 1
                row_hits += a
    shared_ids = set(cur) & set(prev)
    rep[y] = {"projects": len(cur), "projects_also_in_prev": len(shared_ids),
              "projects_identical_rows": len(same_proj), "share_amount_identical_projects_pct": round(100 * amt_same / tot, 2),
              "share_amount_row_tuple_repeats_pct": round(100 * row_hits / tot, 2), "amount_total": round(tot, 2)}
res["repeats"] = rep
# 2024 rows: stage numbers of repeated projects vs new ones, and whether the stage advanced for the shared ones
adv = Counter()
for p in set(K[2024]) & set(K[2023]):
    s24 = sorted(s for _, s in K[2024][p]); s23 = sorted(s for _, s in K[2023][p])
    adv["same stage" if s24 == s23 else "different stage"] += 1
res["shared_projects_2024_vs_2023_stage"] = dict(adv)
# within-year duplicate rows (same project, stage, amount twice in one year)
dup = {}
for y in T:
    c = Counter((p, s, a) for p, v in K[y].items() for a, s in v if a > 0)
    d = {k: n for k, n in c.items() if n > 1}
    dup[y] = {"tuples": len(d), "extra_amount": round(sum(k[2] * (n - 1) for k, n in d.items()), 2)}
res["within_year_duplicates"] = dup

# --- per state, per person ------------------------------------------------------------------------------
fund = jload(PROC / "inputs/secihti_funding.json")["er"]
er = {r["id"]: r for r in jload(PROC / "metrics/er.json")}
web = {r["id"]: r for r in jload(WEB / "regions.json")["er"]}
cmp, pp = [], []
for k in sorted(names):
    mine = {y: round(paid[k][y], 2) for y in (2021, 2022, 2023)}
    pub = {int(y): v for y, v in fund[k]["paid"].items()}
    if any(abs(mine[y] - pub[y]) > 0.01 for y in mine):
        cmp.append({"state": k, "mine": mine, "published": pub})
    mean = sum(mine.values()) / 3
    pop = mean_pop(k, 2021, 2023)
    m = er[k]["metrics"]["research_funding_per_capita"]
    pp.append({"state": k, "name": names[k], "mean_paid": round(mean, 2), "pop_mean_2021_2023": pop,
               "pesos_per_person": round(mean / pop, 2), "published": m["value"],
               "web": web[k]["metrics"]["research_funding_per_capita"]["value"], "status": m["status"],
               "paid_by_year": mine, "projects_by_year": {y: nproj[k][y] for y in (2021, 2022, 2023)}})
res["paid_mismatches_vs_processed"] = cmp
res["per_person_mismatches"] = [r for r in pp if abs(r["pesos_per_person"] - r["published"]) > 0.006 or r["web"] != r["published"]]
res["per_person_sample"] = [r for r in pp if r["state"] in ("01", "09", "14", "19", "07", "31")]
res["per_person_all"] = pp
# concentration: share of each state's 3-year sum from its single largest project-year
conc = []
for y, (f, sc, ac, ic, stc) in T.items():
    if y == 2024:
        continue
    for r in tables[y]:
        kind, k = classify(r[sc])
        if k:
            conc.append((k, y, pid(r[ic]), amt(r[ac]), (r.get("beneficiario_de_los_recursos") or r.get("nom_benef") or "")[:70]))
top = []
for k in sorted(names):
    s = sum(paid[k][y] for y in (2021, 2022, 2023))
    mine_rows = sorted((c for c in conc if c[0] == k), key=lambda c: -c[3])
    if s:
        top.append({"state": k, "name": names[k], "sum_3y": round(s, 2), "largest_row_share_pct": round(100 * mine_rows[0][3] / s, 1),
                    "largest_row_year": mine_rows[0][1], "largest_row_beneficiary": mine_rows[0][4]})
res["concentration"] = sorted(top, key=lambda t: -t["largest_row_share_pct"])
res["national_by_year_kept"] = {y: round(sum(paid[k][y] for k in names), 2) for y in (2021, 2022, 2023, 2024)}
# 2021-2022 vs 2023 state definition: how often do beneficiary-state and development-state differ? (2021-22 tables
# have no beneficiary state column; report the presence of columns only)
for k, v in res.items():
    if k in ("per_person_all", "capital_alias_rows", "headers"):
        continue
    print(k, ":", json.dumps(v, ensure_ascii=False, default=str)[:1500])
print("capital alias rows:", len(cap_rows), Counter((c["year"], c["cell"]) for c in cap_rows))
jdump(res, "a04_funding.json")
