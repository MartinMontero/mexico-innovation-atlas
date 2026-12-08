"""Metropolis -> municipality crosswalk from *Metrópolis de México 2020* (SEDATU, CONAPO, INEGI; 2024 ed.).

No network. Reads data/raw/sedatu/MM2020_06022024.pdf and writes data/processed/metro/crosswalk.json.

* Each of the 92 metropolises has an annex table (``Cuadro A.xx.x.xx``) whose title gives its type and
  name. Its key (EE.T.NN) is the one the publication's other tables print before that name most often.
* Member municipalities are the annex table's rows that start with the five-digit INEGI key (EEMMM).
  The annex's printed table key is not used: the Los Cabos table carries La Paz's key (A.03.2.01).
* A key printed in two annex tables belongs to the first one: the PDF's hidden text layer repeats the
  Nogales row (26043) inside three Tamaulipas tables. Ignored repeats are listed in the output.
* Gates (from the publication's own text and SEDATU's release): 48 zonas metropolitanas with 345 municipalities, 22
  metrópolis municipales with 22, 22 zonas conurbadas with 54; 421 municipalities in all; no
  municipality in two metropolises; 8 interstate metropolises ("ocho conurbaciones interestatales").

Usage:  .venv\\Scripts\\python -m pipeline.builders.metro_crosswalk
"""
import json
import os
import re

from pipeline.sources.fetch import RAW, ROOT, sha256_file

PDF = os.path.join(RAW, "sedatu", "MM2020_06022024.pdf")
OUT = os.path.join(ROOT, "data", "processed", "metro", "crosswalk.json")
TYPES = {"1": ("ZM", "Zona metropolitana"), "2": ("MM", "Metrópoli municipal"), "3": ("ZC", "Zona conurbada")}
EXPECTED = {"ZM": (48, 345), "MM": (22, 22), "ZC": (22, 54)}
SUMMARY = re.compile(r"^(\d{2})\.([123])\.(\d{2}) (Zona metropolitana|Metrópoli municipal|Zona conurbada) de "
                     r"(.+?)\s+((?:\d{1,3}[ ,])*\d{1,3})\s*$")
TITLE = re.compile(r"^(Zona metropolitana|Metrópoli municipal|Zona conurbada) de (.+?): población, tasa")
MEMBER = re.compile(r"^(\d{5}) (\S.*)$")
HEADING = re.compile(r"^(\d{2})\.([123])\.(\d{2})\. (ZONA METROPOLITANA|METRÓPOLI MUNICIPAL|ZONA CONURBADA) DE (.+)$")


def pdf_text(path):
    import pypdf

    return [(p.extract_text() or "") for p in pypdf.PdfReader(path).pages]


def norm(s):
    return " ".join(s.split()).strip()


