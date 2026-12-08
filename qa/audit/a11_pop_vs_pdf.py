"""Cross-check: metro 2020 population summed from ITER (a09) vs the total row printed in the PDF annex table A."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
mc = json.loads((O / "members_check.json").read_text(encoding="utf-8"))
me = json.loads((O / "metros_check.json").read_text(encoding="utf-8"))["derived"]
bad, n = [], 0
for k, v in mc.items():
    if v["pdf_total_pop_2020"] is None:
        continue
    n += 1
    if v["pdf_total_pop_2020"] != me[k]["population"]:
        bad.append((k, v["name"], v["pdf_total_pop_2020"], me[k]["population"]))
print("compared", n, "mismatches", bad)
print("not parsed:", [k for k, v in mc.items() if v["pdf_total_pop_2020"] is None])
