"""Fetch four economies and three WEO indicators, retaining only 2015–2024.

Run from any directory. Data from the IMF DataMapper, not a bulk API harvest.
Network required only to refresh cached public data; analyze.py works offline.
"""
from __future__ import annotations

import csv
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
COUNTRIES = {"COD": "RD Congo", "KEN": "Kenya", "RWA": "Rwanda", "ZMB": "Zambia"}
YEARS = tuple(range(2015, 2025))
INDICATORS = {
    "GGXWDG_NGDP": "gross_debt_pct_gdp",
    "GGXCNL_NGDP": "net_lending_pct_gdp",
    "PCPIPCH": "inflation_pct",
}
BASE = "https://www.imf.org/external/datamapper/api/v2"

def fetch(code: str):
    # Official documented query: indicator ID and selected economy IDs.
    url = f"{BASE}/{code}/COD/ZMB/RWA/KEN"
    with urlopen(url, timeout=40) as response:
        payload = json.load(response)
    metadata = payload["indicators"][code]
    if payload.get("api", {}).get("version") != "2" or metadata.get("dataset") != "WEO":
        raise ValueError(f"Unexpected source for {code}: {metadata}")
    # No projections in our historical analysis window.
    projection_year = int(metadata["projection-year"])
    if max(YEARS) >= projection_year:
        raise ValueError(f"{code}: selected window overlaps source projection period")
    extracted = {}
    for country in COUNTRIES:
        for year in YEARS:
            extracted[(country, year)] = payload["values"][code].get(country, {}).get(str(year))
    return code, {**metadata, "api_url": url, "projection-year": projection_year}, extracted

def main():
    data_dir = ROOT / "data"
    data_dir.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        responses = list(pool.map(fetch, INDICATORS))
    sources = {code: meta for code, meta, _ in responses}
    vintages = {m["source"] for m in sources.values()}
    if len(vintages) != 1:
        raise ValueError(f"Mixed WEO vintages: {vintages}")
    observations = {code: rows for code, _, rows in responses}
    rows = []
    for country, name in COUNTRIES.items():
        for year in YEARS:
            record = {"iso3": country, "country": name, "year": year}
            for code, field in INDICATORS.items():
                value = observations[code][(country, year)]
                record[field] = value
            rows.append(record)
    # Source values written unchanged; absent observations, if any, remain blank.
    path = data_dir / "weo_2015_2024.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    metadata = {
        "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": next(iter(vintages)),
        "dataset_url": "https://www.imf.org/external/datamapper/datasets/WEO",
        "api_docs_url": "https://www.imf.org/external/datamapper/api/help",
        "terms_url": "https://www.imf.org/en/About/copyright-and-terms",
        "scope": {"countries": COUNTRIES, "start_year": min(YEARS), "end_year": max(YEARS)},
        "indicators": sources,
        "transformation": "Selected economy-year-indicator subset; source numeric values unmodified.",
        "note": "Historical values may be staff estimates and subsequently revised. Educational analysis, not IMF endorsement or investment advice."
    }
    (data_dir / "sources.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Wrote {len(rows)} economy-year rows | {len(rows)*len(INDICATORS)} indicator cells | {metadata['source']}")
if __name__ == "__main__":
    main()
