"""Audit 2, step 4: are the measured REGPAT zeros true zeros?  Scans the address and city text of Mexican inventor rows
that REGPAT did not regionalise (reg_code MXZZZ) inside each window for state names and principal cities of the states
published as 0 (and, for context, all states). Writes counts only; no names or addresses are written.
Output: qa/audit2/out/regpat_unplaced_scan.json
Run: .venv/Scripts/python -I -X utf8 qa/audit2/b04_regpat_unplaced.py
"""
import collections, csv, io, json, pathlib, re, subprocess, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
D = ROOT / "data/raw/oecd/OECD_REGPAT_202608"
TAR = r"C:\Windows\System32\tar.exe"
csv.field_size_limit(10**8)
TOKENS = {  # state -> distinctive tokens (state name and main cities); word-boundary match on ASCII upper text
    "04 Campeche": ["CAMPECHE", "CIUDAD DEL CARMEN", "CD DEL CARMEN"],
    "06 Colima": ["COLIMA", "MANZANILLO", "TECOMAN"],
    "12 Guerrero": ["ACAPULCO", "CHILPANCINGO", "IGUALA", "ZIHUATANEJO", "TAXCO", "EDO DE GUERRERO", "ESTADO DE GUERRERO", "GRO"],
    "32 Zacatecas": ["ZACATECAS", "FRESNILLO", "GUADALUPE ZAC", "ZAC"],
}


def asc(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()


def stream(name):
    p = subprocess.Popen([TAR, "-xOf", str(D / name)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return p, io.TextIOWrapper(p.stdout, encoding="utf-8-sig", errors="replace", newline="")


def run(inv, ipc, key, lo, hi):
    p, f = stream(inv)
    rd = csv.reader(f, delimiter="|", quotechar='"')
    h = next(rd); hi_ = {c: i for i, c in enumerate(h)}
    rows = []
    for r in rd:
        if r[hi_["ctry_code"]] == "MX":
            rows.append((r[hi_[key]], r[hi_["reg_code"]], asc(r[hi_["address"]] + " | " + r[hi_["city"]])))
    p.wait()
    keys = {k for k, _, _ in rows}
    p, f = stream(ipc)
    f.readline()
    yr = {}
    for line in f:
        k, y = line.split("|", 2)[:2]
        if k in keys and k not in yr:
            yr[k] = int(y)
    p.wait()
    hits = collections.Counter()
    zzz_in_window = 0
    placed_hits = collections.Counter()  # same tokens on placed rows: which ME code they were placed to
    for k, reg, txt in rows:
        if not (lo <= yr.get(k, 0) <= hi):
            continue
        for st, toks in TOKENS.items():
            if any(re.search(r"\b" + re.escape(t) + r"\b", txt) for t in toks):
                if reg == "MXZZZ":
                    hits[st] += 1
                else:
                    placed_hits[f"{st} -> {reg[:4]}"] += 1
        if reg == "MXZZZ":
            zzz_in_window += 1
    return {"window": [lo, hi], "mx_rows": len(rows), "mxzzz_rows_in_window": zzz_in_window,
            "unplaced_rows_matching_state_tokens": dict(hits), "placed_rows_matching_state_tokens": dict(placed_hits)}


out = {"pct": run("202608_PCT_Inv_reg.7z", "202608_PCT_IPC.7z", "pct_nbr", 2019, 2023),
       "epo": run("202608_EPO_Inv_reg.7z", "202608_EPO_IPC.7z", "appln_id", 2018, 2022), "tokens": TOKENS}
(ROOT / "qa/audit2/out/regpat_unplaced_scan.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
