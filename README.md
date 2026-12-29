# InfraMap01 — JanSetu Digital Seva Foundation

A synthetic organisation rendered as data: its people, devices, network, policies, tickets,
threat library, CVE dataset and scenarios. It is a fixture for testing a security platform end to end.

**Version 1.0.0** — see `CHANGELOG.md`.

**Synthetic only.** Every name, identifier and address here is generated. No real person,
company, registration number, phone number or address is represented.

| | |
| :--- | :--- |
| Map | `INFRAMAP-01` |
| Vertical | institutions |
| Band | T1 (251 – 5,000 devices) |
| Devices | 565 — 320 Android tablets, 150 desktops, 95 laptops |
| Staff | 595 across 3 sites (Bengaluru, Lucknow, Bhubaneswar) |
| Threat level | TL-3 — 8 of 12 threat cards in play |
| Tooling posture | TP-0 greenfield |
| CVE dataset | CISA KEV + EPSS + NVD CVSS, snapshot 2026-12-29 — 877 in scope of 1,591 |
| Seed | 20261228 |

## Layout

```
conf/    the source of truth — map, sizes, postures, threat library, network, policies
spec/    what the fields mean — map format, sizing, threat levels, assurance matrix, data model
code/    generate.py, validate.py, cve_sync.py, build_site.py, build_visual.py, build_pages.py
data/    the generated map — people, devices, tickets, events sample, threats, cve-dataset, manifest
site/    the published catalogue (GitHub Pages)
PLAN.md  the phases
```

## Build

```
python3 code/generate.py                    # rebuild data/ from conf/
python3 code/validate.py                    # the gate; CI runs the same
python3 code/cve_sync.py                    # refresh the CVE dataset (needs network)
python3 code/build_site.py                  # rebuild site/
python3 code/build_visual.py                # interactive map + variants.json
python3 code/build_pages.py                 # management, tools, command, cve pages

python3 code/generate.py --size S3 --threat TL-4 --out out/S3-TL4   # a variant
```

A variant is parameters, not a copy: 9 sizes × 5 threat levels × 4 tooling postures = 180 variants
from one generator.

## Rules

1. Synthetic only; every record carries `"synthetic": true`.
2. Deterministic; `data/manifest.json` holds the sha256 of every data file.
3. Size from the fleet bands, never by hand.
4. No credential, key or secret in any file.

## Catalogue

Published at <https://janasetu.github.io/InfraMap01/>.

Licence: Apache-2.0 (see `LICENSE`).
