"""Shared download helper for every Phase 1 worker.

Every request:
  * sends a descriptive custom User-Agent (StatCan blocks Python's default),
  * records URL, HTTP status, SHA-256, size, vintage and fetch time in
    data/manifest.json,
  * logs failures to data/ISSUES.md instead of raising silently.

Standard library only.
"""
import datetime as _dt
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

# Verify TLS against the operating system trust store (some government hosts, e.g.
# opic-cipo.ca, omit an intermediate certificate that the OS store can resolve).
# Verification stays ON; this only changes which trust store is used.
try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:  # pragma: no cover - requirements.txt pins it
    pass

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW = os.path.join(ROOT, "data", "raw")
MANIFEST = os.path.join(ROOT, "data", "manifest.json")
ISSUES = os.path.join(ROOT, "data", "ISSUES.md")
LOCK = MANIFEST + ".lock"

USER_AGENT = "mexico-innovation-atlas/0.1 (open-data research pipeline; python-urllib)"


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


class _Lock:
    """Cross-process lock via an exclusive lock file (workers run in parallel)."""

    def __enter__(self):
        deadline = time.time() + 60
        while True:
            try:
                self.fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                return self
            except FileExistsError:
                if time.time() > deadline:
                    raise TimeoutError(f"could not acquire {LOCK}")
                time.sleep(0.1)

    def __exit__(self, *exc):
        os.close(self.fd)
        os.remove(LOCK)


