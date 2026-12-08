r"""Builds the human review sheet for an Ask evaluation run (docs/GUIA_REVISION_ASK.md, MISSING_WORK O16).

For every answer the model SHOWED (got == "answer"), writes one row with the question, the answer text and the
full text of every entry the answer cites, taken from the corpus the run was indexed with. The reviewer fills in
the last three columns. Standard library only; no network.

Usage:  python qa/tools/ask_review_sheet.py qa/ask_eval_gemma-4-26b-a4b-it.json data/processed/chat/corpus.jsonl
Writes: qa/ask_review_<model>.csv (UTF-8 with BOM, so Excel opens accents correctly)
"""
import csv
import json
import os
import re
import sys


def main(argv) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    run_path, corpus_path = argv
    results = json.load(open(run_path, encoding="utf-8"))
    corpus = {}
    with open(corpus_path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                e = json.loads(line)
                corpus[e["id"]] = e
    model = re.sub(r"^ask_eval_|\.json$", "", os.path.basename(run_path))
    out = os.path.join(os.path.dirname(run_path), f"ask_review_{model}.csv")
    shown = missing = 0
    with open(out, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["n", "idioma", "pregunta", "respuesta mostrada", "fuente citada [n]: título",
                     "texto de la fuente citada", "cifras en la respuesta",
                     "¿Todas las cifras coinciden? (sí/no)", "¿Error de significado? (sí/no)", "comentario"])
        for n, r in enumerate(results, 1):
            if r.get("got") != "answer":
                continue
            shown += 1
            cited = [s["id"] for s in r.get("source_ids") or [] if s.get("cited")]
            titles, texts = [], []
            for k, sid in enumerate(cited, 1):
                e = corpus.get(sid)
                if e is None:
                    missing += 1
                    titles.append(f"[{k}] {sid} (NO ESTÁ EN ESTE CORPUS: use el de la misma fecha que la corrida)")
                    texts.append("")
                else:
                    titles.append(f"[{k}] {e['title']}")
                    texts.append(f"[{k}] {e['text']}")
            numbers = " · ".join(re.findall(r"\d[\d,.]*", r.get("text") or ""))
            w.writerow([n, r.get("lang"), r.get("q"), r.get("text"), "\n".join(titles), "\n\n".join(texts),
                        numbers, "", "", ""])
    print(f"{out}: {shown} answers shown; {missing} cited entries not found in {corpus_path}")
    return 0 if missing == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
