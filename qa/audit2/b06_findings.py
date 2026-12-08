"""Audit 2, step 6: every number, extreme and ratio in web/public/data/findings.json from the auditor's own derived
values (qa/audit2/out/denominators_check.json), and the wording fixes for audit-1 M2, m2, m3, m4.
Output: qa/audit2/out/findings_check.json
Run: .venv/Scripts/python -I -X utf8 qa/audit2/b06_findings.py
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit2/out"
d = json.loads((O / "denominators_check.json").read_text(encoding="utf-8"))
st, me = d["derived_states"], d["derived_metros"]
reg = json.loads((ROOT / "web/public/data/regions.json").read_text(encoding="utf-8"))
name = {r["id"]: r["name"] for r in reg["cma"] + reg["er"]}
mtype = {r["id"]: r["metro_type"] for r in reg["cma"]}
fd = {f["id"]: f for f in json.loads((ROOT / "web/public/data/findings.json").read_text(encoding="utf-8"))}


def ext(key, peers):
    v = {k: x[key] for k, x in peers.items() if x.get(key) is not None}
    hi, lo = max(v, key=v.get), min(v, key=v.get)
    return hi, v[hi], lo, v[lo], v[hi] / v[lo]


peer = {k: v for k, v in me.items() if mtype[k] != "ZC"}
checks = []


def chk(fid, what, cond, detail):
    checks.append({"finding": fid, "check": what, "verdict": "PASS" if cond else "FAIL", "detail": detail})


def has(fid, lang, s):
    return s in fd[fid]["text"][lang] or s in fd[fid]["caveat"][lang]


g = ext("gdp_per_capita", st)
chk("gdp_per_capita_range", "extremes ids", fd["gdp_per_capita_range"]["highlight"]["ids"] == [g[0], g[2]], g)
for lang in ("es", "en"):
    chk("gdp_per_capita_range", f"max value {lang}", has("gdp_per_capita_range", lang, f"{round(g[1]):,}"), round(g[1]))
    chk("gdp_per_capita_range", f"min value {lang}", has("gdp_per_capita_range", lang, f"{round(g[3]):,}"), round(g[3]))
    chk("gdp_per_capita_range", f"ratio {lang}", has("gdp_per_capita_range", lang, f"{g[4]:.1f}"), round(g[4], 2))
    chk("gdp_per_capita_range", f"mining share {lang}", has("gdp_per_capita_range", lang, f"{st['04']['mining_share_vab_pct']:.1f}"),
        st["04"]["mining_share_vab_pct"])
chk("gdp_per_capita_range", "m2: vintage says revised", "revis" in fd["gdp_per_capita_range"]["text"]["en"] and "revis" in fd["gdp_per_capita_range"]["text"]["es"], fd["gdp_per_capita_range"]["text"]["en"])
g25 = sorted(st, key=lambda s: st[s]["_gdp2025P_pc"])
chk("gdp_per_capita_range", "info: 2025 preliminary max (not a failure)", True, (name[g25[-1]], round(st[g25[-1]]["_gdp2025P_pc"])))

k = ext("ki_business_locations_per_1k", peer)
chk("ki_density_range", "peer set size 70", len(peer) == 70, len(peer))
chk("ki_density_range", "extremes ids", fd["ki_density_range"]["highlight"]["ids"] == [k[0], k[2]], (k[0], name[k[0]], k[2], name[k[2]]))
for lang in ("es", "en"):
    chk("ki_density_range", f"max {lang}", has("ki_density_range", lang, f"{k[1]:.2f}"), round(k[1], 4))
    chk("ki_density_range", f"min {lang}", has("ki_density_range", lang, f"{k[3]:.2f}"), round(k[3], 4))
    chk("ki_density_range", f"ratio {lang}", has("ki_density_range", lang, f"{k[4]:.1f}"), round(k[4], 3))
chk("ki_density_range", "m4: metropolis wording", "metrópoli de Oaxaca" in fd["ki_density_range"]["text"]["es"] and "Oaxaca metropolis" in fd["ki_density_range"]["text"]["en"], "")
chk("ki_density_range", "m4: SCIAN 334 described beyond computers", "electr" in fd["ki_density_range"]["text"]["es"] and "electronic" in fd["ki_density_range"]["text"]["en"], "")
chk("ki_density_range", "year label pop 2023", "pop 2023" in fd["ki_density_range"]["year"], fd["ki_density_range"]["year"])

s = ext("science_works_per_100k", st)
chk("science_range", "extremes ids", fd["science_range"]["highlight"]["ids"] == [s[0], s[2]], (name[s[0]], name[s[2]]))
for lang in ("es", "en"):
    chk("science_range", f"max {lang}", has("science_range", lang, f"{round(s[1]):,}"), round(s[1], 2))
    chk("science_range", f"min {lang}", has("science_range", lang, f"{round(s[3])}"), round(s[3], 2))
cav = fd["science_range"]["caveat"]
chk("science_range", "M2: no 'counted through their campuses'", "planteles" not in cav["es"].split("varios planteles")[0] and "through their campuses" not in cav["en"], cav["en"])
chk("science_range", "M2: head-office rule stated", "head office" in cav["en"] and "sede" in cav["es"], "")
chk("science_range", "m3: lower bound stated", "lower bound" in cav["en"] and "mínimo" in cav["es"], "")

i = ext("household_internet_pct", st)
chk("internet_range", "extremes ids", fd["internet_range"]["highlight"]["ids"] == [i[0], i[2]], (name[i[0]], name[i[2]]))
for lang in ("es", "en"):
    chk("internet_range", f"max {lang}", has("internet_range", lang, f"{i[1]:.1f}"), round(i[1], 3))
    chk("internet_range", f"min {lang}", has("internet_range", lang, f"{i[3]:.1f}"), round(i[3], 3))

out = {"checks": checks, "extremes": {"gdp": g, "ki": k, "science": s, "internet": i}}
(O / "findings_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("checks", len(checks), "fails", sum(c["verdict"] != "PASS" for c in checks))
for c in checks:
    if c["verdict"] != "PASS" or c["check"].startswith("info"):
        print(c)
print(out["extremes"])
