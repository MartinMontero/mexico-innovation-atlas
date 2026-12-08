"""IMPI patent applications by state (E3, layer patents_ip). Independent of pipeline/."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import openpyxl

from common import PROC, RAW, WEB, fold, jdump, jload, mean_pop, state_names

res = {}
wb = openpyxl.load_workbook(RAW / "impi/impi_en_cifras_3T2026.xlsx", read_only=True, data_only=True)
rows = [list(r) for r in wb["Inv 3"].iter_rows(values_only=True)]
hdr = next(i for i, r in enumerate(rows) if r[1] and str(r[1]).startswith("Entidad Federativa"))
years, sub = rows[hdr], rows[hdr + 1]
# year header cells span 5 columns: carry the year forward
col_year, cur = {}, None
for i, v in enumerate(years):
    if i >= 2 and v is not None:
        cur = v
    if i >= 2:
        col_year[i] = cur
res["year_header_cells"] = sorted({str(v) for v in years[2:] if v is not None})[-8:]
pat_col = {}
for i, s in enumerate(sub):
    if s and str(s).startswith("Patentes"):
        y = col_year[i]
        t = str(y).strip()
        y = int(t) if t.isdigit() else t
        pat_col[y] = i
res["patent_columns"] = {str(y): c for y, c in pat_col.items() if str(y) >= "2019"}


def n(v):
    if v in ("-", None):
        return 0 if v == "-" else None
    return int(v)


body = [r for r in rows[hdr + 2:] if r[1]]
labels = [r[1] for r in body]
res["row_labels"] = labels
total = next(r for r in body if r[1] == "Total / Total")  # exact match
abroad = next(r for r in body if r[1].startswith("Mexicanos que radican"))
names = state_names()  # '01'..'32' -> MG 2024 name
by_fold = {fold(v): k for k, v in names.items()}
aliases = {}
states = {}
for r in body:
    lab = r[1]
    if lab in ("Total / Total",) or lab.startswith(("Mexicanos", "Fuente", "P ")):
        continue
    k = by_fold.get(fold(lab))
    if k is None:
        # find the official name that starts with the IMPI label (short names) or the Estado de México case
        cands = [c for f, c in by_fold.items() if f.startswith(fold(lab))]
        if fold(lab) == "estado de mexico":
            cands = ["15"]
        assert len(cands) == 1, (lab, cands)
        k = cands[0]
        aliases[lab] = names[k]
    states[k] = r
res["state_rows"] = len(states)
res["aliases_needed"] = aliases
checks = {}
for y in range(2021, 2026):
    c = pat_col[y]
    s = sum(n(states[k][c]) for k in states) + n(abroad[c])
    checks[y] = {"states": sum(n(states[k][c]) for k in states), "abroad": n(abroad[c]), "sum": s, "total_row": n(total[c]),
                 "equal": s == n(total[c])}
    # also the 5-column block: Patentes + Diseños + Modelos + Trazados == Total, per row
    bad = []
    for k, r in list(states.items()) + [("abroad", abroad), ("total", total)]:
        parts = [n(r[c + j]) or 0 for j in range(4)]
        if sum(parts) != (n(r[c + 4]) or 0):
            bad.append(k)
    checks[y]["rows_where_parts_ne_total"] = bad
res["year_checks"] = checks
# 2026 (preliminary, partial) is not used
res["non_integer_year_headers"] = [str(y) for y in pat_col if not isinstance(y, int)]

pat = jload(PROC / "inputs/patents.json")["er"]
er = {r["id"]: r for r in jload(PROC / "metrics/er.json")}
cma = jload(PROC / "metrics/cma.json")
web = {r["id"]: r for r in jload(WEB / "regions.json")["er"]}
cmp, recompute = [], []
for k in sorted(states):
    counts = {y: n(states[k][pat_col[y]]) for y in range(2021, 2026)}
    mean = sum(counts.values()) / 5
    pc = {int(y): v for y, v in pat[k]["counts"].items()}
    if pc != counts or abs(pat[k]["per_year"] - mean) > 1e-9:
        cmp.append({"state": k, "raw": counts, "processed": pc})
    pop = mean_pop(k, 2021, 2025)
    v = round(mean / pop * 1e5, 3)
    pub = er[k]["metrics"]["patents_per_100k"]
    recompute.append({"state": k, "name": names[k], "mean_apps": mean, "pop_mean_2021_2025": pop,
                      "per100k": v, "published": pub["value"], "web": web[k]["metrics"]["patents_per_100k"]["value"],
                      "pop_published": er[k]["metrics"]["population_mean_2021_2025"]["value"],
                      "status": pub["status"], "is_estimated": pub["is_estimated"]})
res["raw_vs_processed_count_mismatches"] = cmp
res["per100k_mismatches"] = [r for r in recompute if abs(r["per100k"] - r["published"]) > 0.0015 or r["web"] != r["published"]]
res["per100k_sample"] = [r for r in recompute if r["state"] in ("01", "09", "14", "19", "07", "22", "11")]
res["states_with_zero_in_some_year"] = {k: {y: n(states[k][pat_col[y]]) for y in range(2021, 2026)}
                                        for k in states if any(n(states[k][pat_col[y]]) == 0 for y in range(2021, 2026))}
res["states_with_mean_below_5"] = sorted((r["name"], r["mean_apps"]) for r in recompute if r["mean_apps"] < 5)
res["metro_patents_values"] = sorted({json.dumps({"status": c["metrics"].get("patents_per_100k", {}).get("status"),
                                                  "value": c["metrics"].get("patents_per_100k", {}).get("value")})
                                      for c in cma})
res["audit_file"] = jload(PROC / "inputs/patents_audit.json")
for k, v in res.items():
    print(k, ":", json.dumps(v, ensure_ascii=False, default=str)[:1200])
jdump(res, "a03_impi.json")
