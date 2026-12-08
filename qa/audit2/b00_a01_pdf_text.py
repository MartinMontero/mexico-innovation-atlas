"""Dump the text of every page of the SEDATU Metrópolis de México 2020 PDF to qa/audit2/out/mm2020_pages.txt.
Independent audit script; reads data/raw directly. Run: .venv/Scripts/python -I qa/audit/a01_pdf_text.py"""
import sys, pathlib
from pypdf import PdfReader
ROOT = pathlib.Path(__file__).resolve().parents[2]
r = PdfReader(str(ROOT / "data/raw/sedatu/MM2020_06022024.pdf"))
if r.is_encrypted:
    r.decrypt("")
out = ROOT / "qa/audit2/out/mm2020_pages.txt"
with open(out, "w", encoding="utf-8") as f:
    for i, p in enumerate(r.pages):
        f.write(f"\n=====PAGE {i+1}=====\n")
        f.write(p.extract_text() or "")
print(len(r.pages), "pages ->", out)
