r"""World Bank national benchmarks for Mexico (context only; never a subnational substitute).

Usage:  .venv\Scripts\python -m pipeline.sources.worldbank
"""
from pipeline.sources.fetch import download

INDICATORS = ["GB.XPD.RSDV.GD.ZS", "SP.POP.SCIE.RD.P6", "TX.VAL.TECH.MF.ZS", "NY.GDP.MKTP.CD", "SP.POP.TOTL",
              "IT.NET.USER.ZS"]


def main() -> int:
    ok = True
    for ind in INDICATORS:
        url = f"https://api.worldbank.org/v2/country/MX/indicator/{ind}?format=json&per_page=100&date=2010:2025"
        ok &= bool(download(url, f"worldbank/{ind}.json", worker="D", source="World Bank Open Data",
                            table_id=ind, data_year="2010-2025"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
