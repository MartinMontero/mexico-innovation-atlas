"""Run every Phase 3 builder in order (no network).

    metro_crosswalk -> mx_boundaries -> hexgrid -> regpat -> impi -> secihti_funding -> owner_inputs -> metrics -> score_pipeline -> findings -> emit (+ validator)
    -> preservation -> chat_corpus

Inputs are the files Phase 1 saved in data/raw/ (pipeline.sources.run_phase1). Sources the owner must
download in a browser (SNII, SECIHTI funding, CONAPO municipal projections, OECD REGPAT) are optional:
without them the metrics they feed stay "blocked" and their layers stay off (data/ISSUES.md).

Usage:  .venv\\Scripts\\python -m pipeline.builders.run_phase3
"""
import sys

from pipeline.builders import (chat_corpus, emit, findings, hexgrid, metrics, metro_crosswalk, mx_boundaries,
                               impi, owner_inputs, preservation, regpat, score_pipeline, secihti_funding)

STEPS = [("metro_crosswalk", metro_crosswalk.main), ("mx_boundaries", mx_boundaries.main),
         ("hexgrid", hexgrid.main), ("regpat", regpat.main), ("impi", impi.main),
         ("secihti_funding", secihti_funding.main), ("owner_inputs", owner_inputs.main),
         ("metrics", metrics.main), ("score_pipeline", score_pipeline.main),
         ("findings", findings.main), ("emit", emit.main), ("preservation", preservation.main),
         ("chat_corpus", chat_corpus.main)]


def main() -> int:
    for name, fn in STEPS:
        print(f"== {name}")
        code = fn()
        if code:
            print(f"!! {name} failed with exit code {code}")
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