def _load_manifest() -> dict:
    try:
        with open(MANIFEST, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except FileNotFoundError:
        return {"schema_version": 1, "datasets": []}


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def record(entry: dict) -> None:
    """Upsert a manifest entry keyed by local_path. Every entry gets a sha256 (Phase 2 finding F4)."""
    local = os.path.join(ROOT, entry.get("local_path", ""))
    if not entry.get("sha256") and os.path.isfile(local):
        entry["sha256"] = sha256_file(local)
        entry["bytes"] = os.path.getsize(local)
    with _Lock():
        man = _load_manifest()
        man["datasets"] = [d for d in man["datasets"] if d.get("local_path") != entry.get("local_path")]
        man["datasets"].append(entry)
        man["datasets"].sort(key=lambda d: d.get("local_path", ""))
        tmp = MANIFEST + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(man, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, MANIFEST)


def backfill_hashes() -> int:
    """Add sha256/bytes to manifest entries that lack them. Returns how many were filled."""
    with _Lock():
        man = _load_manifest()
        n = 0
        for d in man["datasets"]:
            p = os.path.join(ROOT, d.get("local_path", ""))
            if not d.get("sha256") and os.path.isfile(p):
                d["sha256"], d["bytes"], n = sha256_file(p), os.path.getsize(p), n + 1
        tmp = MANIFEST + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(man, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, MANIFEST)
    return n


def prune_missing() -> int:
    """Drop manifest entries whose local file no longer exists. Returns how many were dropped."""
    with _Lock():
        man = _load_manifest()
        keep = [d for d in man["datasets"] if os.path.exists(os.path.join(ROOT, d.get("local_path", "")))]
        dropped = len(man["datasets"]) - len(keep)
        man["datasets"] = keep
        tmp = MANIFEST + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(man, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(tmp, MANIFEST)
    return dropped


def log_issue(worker: str, source: str, url: str, problem: str) -> None:
    with _Lock():
        with open(ISSUES, "a", encoding="utf-8") as fh:
            fh.write(f"\n- **{now_iso()} · {worker} · {source}**: {problem}  \n  URL: `{url}`\n")


def request(url: str, data: bytes = None, headers: dict = None, timeout: int = 120):
    hdrs = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    return urllib.request.urlopen(req, timeout=timeout)


def get_json(url: str, data=None, headers=None, timeout: int = 120):
    body = json.dumps(data).encode() if data is not None else None
    h = {"Content-Type": "application/json"} if body else {}
    h.update(headers or {})
    with request(url, data=body, headers=h, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def download(url: str, rel_path: str, *, worker: str, source: str, table_id: str = None,
             data_year=None, is_estimated: bool = False, notes: str = None,
             retries: int = 3, timeout: int = 300, headers: dict = None) -> str:
    """Download url to data/raw/<rel_path>. Returns local path, or None on failure."""
    dest = os.path.join(RAW, rel_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    last_err = None
    for attempt in range(1, retries + 1):
        try:
            sha = hashlib.sha256()
            size = 0
            with request(url, headers=headers, timeout=timeout) as resp, open(dest + ".part", "wb") as out:
                status = resp.status
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    sha.update(chunk)
                    out.write(chunk)
                    size += len(chunk)
            os.replace(dest + ".part", dest)
            record({
                "local_path": "data/raw/" + rel_path.replace("\\", "/"),
                "source": source,
                "source_url": url,
                "table_id": table_id,
                "data_year": data_year,
                "fetched_at": now_iso(),
                "http_status": status,
                "sha256": sha.hexdigest(),
                "bytes": size,
                "is_estimated": is_estimated,
                "worker": worker,
                "notes": notes,
            })
            return dest
        except urllib.error.HTTPError as exc:
            last_err = f"HTTP {exc.code} {exc.reason}"
            if exc.code in (401, 403, 404):
                break
        except Exception as exc:  # network errors, timeouts
            last_err = f"{type(exc).__name__}: {exc}"
        time.sleep(2 * attempt)
    if os.path.exists(dest + ".part"):
        os.remove(dest + ".part")
    log_issue(worker, source, url, f"download failed after retries ({last_err})")
    return None


# ---------------------------------------------------------------------------
# Remote ZIP members (Mexico): INEGI's Marco Geoestadístico 2024 is a 3.3 GB
# archive and CEC's land cover a 264 MB one. Only the members the atlas needs
# are read, through HTTP range requests on the official URL. The manifest
# records the archive URL, the member name, its byte range and the member's
# own SHA-256, so the provenance stays the official file.
# ---------------------------------------------------------------------------
import struct as _struct
import zlib as _zlib


def _range(url: str, start: int, end: int, timeout: int = 600) -> bytes:
    with request(url, headers={"Range": f"bytes={start}-{end}"}, timeout=timeout) as resp:
        if resp.status != 206:
            raise RuntimeError(f"server ignored the Range header (HTTP {resp.status})")
        return resp.read()


def remote_zip_index(url: str) -> dict:
    """Return {member_name: (local_header_offset, compressed_size, method)} read from the central directory."""
    with request(url, headers={"Range": "bytes=0-0"}, timeout=120) as resp:
        cr = resp.headers.get("Content-Range")
        if resp.status != 206 or not cr:
            raise RuntimeError(f"no range support (HTTP {resp.status})")
        size = int(cr.split("/")[1])
    tail = _range(url, max(0, size - 70000), size - 1)
    i = tail.rfind(b"PK\x05\x06")
    if i < 0:
        raise RuntimeError("end of central directory not found")
    j = tail.rfind(b"PK\x06\x06")
    if j >= 0:
        cd_size, cd_off = _struct.unpack("<QQ", tail[j + 40:j + 56])
    else:
        cd_size, cd_off = _struct.unpack("<II", tail[i + 12:i + 20])
    cd = _range(url, cd_off, cd_off + cd_size - 1)
    out, p = {}, 0
    while p < len(cd) and cd[p:p + 4] == b"PK\x01\x02":
        method = _struct.unpack("<H", cd[p + 10:p + 12])[0]
        csz, usz = _struct.unpack("<II", cd[p + 20:p + 28])
        n, e, c = _struct.unpack("<HHH", cd[p + 28:p + 34])
        off = _struct.unpack("<I", cd[p + 42:p + 46])[0]
        name = cd[p + 46:p + 46 + n].decode("utf-8" if cd[p + 8] & 0x08 or True else "cp437", errors="replace")
        extra = cd[p + 46 + n:p + 46 + n + e]
        q = 0  # zip64 extra field carries the real sizes/offset
        while q + 4 <= len(extra):
            hid, hl = _struct.unpack("<HH", extra[q:q + 4])
            if hid == 1:
                vals, k = extra[q + 4:q + 4 + hl], 0
                if usz == 0xFFFFFFFF:
                    usz = _struct.unpack("<Q", vals[k:k + 8])[0]; k += 8
                if csz == 0xFFFFFFFF:
                    csz = _struct.unpack("<Q", vals[k:k + 8])[0]; k += 8
                if off == 0xFFFFFFFF:
                    off = _struct.unpack("<Q", vals[k:k + 8])[0]
            q += 4 + hl
        out[name] = (off, csz, method)
        p += 46 + n + e + c
    return out


def download_zip_member(url: str, member: str, rel_path: str, *, worker: str, source: str,
                        table_id: str = None, data_year=None, notes: str = None, index: dict = None) -> str:
    """Extract one member of a remote ZIP into data/raw/<rel_path> using range requests."""
    dest = os.path.join(RAW, rel_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        idx = index or remote_zip_index(url)
        off, csz, method = idx[member]
        head = _range(url, off, off + 29)
        n, e = _struct.unpack("<HH", head[26:30])
        start = off + 30 + n + e
        sha, size = hashlib.sha256(), 0
        dec = _zlib.decompressobj(-15) if method == 8 else None
        if method not in (0, 8):
            raise RuntimeError(f"unsupported compression method {method}")
        step = 32 << 20
        with open(dest + ".part", "wb") as out:
            pos = start
            while pos < start + csz:
                chunk = _range(url, pos, min(pos + step, start + csz) - 1)
                pos += len(chunk)
                data = dec.decompress(chunk) if dec else chunk
                sha.update(data); out.write(data); size += len(data)
            if dec:
                data = dec.flush(); sha.update(data); out.write(data); size += len(data)
        os.replace(dest + ".part", dest)
        record({"local_path": "data/raw/" + rel_path.replace("\\", "/"), "source": source, "source_url": url,
                "zip_member": member, "byte_range": [start, start + csz - 1], "table_id": table_id,
                "data_year": data_year, "fetched_at": now_iso(), "http_status": 206, "sha256": sha.hexdigest(),
                "bytes": size, "is_estimated": False, "worker": worker, "notes": notes})
        return dest
    except Exception as exc:
        if os.path.exists(dest + ".part"):
            os.remove(dest + ".part")
        log_issue(worker, source, url, f"zip member {member!r} failed ({type(exc).__name__}: {exc})")
        return None


def is_zip(path: str) -> bool:
    """INEGI answers HTTP 200 with an HTML page for missing files; check the magic bytes."""
    with open(path, "rb") as fh:
        return fh.read(2) == b"PK"
