"""Run the Phase 1 workers (separate processes) and report.

    A geo         INEGI Marco Geoestadístico 2024, Metrópolis de México 2020 (PDF), CEC NALCMS 2020
    B population  CONAPO projections, INEGI ITER 2020
    C economy     INEGI PIBE, Censos Económicos 2024, DENUE
    D science     OpenAlex institutions with country_code MX
    E context     World Bank national indicators
then, once A is done: the metro crosswalk and boundaries (no network) and D's distinct-works counts, which
place institutions in those boundaries.

Usage:  .venv\\Scripts\\python -m pipeline.sources.run_phase1 [--skip-openalex] [--skip-denue]

Workers write to data/raw/ and share data/manifest.json through a lock file. Failures are logged to
data/ISSUES.md by each worker; nothing is substituted. Files the owner downloads in a browser are registered
separately with pipeline.sources.owner_files.
"""
import subprocess
import sys

from pipeline.sources.fetch import ROOT, prune_missing

WORKERS = {
    "A geo": ["-m", "pipeline.sources.mx_geo"],
    "B population": ["-m", "pipeline.sources.mx_population"],
    "C economy": ["-m", "pipeline.sources.mx_economy"],
    "D science (institutions)": ["-m", "pipeline.sources.mx_openalex", "institutions"],
    "E context": ["-m", "pipeline.sources.worldbank"],
}
AFTER_GEO = [
    ("crosswalk", ["-m", "pipeline.builders.metro_crosswalk"]),
    ("boundaries", ["-m", "pipeline.builders.mx_boundaries"]),
    ("D science (works)", ["-m", "pipeline.sources.mx_openalex", "works"]),
]


def run(name, args):
    p = subprocess.run([sys.executable, *args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(f"===== {name} (exit {p.returncode}) =====\n{p.stdout.strip()}\n")
    return p.returncode


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    skip_oa = "--skip-openalex" in argv
    procs = {}
    for name, args in WORKERS.items():
        if skip_oa and name.startswith("D"):
            continue
        extra = ["--skip-denue"] if name.startswith("C") and "--skip-denue" in argv else []
        procs[name] = subprocess.Popen([sys.executable, *args, *extra], cwd=ROOT,
                                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    codes = {}
    for name, p in procs.items():
        out, _ = p.communicate()
        codes[name] = p.returncode
        print(f"===== Worker {name} (exit {p.returncode}) =====\n{out.strip()}\n")
    if codes.get("A geo") == 0:
        for name, args in AFTER_GEO:
            if skip_oa and name.startswith("D"):
                continue
            codes[name] = run(name, args)
            if codes[name]:
                break
    dropped = prune_missing()
    if dropped:
        print(f"manifest: pruned {dropped} entries whose files are gone")
    print("summary:", ", ".join(f"{k}={'OK' if v == 0 else 'INCOMPLETE'}" for k, v in codes.items()))
    print("See data/ISSUES.md for every failure. Run pytest pipeline/verify next.")
    return 0 if all(v == 0 for v in codes.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
