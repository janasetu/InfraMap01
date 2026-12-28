# Plan — InfraMap01

**Status** P0 complete (this commit) · **Next** P1

## What this repository is

The infrastructure map of one synthetic organisation — JanSetu Digital Seva Foundation —
sized from the fleet bands, generated deterministically from a seed, and published as a
static catalogue. It is a fixture for testing a security platform end to end.

## Phases

### P0 — the map exists (done)

- `conf/` — base map, size table, threat library, network, baseline policy package
- `spec/` — map format, sizing, threat levels, assurance matrix, data model
- `code/` — generator, validator, site builder
- `data/` — the generated S2 / TL-3 map: 595 people, 565 devices, 120 tickets, 8 threat cards
- `site/` — the Pages catalogue
- CI — validate on every push

### P1 — make the map a fixture

- An assertion file per threat card: the numbers a run must see on each surface.
- Scenario scripts: a timeline per card, on a virtual clock.
- An event contract: OCSF class list and field set the generator must emit.

### P2 — the variant matrix

- Scale the site fan-out with the size table (currently the generator keeps the three-site
  topology for every size).
- Build and validate all 45 variants (9 sizes × 5 threat levels) in CI.
- Publish each variant as a release artifact, digest-pinned.

### P3 — the assurance spine

- Complete the matrix: a row per card, filled from `spec/Assurance-Matrix.md`.
- Coverage read-out: CSF functions, ATT&CK techniques, OCSF classes, clocks.
- Clock assertions: CERT-In 6 hours, 180-day log retention, DPDP notification.

### P4 — the portal

- The catalogue page reads `site/catalogue.json`.
- An org-level portal repo (`<org>.github.io`) indexes every InfraMap.
- A parameter form that builds a variant and downloads it as a ZIP.

### P5 — trust

- Sign the generated map (Ed25519), publish the digest and an SBOM.
- A "tampered image" scenario: a modified map must be refused, not loaded.

## Decisions taken

| Decision | Choice |
| :--- | :--- |
| Variant model | parameters, not copies |
| Data | generated, not stored by hand; seed in `conf/map.yaml` |
| Site | one static page per map repo; an org portal repo later |
| Size source | fleet bands in `spec/Sizing.md`; band derived from device count |
| Separation | this repository is the organisation's own; it names no external platform |

## Open items

1. Who signs a published map, and with what key.
2. Whether the org portal is a separate `<org>.github.io` repository or a folder here.
3. Whether variant artifacts live in Releases or are rebuilt on demand.
