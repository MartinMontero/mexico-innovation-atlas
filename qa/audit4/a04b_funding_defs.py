"""SECIHTI funding: (1) does the state change between the 2022 table (state where carried out) and the 2023 table
(beneficiary's state) for the same project? (2) the PDF cross-check in inputs/secihti_funding_audit.json."""
import csv
import json
import pathlib
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import pypdf

from a04_funding import T, amt, classify, pid  # noqa: E402  (this audit's own code, not pipeline/)
from common import PROC, RAW, jdump, jload

res = {}
F = RAW / "secihti/funding"
rows = {y: list(csv.DictReader(open(F / T[y][0], encoding="utf-8-sig", newline=""))) for y in T}


def states_of(y):
    f, sc, ac, ic, stc = T[y]
    d = defaultdict(set)
    for r in rows[y]:
        d[pid(r[ic])].add(classify(r[sc])[1])
    return d


s22, s23 = states_of(2022), states_of(2023)
f, sc, ac, ic, stc = T[2023]
same = diff = only23 = 0.0
pairs = Counter()
for r in rows[2023]:
    a = amt(r[ac])
    p = pid(r[ic])
    k23 = classify(r[sc])[1]
    if p not in s22:
        only23 += a
        continue
    k22 = s22[p] - {None}
    if not k22 or k23 is None:
        continue
    if k23 in k22:
        same += a
    else:
        diff += a
        pairs[(sorted(k22)[0], k23)] += a
res["2023_amount_of_projects_also_in_2022"] = round(same + diff, 2)
res["state_same_in_2022_and_2023_amount"] = round(same, 2)
res["state_differs_amount"] = round(diff, 2)
res["state_differs_share_pct"] = round(100 * diff / (same + diff), 2) if same + diff else None
res["top_differing_pairs_2022dev_to_2023benef"] = [(a, b, round(v, 2)) for (a, b), v in pairs.most_common(10)]

# --- PDF cross-check --------------------------------------------------------------------------------------
ids = defaultdict(dict)
for y in T:
    f, sc, ac, ic, stc = T[y]
    for r in rows[y]:
        ids[pid(r[ic])][y] = ids[pid(r[ic])].get(y, 0.0) + amt(r[ac])
pat = re.compile(r"(C-\d+/20\d\d|FOP\d+-20\d\d-\d+|\b\d{6}\b)")
pub = {x["file"]: x for x in jload(PROC / "inputs/secihti_funding_audit.json")["pdf_lists"]}
out = []
for name in ("Proyectos_CRIP_2022-2024.pdf", "Proyectos_DGSNIC_2026.pdf"):
    text = " ".join(" ".join((p.extract_text() or "").split()) for p in pypdf.PdfReader(RAW / "secihti/pdf" / name).pages)
    found = sorted(set(pat.findall(text)))
    mine = {p: {str(y): round(v, 2) for y, v in sorted(ids.get(p, {}).items())} for p in found}
    theirs = {x["project"]: {str(y): v for y, v in x["paid_in_tables"].items()} for x in pub[name].get("projects", [])}
    out.append({"file": name, "ids_found_by_auditor": found, "auditor_lookup": mine,
                "published_ids": sorted(theirs), "ids_only_auditor": sorted(set(found) - set(theirs)),
                "ids_only_published": sorted(set(theirs) - set(found)),
                "lookup_disagreements": {p: (mine.get(p), theirs.get(p)) for p in set(found) & set(theirs) if mine.get(p) != theirs.get(p)}})
res["pdf"] = out
print(json.dumps(res, ensure_ascii=False, indent=1)[:6000])
jdump(res, "a04b_funding_defs.json")
