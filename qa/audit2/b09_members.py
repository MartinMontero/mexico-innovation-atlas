"""Audit 2 (adapted from audit-1 a03). Compare published metro members/types/states (web/public/data/regions.json) with the PDF re-parse (a02)."""
import json, pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
pdf = json.loads((ROOT / "qa/audit2/out/crosswalk_audit.json").read_text(encoding="utf-8"))
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
TYPE = {"1": "ZM", "2": "MM", "3": "ZC"}
res = {}
mism = []
for m in reg["cma"]:
    p = pdf.get(m["id"])
    pm = p["final_members"] if p else None
    ok = pm == sorted(m["members"])
    states = sorted({c[:2] for c in pm}) if pm else None
    tr = p.get("total_row") if p else None
    pop_pdf = None
    if tr:
        rest = re.sub(r"^\D+", "", tr)  # strip label
        nums = re.findall(r"(?:\d{1,3}(?: \d{3})+|\d+)(?:\.\d+)?", rest)
        # tokens: 1990 2000 2010 2020 pops (space-grouped integers) come first
        ints = [n for n in nums if "." not in n]
        if len(ints) >= 4:
            pop_pdf = int(ints[3].replace(" ", ""))
    r = {"name": m["name"], "members_match": ok, "pdf_members": pm, "pub_members": sorted(m["members"]),
         "type_match": TYPE[m["id"].split(".")[1]] == m["metro_type"],
         "cmatype_ok": (m["cmatype"] == "CA") == (m["metro_type"] == "ZC"),
         "states_match": states == sorted(m["pruids"]), "pdf_total_pop_2020": pop_pdf,
         "peer_set": m["peer_set"]}
    res[m["id"]] = r
    if not (ok and r["type_match"] and r["states_match"] and r["cmatype_ok"]):
        mism.append(m["id"])
(ROOT / "qa/audit2/out/members_check.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("metros:", len(res), "mismatches:", mism)
print("ZC with peer_set true:", [k for k, v in res.items() if k.split('.')[1] == '3' and v['peer_set']])
print("ZM/MM with peer_set false:", [k for k, v in res.items() if k.split('.')[1] != '3' and not v['peer_set']])
print("pdf pop parsed:", sum(1 for v in res.values() if v['pdf_total_pop_2020']))
print("interstate:", [ (k,v['name']) for k,v in res.items() if len(set(c[:2] for c in v['pdf_members']))>1])
