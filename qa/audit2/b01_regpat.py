"""Audit 2, step 1: OECD REGPAT (August 2026) Mexican inventor counts, re-derived from the raw 7z archives.

Streams each archive with Windows tar (bsdtar, reads 7z) into Python; nothing is extracted to disk.
For PCT: PCT_Inv_reg rows (pct_nbr, reg_code, ctry_code, reg_share, inv_share) joined to PCT_IPC on pct_nbr for
prio_year. For EPO: EPO_Inv_reg on appln_id joined to EPO_IPC on appln_id.
Collects every row whose ctry_code is MX or whose reg_code starts with ME (to detect inconsistencies).
Inventor names and addresses are never written out; only city strings of unplaced rows are tallied (place names).
Output: qa/audit2/out/regpat_counts.json
Run: .venv/Scripts/python -I -X utf8 qa/audit2/b01_regpat.py
"""
import collections, csv, io, json, pathlib, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parents[2]
D = ROOT / "data/raw/oecd/OECD_REGPAT_202608"
TAR = r"C:\Windows\System32\tar.exe"
OUT = ROOT / "qa/audit2/out/regpat_counts.json"
csv.field_size_limit(10**8)


def stream(name):
    p = subprocess.Popen([TAR, "-xOf", str(D / name)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return p, io.TextIOWrapper(p.stdout, encoding="utf-8-sig", errors="replace", newline="")


def inv_rows(name, key):
    """Return MX/ME rows and global row count."""
    p, f = stream(name)
    rd = csv.reader(f, delimiter="|", quotechar='"')
    h = next(rd)
    hi = {c: i for i, c in enumerate(h)}
    print(name, h, file=sys.stderr)
    rows, n, bad = [], 0, 0
    ncol = len(h)
    for r in rd:
        n += 1
        if len(r) != ncol:
            bad += 1
            continue
        cc, rc = r[hi["ctry_code"]], r[hi["reg_code"]]
        if cc == "MX" or rc.startswith("ME"):
            rows.append({"key": r[hi[key]], "reg": rc, "cc": cc, "rs": float(r[hi["reg_share"]]),
                         "is": float(r[hi["inv_share"]]), "city": r[hi["city"]],
                         "pid": r[hi["person_id"]] if "person_id" in hi else r[hi["inv_name"]]})
    p.wait()
    return rows, n, bad, h


def prio(name, keys):
    p, f = stream(name)
    h = f.readline().strip().split("|")
    print(name, h, file=sys.stderr)
    years = collections.defaultdict(set)
    allyear = collections.Counter()  # distinct keys per prio year, global (completeness profile)
    seen_last = None
    n = 0
    for line in f:
        n += 1
        k, py = line.split("|", 3)[:2]
        if k != seen_last:
            allyear[py] += 1  # file is sorted by key: count each key once per run
            seen_last = k
        if k in keys:
            years[k].add(py)
    p.wait()
    return years, allyear, n


def tally(rows, years, lo, hi_):
    by_state_year = collections.defaultdict(float)
    mx_year = collections.defaultdict(float)
    unplaced_year = collections.defaultdict(float)
    nojoin, multi = 0, 0
    nojoin_w = 0.0
    zzz_cities = collections.Counter()
    for r in rows:
        ys = years.get(r["key"])
        w = r["rs"] * r["is"]
        if not ys:
            nojoin += 1
            nojoin_w += w
            continue
        if len(ys) > 1:
            multi += 1
        y = int(min(ys))
        if r["cc"] != "MX":
            continue
        mx_year[y] += w
        reg = r["reg"]
        if reg.startswith("ME") and reg[2:4].isdigit() and reg != "MEZZZ":
            by_state_year[(reg[2:4], y)] += w
        else:
            unplaced_year[y] += w
            if lo <= y <= hi_:
                zzz_cities[r["city"].strip().upper()] += 1
    return by_state_year, mx_year, unplaced_year, nojoin, nojoin_w, multi, zzz_cities


def run(kind, inv, ipc, key, lo, hi_):
    t = time.time()
    rows, n, bad, h = inv_rows(inv, key)
    keys = {r["key"] for r in rows}
    years, allyear, nipc = prio(ipc, keys)
    bsy, mxy, uny, nojoin, nojoin_w, multi, zc = tally(rows, years, lo, hi_)
    regs = collections.Counter(r["reg"] for r in rows)
    incons = collections.Counter((r["cc"], r["reg"][:2]) for r in rows if (r["cc"] == "MX") != r["reg"].startswith("ME"))
    # duplicate rows (same key, person, region)
    dup = sum(c - 1 for c in collections.Counter((r["key"], r["pid"], r["reg"]) for r in rows).values() if c > 1)
    states = {f"{i:02d}": {} for i in range(1, 33)}
    for (s, y), v in bsy.items():
        states[s][str(y)] = v
    # all-years presence per state (for zero checks)
    rows_by_state_window = collections.Counter()
    rows_by_state_any = collections.Counter()
    for r in rows:
        if r["cc"] == "MX" and r["reg"].startswith("ME") and r["reg"] != "MEZZZ":
            s = r["reg"][2:4]
            rows_by_state_any[s] += 1
            ys = years.get(r["key"])
            if ys and lo <= int(min(ys)) <= hi_:
                rows_by_state_window[s] += 1
    res = {"kind": kind, "header": h, "inv_rows_total": n, "inv_rows_bad_width": bad, "mx_or_me_rows": len(rows),
           "ipc_rows_total": nipc, "keys": len(keys), "keys_without_prio_year": sum(1 for k in keys if k not in years),
           "rows_without_prio_year": nojoin, "weight_without_prio_year": nojoin_w,
           "rows_key_multi_prio_year": multi, "duplicate_rows_key_person_region": dup,
           "ctry_reg_inconsistent": {f"{a}|{b}": c for (a, b), c in incons.items()},
           "reg_codes": dict(regs.most_common()),
           "mx_weight_by_year": {str(k): v for k, v in sorted(mxy.items())},
           "unplaced_weight_by_year": {str(k): v for k, v in sorted(uny.items())},
           "global_keys_by_prio_year": {k: v for k, v in sorted(allyear.items()) if k.isdigit() and int(k) >= 2010},
           "state_year_weight": states, "rows_by_state_window": dict(rows_by_state_window),
           "rows_by_state_any_year": dict(rows_by_state_any),
           "unplaced_city_strings_in_window_top": zc.most_common(80), "window": [lo, hi_],
           "seconds": round(time.time() - t)}
    print(kind, "done", res["seconds"], "s", file=sys.stderr)
    return res


if __name__ == "__main__":
    out = {"pct": run("PCT", "202608_PCT_Inv_reg.7z", "202608_PCT_IPC.7z", "pct_nbr", 2019, 2023),
           "epo": run("EPO", "202608_EPO_Inv_reg.7z", "202608_EPO_IPC.7z", "appln_id", 2018, 2022)}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", OUT)
