# InfraMap01 — JanSetu Digital Seva Foundation

A synthetic organisation rendered as data: its people, devices, network, policies, tickets,
threat library and scenarios. It is a fixture for testing a security platform end to end.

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
| Seed | 20261228 |

## Layout

```
conf/    the source of truth — map, sizes, threat library, network, policies
spec/    what the fields mean — map format, sizing, threat levels, assurance matrix, data model
code/    generate.py, validate.py, build_site.py
data/    the generated map — people, devices, tickets, events sample, threats, manifest
site/    the published catalogue (GitHub Pages)
PLAN.md  the phases
```

## Build

```
python3 code/generate.py                    # rebuild data/ from conf/
python3 code/validate.py                    # the gate; CI runs the same
python3 code/build_site.py                  # rebuild site/

python3 code/generate.py --size S3 --threat TL-4 --out out/S3-TL4   # a variant
```

A variant is parameters, not a copy: 9 sizes × 5 threat levels = 45 variants from one
generator.

## Rules

1. Synthetic only; every record carries `"synthetic": true`.
2. Deterministic; `data/manifest.json` holds the sha256 of every data file.
3. Size from the fleet bands, never by hand.
4. No credential, key or secret in any file.

## Catalogue

Published at <https://janasetu.github.io/InfraMap01/>.

Licence: Apache-2.0 (see `LICENSE`).
