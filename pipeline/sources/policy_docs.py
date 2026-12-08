"""Ask the atlas: fetch the owner-approved policy documents (network).

Saves each approved page under data/raw/policy/<doc_id>/<lang>-<stem>.html and records it in the manifest;
pipeline.builders.policy_passages splits them into passages for the Ask corpus. Stops a document on any HTTP
error and logs it (CLAUDE.md rule 4); never substitutes text.

The approved list is EMPTY until the owner approves one (docs/CHAT.md "Policy documents"), as the Canadian
atlas's list was approved by its owner. Candidates to put to the owner, all federal and public:
  * Programa Especial de Humanidades, Ciencias, Tecnologías e Innovación (SECIHTI), as published in the DOF
  * Plan México, the federal industrial policy pages on gob.mx
  * SECIHTI pages for the SNII and the national laboratories
  * INEGI methodology pages for the Censos Económicos 2024, DENUE and the 2020 Census
Pages on repodatos.atdt.gob.mx refuse scripted clients; do not add them here.

Usage:  .venv\\Scripts\\python -m pipeline.sources.policy_docs
"""
import os
import re
import sys

from pipeline.sources.fetch import download, log_issue

WORKER = "P"
TERMS = "terms of the publishing site (Mexican federal government); reproduced with attribution"

# (doc_id, publisher, title, lang, url). Owner-approved entries only.
PAGES: list[tuple[str, str, str, str, str]] = []


def fetch_page(doc_id, publisher, title, lang, url):
    stem = re.sub(r"\.(html?|aspx)$", "", url.rstrip("/").split("/")[-1].lower())
    rel = f"policy/{doc_id}/{lang}-{re.sub(r'[^a-z0-9]+', '-', stem).strip('-')}.html"
    path = download(url, rel, worker=WORKER, source=f"{publisher}: {title}", table_id=doc_id,
                    notes=f"lang={lang}; licence={TERMS}")
    if path is None:
        log_issue(WORKER, publisher, url, "download failed; document skipped (no substitute)")
    return path


def main() -> int:
    if not PAGES:
        print("policy_docs: no owner-approved documents yet (docs/CHAT.md); nothing fetched")
        return 0
    for doc_id, publisher, title, lang, url in PAGES:
        fetch_page(doc_id, publisher, title, lang, url)
    return 0


if __name__ == "__main__":
    sys.exit(main())
