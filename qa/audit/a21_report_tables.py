"""Builds the markdown tables for qa/VERIFICATION_REPORT.md from the audit outputs (qa/audit/out/*.json) and counts
checks. Writes qa/audit/out/report_tables.md."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
O = ROOT / "qa/audit/out"
L = lambda n: json.loads((O / n).read_text(encoding="utf-8"))
mc = L("metros_check.json"); sc = L("states_check.json"); mem = L("members_check.json")
CANARY = ["19.1.01", "14.1.01", "09.1.01", "02.1.01", "31.1.01", "11.1.02", "21.1.01", "22.1.01", "26.2.03", "08.2.03",
          "23.1.01", "20.1.01", "07.1.02", "03.2.01", "05.1.01", "28.1.02"]
PICKS = ["15.1.01", "05.1.04", "08.1.01", "24.1.01", "16.1.02", "25.2.01", "02.2.02", "14.1.02", "11.3.05", "13.3.03"]
def f(v, k):
    if v is None: return "N/A"
    if isinstance(v, float) and k in ("population", "business_locations", "member_municipalities", "science_works_2021_2025", "ai_works_2021_2025"): v = int(round(v))
    if isinstance(v, int): return f"{v:,}"
    if k in ("vacb_per_worker",): return f"{v:,.0f}"
    if k in ("vacb_mmxn",): return f"{v:,.1f}"
    if k in ("ki_business_locations_per_1k", "large_employer_locations_per_10k"): return f"{v:.3f}"
    return f"{v:.2f}"
rows = {(r["id"], r["metric"]): r for r in mc["rows"]}
METRICS = ["member_municipalities", "population", "household_internet_pct", "business_locations", "business_locations_per_1k",
           "ki_business_locations_per_1k", "vacb_mmxn", "vacb_per_worker", "large_employer_locations_per_10k",
           "science_works_2021_2025", "science_top10_share_pct", "ai_works_2021_2025", "ai_works_share_pct"]
out = []
for title, ids in (("Canary metros (16, golden_benchmarks.json)", CANARY), ("Auditor-picked metros (10)", PICKS)):
    out.append(f"\n#### {title}\n")
    out.append("| Metro (id, type) | Members PDF = published | Metric | Published | Re-derived | Verdict |")
    out.append("|---|---|---|---|---|---|")
    for mid in ids:
        mm = mem[mid]
        first = True
        for k in METRICS:
            r = rows[(mid, k)]
            lab = f"{r['name']} ({mid}, {r['type']})" if first else ""
            memtxt = (("yes, " + str(len(mm["pdf_members"])) + ": " + ", ".join(mm["pdf_members"])) if mm["members_match"] else "NO") if first else ""
            out.append(f"| {lab} | {memtxt} | {k} | {f(r['published'], k)} | {f(r['rederived'], k)} | {r['verdict']} |")
            first = False
srow = {(r["level"], r["id"], r["metric"]): r for r in sc["rows"]}
SM = [("gdp_mmxn", "GDP 2024 MMXN"), ("population", "CONAPO 2025"), ("gdp_per_capita", "GDP/person 2024"), ("mining_share_vab_pct", "Mining % VAB"),
      ("science_works_per_100k", "Works/100k"), ("household_internet_pct", "Internet %"), ("business_locations_per_1k", "Units/1k"),
      ("ki_business_locations_per_1k", "KI/1k"), ("large_employer_locations_per_10k", "101+/10k"), ("vacb_per_worker", "VACB/worker")]
out.append("\n#### All 32 states (level er; pr carries the same GDP, population and mining values, also checked)\n")
out.append("Each cell is published / re-derived (re-derived rounded the same way). Verdict counts every er and pr metric compared for the state.\n")
out.append("| State | " + " | ".join(t for _, t in SM) + " | Verdict |")
out.append("|---|" + "---|" * (len(SM) + 1))
for sid in sorted({r["id"] for r in sc["rows"]}):
    cells = []
    for k, _ in SM:
        r = srow[("er", sid, k)]
        cells.append(f"{f(r['published'], k)} / {f(r['rederived'], k)}")
    n = [r for r in sc["rows"] if r["id"] == sid]
    v = "PASS" if all(r["verdict"] == "PASS" for r in n) else "FAIL"
    out.append(f"| {n[0]['name']} ({sid}) | " + " | ".join(cells) + f" | {v} ({len(n)} checks) |")
counts = {
    "metro metric comparisons (92 metros x 13)": len(mc["rows"]),
    "state metric comparisons (er + pr)": len(sc["rows"]),
    "metro membership/type/states/peer-set (92 x 4)": 92 * 4,
    "metro 2020 population vs PDF total row": 86,
}
for k, v in (("hex", L("hex_check.json")), ("scores", L("scores_check.json"))):
    pass
out.append("\n#### Check counts\n")
for k, v in counts.items():
    out.append(f"- {k}: {v}")
out.append(f"- metro comparisons failing: {sum(1 for r in mc['rows'] if r['verdict'] != 'PASS')}; state comparisons failing: {sum(1 for r in sc['rows'] if r['verdict'] != 'PASS')}")
(O / "report_tables.md").write_text("\n".join(out), encoding="utf-8")
print(sum(counts.values()), "comparisons; written", O / "report_tables.md")
