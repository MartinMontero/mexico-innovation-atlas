"""Independent re-parse of metro membership from the SEDATU/CONAPO/INEGI PDF *Metrópolis de México 2020*.
Reads qa/audit2/out/mm2020_pages.txt (from a01). For every metro id it collects the 5-digit municipal codes listed in
annex tables A.<id> (population) and B.<id> (incorporation criteria), the metro 2020 population printed on the A table's
total row, and the municipality counts in Cuadro 4.1. Writes qa/audit2/out/crosswalk_audit.json."""
import re, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
txt = (ROOT / "qa/audit2/out/mm2020_pages.txt").read_text(encoding="utf-8")
lines = txt.splitlines()
head = re.compile(r"^Cuadro ([AB])\.(\d\d\.\d\.\d\d)\.")
row = re.compile(r"^(\d{5}) (\S.*)$")
res = {}
cur = None
for ln in lines:
    m = head.match(ln.strip())
    if m:
        cur = (m.group(1), m.group(2)); continue
    if cur is None:
        continue
    s = ln.strip()
    if s.startswith("1 El dato") or s.startswith("Fuente:") or s.startswith("=====PAGE"):
        if not s.startswith("=====PAGE"):
            cur = None
        continue
    r = row.match(s)
    if r:
        d = res.setdefault(cur[1], {"A": [], "B": [], "pop2020_A_rows": {}, "total_pop_2020": None})
        code = r.group(1)
        if code not in d[cur[0]]:
            d[cur[0]].append(code)
        if cur[0] == "A":
            # four population columns 1990..2020 then 3 rates then area then DMU; numbers use space thousands sep.
            nums = re.findall(r"(?:N\.A\.|-?\d{1,3}(?: \d{3})*(?:\.\d+)?)", r.group(2))
            d["pop2020_A_rows"][code] = r.group(2)
    elif cur[0] == "A" and re.match(r"^(Zona metropolitana|Metrópoli municipal|Zona conurbada) de ", s):
        d = res.setdefault(cur[1], {"A": [], "B": [], "pop2020_A_rows": {}, "total_pop_2020": None})
        d["total_row"] = s
# Cuadro 4.1 style rows: id name state(s) total central exterior type
summ = {}
joined = re.sub(r"\n(?!\d\d\.\d\.\d\d )", " ", txt)
for m in re.finditer(r"(\d\d\.\d\.\d\d) ([^\n]+?) (\d+) (\d+) (\d+) (Intermunicipal|Interestatal|Intramunicipal|—|-)", joined):
    summ.setdefault(m.group(1), {"desc": m.group(2), "n_total": int(m.group(3)), "n_central": int(m.group(4)), "n_ext": int(m.group(5)), "type": m.group(6)})
out = {}
for mid in sorted(set(res) | set(summ)):
    d = res.get(mid, {"A": [], "B": []})
    members = sorted(set(d["A"]) | set(d["B"]))
    out[mid] = {"members": members, "A": sorted(d["A"]), "B": sorted(d["B"]), "total_row": d.get("total_row"),
                "table41": summ.get(mid)}
(ROOT / "qa/audit2/out/crosswalk_audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
n = sum(len(v["members"]) for v in out.values())
print(len(out), "metros;", n, "member rows;", sum(1 for v in out.values() if v["table41"]), "with table 4.1 rows")
bad = [k for k, v in out.items() if v["table41"] and v["table41"]["n_total"] != len(v["members"])]
print("count mismatch vs table 4.1:", bad)
print("A!=B:", [k for k, v in out.items() if v["A"] and v["B"] and v["A"] != v["B"]])

# ---- reconciliation (documented PDF defects) ----
# 1. The Ensenada B table is printed with the heading "Cuadro B.02.1.01" (Tijuana's id): B-only codes are not trusted.
# 2. The A tables of 28.2.03, 28.2.04, 28.2.05 carry a stray "26043 Nogales" row that is not in their B tables,
#    Cuadro 4.1 counts, or total rows.
# Rule: members = A ∩ B when both exist and |A ∩ B| == Cuadro 4.1 total; else the side whose size equals the total.
final = {}
flags = {}
for mid, v in out.items():
    n = v["table41"]["n_total"] if v["table41"] else None
    A, B = set(v["A"]), set(v["B"])
    if A and B and len(A & B) == n:
        m = A & B
    elif len(A) == n:
        m = A
    elif len(B) == n:
        m = B
    else:
        m = A | B
        flags[mid] = "unresolved"
    if (A | B) != m:
        flags[mid] = f"dropped {sorted((A | B) - m)}"
    total = None
    if v.get("total_row"):
        nums = re.findall(r"\d{1,3}(?: \d{3})+|\d+", v["total_row"].split(" de ", 1)[1])
    final[mid] = sorted(m)
    # 2020 pop on the total row is the 4th population figure
    tr = v.get("total_row")
    if tr:
        body = tr.split(":")[0]
        toks = re.findall(r"(?<!\S)(\d{1,3}(?: \d{3})*)(?=\s|$)", re.sub(r"^.*? de [^\d]+", "", tr))
    out[mid]["final_members"] = sorted(m)
(ROOT / "qa/audit2/out/crosswalk_audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("reconciliation flags:", flags)
print("final member count:", sum(len(x) for x in final.values()))
