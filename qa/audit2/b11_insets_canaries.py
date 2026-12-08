"""Audit 2 (adapted from audit-1 a20). Inset hex files: count vs meta, unique keys, labels present, biome codes valid, cd nests in pr.
Canary list (golden_benchmarks.json): name, type and states vs the PDF re-parse and the bundle; has_capital listing."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit2/out"
res = {}
for n in ("centro", "bajio", "noreste", "occidente"):
    h = json.loads((ROOT / f"web/public/data/hex_inset_{n}.json").read_text(encoding="utf-8")); C = h["columns"]; k = len(C["q"])
    res[n] = {"meta_count": h["meta"]["count"], "rows": k, "unique": len(set(zip(C["q"], C["r"]))),
              "missing_labels": sum(1 for i in range(k) if not (C["pr"][i] and C["cd"][i])),
              "cd_not_in_pr": sum(1 for i in range(k) if C["cd"][i][:2] != C["pr"][i]),
              "bad_biome": sum(1 for b in C["biome"] if b not in range(-1, 9)), "biome_missing": C["biome"].count(-1)}
gb = json.loads((ROOT / "pipeline/verify/golden_benchmarks.json").read_text(encoding="utf-8"))
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
xw = json.loads((O / "crosswalk_audit.json").read_text(encoding="utf-8"))
byname = {}
for r in reg["cma"]:
    byname.setdefault(r["name"], []).append(r)
can = []
for c in gb["canary_metros"]:
    rs = byname.get(c["name"], [])
    r = rs[0] if len(rs) == 1 else None
    pdf_states = sorted({m[:2] for m in xw[r["id"]]["final_members"]}) if r else None
    can.append({"name": c["name"], "id": r["id"] if r else None, "n_matches": len(rs), "type_golden": c["type"], "type_pub": r["metro_type"] if r else None,
                "states_golden": c["state_ids"], "states_pub": sorted(r["pruids"]) if r else None, "states_pdf": pdf_states,
                "has_capital_pub": r["has_capital"] if r else None,
                "ok": bool(r) and c["type"] == r["metro_type"] and sorted(c["state_ids"]) == sorted(r["pruids"]) == pdf_states})
res["canaries"] = can
res["has_capital_true"] = sorted(r["name"] + " " + r["id"] for r in reg["cma"] if r["has_capital"])
json.dump(res, open(O / "insets_canaries_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1))
