#!/usr/bin/env python3
"""CVE dataset sync for InfraMap01.

Builds data/cve-dataset.json from the CISA KEV catalogue enriched with EPSS and
NVD CVSS, filtered to the vendors in the estate's scope.

    python3 code/cve_sync.py --csv /path/to/epss_kev_nvd.csv   # from a local copy
    python3 code/cve_sync.py                                    # fetch the mirror

The snapshot is pinned: its date, counts and sha256 go into the file, and the
manifest picks the file up. At run time a tool re-runs this to move to the
latest baseline and records the new date.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

MIRROR = "https://raw.githubusercontent.com/jgamblin/KEV_EPSS/main/epss_kev_nvd.csv"

# Vendors in scope: the estate's OS families, its apps, its edge and its cloud.
SCOPE = [
    "Microsoft", "Google", "Android", "Linux", "Mozilla", "Adobe",
    "Fortinet", "SonicWall", "Palo Alto Networks", "Cisco", "Ivanti",
    "Citrix", "VMware", "Apache", "OpenSSL", "Oracle", "Red Hat",
]

SOURCES = [
    {"name": "CISA Known Exploited Vulnerabilities", "url": "https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
     "role": "exploited-in-the-wild catalogue"},
    {"name": "FIRST EPSS", "url": "https://api.first.org/data/v1/epss",
     "role": "exploitation probability score"},
    {"name": "NVD CVSS", "url": "https://nvd.nist.gov/",
     "role": "severity score"},
]


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "InfraMap01 cve_sync"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def build(text: str, dataset_date: str) -> dict:
    rows = list(csv.DictReader(io.StringIO(text)))
    scope = set(SCOPE)
    entries = []
    for r in rows:
        if r.get("Vendor") not in scope:
            continue
        desc = (r.get("Description") or "").strip()
        if len(desc) > 220:
            desc = desc[:217].rstrip() + "..."
        entries.append({
            "cve": r["CVE"],
            "vendor": r.get("Vendor", ""),
            "product": r.get("Product", ""),
            "cvss3": float(r["CVSS3"]) if r.get("CVSS3") else None,
            "epss": float(r["EPSS"]) if r.get("EPSS") else None,
            "epss_percentile": float(r["EPSS Percentile"]) if r.get("EPSS Percentile") else None,
            "description": desc,
        })
    entries.sort(key=lambda e: (-(e["epss"] or 0), e["cve"]))
    return {
        "schema": "inframap-cve/v0.1",
        "dataset": "CISA KEV + EPSS + NVD CVSS",
        "dataset_date": dataset_date,
        "synthetic": False,
        "note": "Public vulnerability data; the estate it is applied to is synthetic.",
        "sources": SOURCES,
        "mirror": "https://github.com/jgamblin/KEV_EPSS",
        "counts": {"all": len(rows), "in_scope": len(entries)},
        "scope_vendors": SCOPE,
        "fields": ["cve", "vendor", "product", "cvss3", "epss", "epss_percentile", "description"],
        "entries": entries,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=None, help="local CSV copy of the KEV+EPSS+NVD dataset")
    ap.add_argument("--date", default=None, help="dataset date, YYYY-MM-DD (default: today)")
    args = ap.parse_args()

    text = Path(args.csv).read_text(encoding="utf-8", errors="replace") if args.csv else fetch(MIRROR)
    dataset_date = args.date or date.today().isoformat()
    ds = build(text, dataset_date)

    out = DATA / "cve-dataset.json"
    out.write_text(json.dumps(ds, indent=1) + "\n")
    digest = hashlib.sha256(out.read_bytes()).hexdigest()[:16]

    print("CVE dataset ready for test setup")
    print(f"  dataset   {ds['dataset']}")
    print(f"  date      {ds['dataset_date']}")
    print(f"  entries   {ds['counts']['in_scope']} in scope of {ds['counts']['all']}")
    print(f"  sha256    {digest}")
    print(f"  file      {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