def parse(pages):
    lines = [norm(x) for t in pages for x in t.splitlines()]
    label_of = {v[1]: k for k, v in TYPES.items()}
    # 1. Every metropolis has an annex table; its title gives type and name.
    titles = []
    for ln in lines:
        t = TITLE.match(ln)
        if t and (t.group(1), norm(t.group(2))) not in titles:
            titles.append((t.group(1), norm(t.group(2))))
    # 2. Its key (EE.T.NN) is the one the publication's tables print before the name most often.
    metros = {}
    for label, name in titles:
        pat = re.compile(r"^(\d{2})\.(" + label_of[label] + r")\.(\d{2}) (?:" + label + r" de )?"
                         + re.escape(name) + r"(?=\s|$)")
        counts = {}
        for ln in lines:
            m = pat.match(ln)
            if m:
                k = ".".join(m.groups())
                counts[k] = counts.get(k, 0) + 1
        if not counts:
            raise RuntimeError(f"no key printed for {label} de {name}")
        mid = max(sorted(counts), key=lambda k: counts[k])
        if mid in metros:
            raise RuntimeError(f"key {mid} for both {metros[mid]['name']!r} and {name!r}")
        # "Zona metropolitana de la Ciudad de México": the article belongs to the phrase, not the name.
        display = name[3:] if name.startswith("la ") else name
        metros[mid] = {"metro_id": mid, "type": TYPES[label_of[label]][0], "type_label": label, "name": display,
                       "title_name": name, "state_key": mid[:2]}
    # 3. A metrópoli municipal whose annex table is an image (Nogales, 26.2.04, in the 2024 edition) is
    #    taken from its section heading; its single member is the one key of its state printed on the
    #    section's map page. A metrópoli municipal is one municipality by definition.
    fallback = {}
    for i, ln in enumerate(lines):
        h = HEADING.match(ln)
        if not h or h.group(2) != "2":
            continue
        mid = ".".join(h.group(1, 2, 3))
        if mid in metros:
            continue
        keys = sorted({x for x in lines[i + 1:i + 25] if re.fullmatch(r"\d{5}", x) and x[:2] == mid[:2]})
        if len(keys) != 1:
            raise RuntimeError(f"{mid}: no annex table and {len(keys)} candidate keys on its map page")
        name = " ".join(w.capitalize() if len(w) > 2 else w.lower() for w in h.group(5).split())
        metros[mid] = {"metro_id": mid, "type": "MM", "type_label": "Metrópoli municipal", "name": name,
                       "state_key": mid[:2], "member_source": "section map page (annex table not extractable)"}
        fallback[mid] = keys
    by_name = {(m["type_label"], m.get("title_name", m["name"])): m for m in metros.values()}
    members, cur = dict(fallback), None
    owner = {k[0]: mid for mid, k in fallback.items()}
    stray = []  # rows a hidden text layer repeats in a later table (26043 Nogales in three Tamaulipas tables)
    for ln in lines:
        if HEADING.match(ln):
            cur = None
            continue
        t = TITLE.match(ln)
        if t:
            cur = by_name[(t.group(1), norm(t.group(2)))]["metro_id"]
            members.setdefault(cur, [])
            continue
        if cur and (ln.startswith("1 El dato") or ln.startswith("Fuente")):
            cur = None
            continue
        if cur:
            m = MEMBER.match(ln)
            if m and m.group(1) not in owner:
                owner[m.group(1)] = cur
                members[cur].append(m.group(1))
            elif m and owner[m.group(1)] != cur:
                stray.append({"municipality": m.group(1), "kept_in": owner[m.group(1)], "also_printed_in": cur})
    for mid, rec in metros.items():
        rec["members"] = sorted(members.get(mid, []))
        rec["state_ids"] = sorted({c[:2] for c in rec["members"]})
    metros["_stray_rows"] = stray
    return metros


def check(metros):
    errors = []
    metros = {k: v for k, v in metros.items() if not k.startswith("_")}
    inter = [m for m in metros.values() if len(m["state_ids"]) > 1]
    if len(inter) != 8:  # the publication: "destacan ocho conurbaciones interestatales"
        errors.append(f"{len(inter)} interstate metropolises, expected 8 (Metrópolis de México 2020, ch. 3)")
    for code, (n_metro, n_mun) in EXPECTED.items():
        sel = [m for m in metros.values() if m["type"] == code]
        got = sum(len(m["members"]) for m in sel)
        if len(sel) != n_metro or got != n_mun:
            errors.append(f"{code}: {len(sel)} metros / {got} municipalities, expected {n_metro} / {n_mun}")
    seen = {}
    for m in metros.values():
        if not m["members"]:
            errors.append(f"{m['metro_id']} {m['name']} has no members")
        for c in m["members"]:
            if c in seen:
                errors.append(f"municipality {c} in {seen[c]} and {m['metro_id']}")
            seen[c] = m["metro_id"]
    if len(seen) != 421:
        errors.append(f"{len(seen)} municipalities, expected 421")
    return errors


def main() -> int:
    metros = parse(pdf_text(PDF))
    stray = metros.pop("_stray_rows")
    errors = check(metros)
    if errors:
        raise SystemExit("metro crosswalk failed its gates:\n  " + "\n  ".join(errors))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    out = {"source": "SEDATU, CONAPO, INEGI (2024). Metrópolis de México 2020.",
           "source_file": "data/raw/sedatu/MM2020_06022024.pdf", "source_sha256": sha256_file(PDF),
           "geo_vintage": "Metrópolis 2020 (municipal keys of the Marco Geoestadístico 2020)",
           "assignment_method": "whole municipalities, by INEGI key (EEMMM); a key printed in two annex "
                                "tables belongs to the first (later copies come from a hidden text layer)",
           "stray_rows_ignored": stray,
           "metros": sorted(metros.values(), key=lambda m: m["metro_id"])}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    inter = [m["name"] for m in metros.values() if len(m["state_ids"]) > 1]
    print(f"metro crosswalk: {len(metros)} metros, {sum(len(m['members']) for m in metros.values())} "
          f"municipalities; interstate: {', '.join(sorted(inter))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
