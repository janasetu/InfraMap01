#!/usr/bin/env python3
"""Build the static catalogue published on GitHub Pages.

Reads conf/variants.yaml and data/manifest.json, writes:
    site/catalogue.json
    site/index.html
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

THREAT_LEVELS = {
    "TL-1": "Baseline — opportunistic, commodity, no targeted adversary",
    "TL-2": "Elevated — organised crime, commodity ransomware, phishing",
    "TL-3": "Substantial — targeted activity, some capability, insider risk",
    "TL-4": "High — well-resourced, persistent",
    "TL-5": "Critical — nation-state, supply chain, critical infrastructure grade",
}

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JanSetu Digital Seva Foundation — InfraMap</title>
<style>
  :root { color-scheme: light dark; }
  body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0; }
  main { max-width: 880px; margin: 0 auto; padding: 2.5rem 1.25rem 4rem; }
  h1 { font-size: 1.7rem; margin: 0 0 .25rem; }
  h2 { font-size: 1.15rem; margin: 2.2rem 0 .6rem; }
  p, li { line-height: 1.5; }
  .tag { display: inline-block; border: 1px solid currentColor; border-radius: 999px;
         padding: .1rem .55rem; font-size: .78rem; margin-right: .35rem; }
  table { border-collapse: collapse; width: 100%; font-size: .9rem; }
  th, td { text-align: left; padding: .4rem .5rem; border-bottom: 1px solid rgba(128,128,128,.35); }
  th { font-weight: 600; }
  code { font-size: .85rem; }
  .muted { opacity: .7; font-size: .9rem; }
</style>
</head>
<body>
<main>
  <h1>JanSetu Digital Seva Foundation — InfraMap</h1>
  <p class="muted">Synthetic organisation. Every name, identifier and address here is generated.</p>

  <p>
    <span class="tag">INFRAMAP-01</span>
    <span class="tag">institutions</span>
    <span class="tag">T1</span>
    <span class="tag">__DEVICES__ devices</span>
    <span class="tag">__SITES__ sites</span>
    <span class="tag">TL-3</span>
  </p>

  <p>An infrastructure map for test automation: an organisation's people, devices, network,
  policies, tickets, threat library and scenarios, generated deterministically from a seed.</p>

  <h2>Size bands</h2>
  <table>
    <thead><tr><th>Size</th><th>Label</th><th>Band</th><th>Devices</th><th>Sites</th><th>Staff</th></tr></thead>
    <tbody>
__SIZES__
    </tbody>
  </table>

  <h2>Threat levels</h2>
  <ul>
__LEVELS__
  </ul>

  <h2>Build a variant</h2>
  <p><code>python3 code/generate.py --size S3 --threat TL-4 --out out/S3-TL4</code></p>
  <p class="muted">A variant is parameters, not a copy. __VARIANTS__ variants from one generator.</p>

  <p class="muted">Source: <a href="https://github.com/janasetu/InfraMap01">github.com/janasetu/InfraMap01</a></p>
</main>
</body>
</html>
"""


def main() -> None:
    variants = yaml.safe_load((ROOT / "conf" / "variants.yaml").read_text())
    manifest = json.loads((ROOT / "data" / "manifest.json").read_text())
    org = json.loads((ROOT / "data" / "org.json").read_text())
    SITE.mkdir(exist_ok=True)

    sizes = variants["sizes"]
    levels = variants["threat_levels"]
    catalogue = {
        "schema": "inframap-catalogue/v0.1",
        "map": {
            "id": manifest["map_id"],
            "name": org["name"],
            "vertical": org["vertical"],
            "band": org["band"],
            "devices": manifest["counts"]["devices"],
            "sites": manifest["counts"]["sites"],
            "threat_level": manifest["threat_level"],
            "seed": manifest["seed"],
        },
        "sizes": sizes,
        "threat_levels": [{"id": t, "meaning": THREAT_LEVELS[t]} for t in levels],
        "variants": len(sizes) * len(levels),
    }
    (SITE / "catalogue.json").write_text(json.dumps(catalogue, indent=2) + "\n")

    rows = "\n".join(
        f"      <tr><td><code>{s['id']}</code></td><td>{s['label']}</td><td>{s['band']}</td>"
        f"<td>{s['devices']:,}</td><td>{s['sites']}</td><td>{s['staff']:,}</td></tr>"
        for s in sizes
    )
    level_items = "\n".join(
        f"    <li><strong>{t}</strong> — {THREAT_LEVELS[t]}</li>" for t in levels
    )
    html = (
        HTML.replace("__SIZES__", rows)
        .replace("__LEVELS__", level_items)
        .replace("__DEVICES__", str(manifest["counts"]["devices"]))
        .replace("__SITES__", str(manifest["counts"]["sites"]))
        .replace("__VARIANTS__", str(catalogue["variants"]))
    )
    (SITE / "index.html").write_text(html)
    print("site built:", SITE / "index.html")


if __name__ == "__main__":
    main()
