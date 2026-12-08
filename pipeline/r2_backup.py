"""Keep a private copy of data/raw/ in a Cloudflare R2 bucket (owner ruling O10, 2026-12-08).

The repository is public and leaves data/raw/ out (CLAUDE.md); some raw files hold personal data (the SNII
register names researchers, while the atlas stores counts only). This copies every file the manifest lists to a
private R2 bucket and proves each copy is byte-identical by downloading it again and comparing its SHA-256 with
data/manifest.json. Nothing here makes the bucket public.

Usage (from the repository root; needs the owner's `wrangler login` and R2 enabled on the account):
  python -m pipeline.r2_backup create   # create the private bucket (once)
  python -m pipeline.r2_backup push     # upload files that are new or changed since the last push
  python -m pipeline.r2_backup verify   # download every object and check its SHA-256 against the manifest
  python -m pipeline.r2_backup restore  # download every object into data/raw/ (for a fresh clone), checked

The record of what is in the bucket is data/r2_backup.json (committed: paths, hashes and dates, no data).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
BUCKET = "atlas-mx-raw"
RECORD = os.path.join(ROOT, "data", "r2_backup.json")
MANIFEST = os.path.join(ROOT, "data", "manifest.json")
EXTRA = ["data/manifest.json", "data/ISSUES.md"]  # small files that describe the raw set
NPX = "npx.cmd" if os.name == "nt" else "npx"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def wrangler(*args):
    r = subprocess.run([NPX, "wrangler", *args], cwd=WEB, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"wrangler {' '.join(args[:3])} failed:\n{(r.stdout + r.stderr)[-1500:]}")
    return r.stdout


def expected():
    """{repo-relative path: sha256} for every raw file in the manifest, plus the describing files."""
    with open(MANIFEST, encoding="utf-8") as fh:
        man = json.load(fh)["datasets"]
    out = {d["local_path"]: d["sha256"] for d in man if d.get("local_path", "").startswith("data/raw/")}
    missing = [p for p in out if not os.path.exists(os.path.join(ROOT, p))]
    if missing:
        raise SystemExit(f"{len(missing)} manifest files are not on disk, first: {missing[0]}")
    on_disk = {os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/")
               for d, _, fs in os.walk(os.path.join(ROOT, "data", "raw")) for f in fs}
    unlisted = sorted(on_disk - set(out))
    if unlisted:
        raise SystemExit(f"{len(unlisted)} files in data/raw/ have no manifest entry, first: {unlisted[0]}")
    for p in EXTRA:
        out[p] = sha256(os.path.join(ROOT, p))
    return out


def load_record():
    if os.path.exists(RECORD):
        with open(RECORD, encoding="utf-8") as fh:
            return json.load(fh)
    return {"bucket": BUCKET, "about": __doc__.split("Usage")[0].strip(), "objects": {}}


def save_record(rec):
    with open(RECORD, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)
        fh.write("\n")


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_checked(key, want, dest):
    """Download one object to dest and fail unless its SHA-256 is the expected one."""
    wrangler("r2", "object", "get", f"{BUCKET}/{key}", "--file", dest, "--remote")
    got = sha256(dest)
    if got != want:
        raise RuntimeError(f"{key}: SHA-256 {got[:12]} in R2, expected {want[:12]}")


def create():
    print(wrangler("r2", "bucket", "create", BUCKET).strip().splitlines()[-1])
    return 0


def push():
    want, rec = expected(), load_record()
    todo = [p for p, h in sorted(want.items()) if rec["objects"].get(p, {}).get("sha256") != h]
    print(f"{len(want)} files; {len(todo)} new or changed")
    for i, p in enumerate(todo, 1):
        size = os.path.getsize(os.path.join(ROOT, p))
        wrangler("r2", "object", "put", f"{BUCKET}/{p}", "--file", os.path.join(ROOT, p), "--remote")
        rec["objects"][p] = {"sha256": want[p], "bytes": size, "uploaded_at": now(), "verified_at": None}
        save_record(rec)
        print(f"  [{i}/{len(todo)}] {p} ({size / 1048576:.1f} MiB)")
    gone = sorted(set(rec["objects"]) - set(want))
    if gone:
        print(f"{len(gone)} objects in the record are no longer in the manifest (kept in R2): {gone[:3]}")
    return verify(only=todo)


def verify(only=None):
    want, rec = expected(), load_record()
    keys = sorted(only if only is not None else want)
    bad = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, p in enumerate(keys, 1):
            dest = os.path.join(tmp, "obj")
            try:
                get_checked(p, want[p], dest)
                rec["objects"].setdefault(p, {"sha256": want[p]})["verified_at"] = now()
                print(f"  ok [{i}/{len(keys)}] {p}")
            except RuntimeError as e:
                bad.append(str(e).splitlines()[0])
                print(f"  FAIL [{i}/{len(keys)}] {bad[-1]}")
            finally:
                if os.path.exists(dest):
                    os.remove(dest)
    rec["last_verify"] = {"at": now(), "checked": len(keys), "failed": len(bad)}
    save_record(rec)
    print(f"verified {len(keys) - len(bad)} of {len(keys)}" + (f"; {len(bad)} failed" if bad else ""))
    return 1 if bad else 0


def restore():
    want = expected_from_record()
    for i, (p, h) in enumerate(sorted(want.items()), 1):
        dest = os.path.join(ROOT, p)
        if os.path.exists(dest) and sha256(dest) == h:
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        part = dest + ".part"
        get_checked(p, h, part)
        shutil.move(part, dest)
        print(f"  restored [{i}/{len(want)}] {p}")
    return 0


def expected_from_record():
    rec = load_record()
    return {p: o["sha256"] for p, o in rec["objects"].items() if p.startswith("data/raw/")}


def main(argv=None):
    argv = argv or sys.argv[1:]
    step = argv[0] if argv else "push"
    return {"create": create, "push": push, "verify": verify, "restore": restore}[step]()


if __name__ == "__main__":
    raise SystemExit(main())
