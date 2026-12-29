# Changelog

## 1.0.0 — 2026-12-29

First release.

- **Map** — InfraMap01: 595 people, 565 devices, 120 tickets, 3 sites, 12 threat cards, network,
  policies, event sample. Deterministic from seed `20261228`.
- **Variants** — 9 sizes × 5 threat levels × 4 tooling postures = 180 buildable variants.
- **Tooling posture** — TP-0 greenfield, TP-1 endpoint tool, TP-2 two of three, TP-3 fully tooled;
  engine or adapter per category.
- **CVE dataset** — CISA KEV + EPSS + NVD CVSS, snapshot 2026-12-29: 877 entries in scope of 1,591.
  `code/cve_sync.py` refreshes it; the manifest records the date.
- **Site** — interactive variant builder, management view, tool decision, command and control,
  CVE page, how-to page; help panel and navigation on every page.
- **Tooling** — `code/` generate, validate, cve_sync, build_site, build_visual, build_pages; CI
  re-generates and validates on every push.
