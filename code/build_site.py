#!/usr/bin/env python3
"""Build the static map overview page (site/index.html) and site/catalogue.json."""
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

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JanSetu Digital Seva Foundation — InfraMap01</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<nav class="nav"><div class="wrap navin">
  <a class="brand" href="../index.html">JanSetu <span>· InfraMap portal</span></a>
  <div class="links">
    <a href="../index.html">Home</a>
    <a class="on" href="index.html">InfraMap01</a>
    <a href="map.html">Interactive map</a>
    <a href="command.html">Command</a>
    <a href="cve.html">CVE</a>
    <a href="../how-to.html">How to use</a>
  </div>
</div></nav>

<main class="wrap layout">
  <div>
    <h1>InfraMap01 — JanSetu reference map</h1>
    <p class="lead">A synthetic organisation: 565 devices, 595 people, three sites, a threat library and
    the scenarios to run against it. Generated deterministically from a seed.</p>

    <p>
      <span class="tag on">INFRAMAP-01</span>
      <span class="tag">institutions</span>
      <span class="tag">T1</span>
      <span class="tag">__DEVICES__ devices</span>
      <span class="tag">__SITES__ sites</span>
      <span class="tag">TL-3</span>
    </p>

    <div class="btns">
      <a class="btn primary" href="map.html">Open the interactive map</a>
      <a class="btn" href="../how-to.html">How to use an image</a>
    </div>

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
    <pre><code>python3 code/generate.py --size S3 --threat TL-4 --out out/S3-TL4</code></pre>
    <p class="muted">A variant is parameters, not a copy: __VARIANTS__ variants from one generator —
    9 sizes × 5 threat levels × 4 tooling postures.</p>

    <h2>Data</h2>
    <ul>
      <li><a href="catalogue.json">catalogue.json</a> — the map entry, sizes and threat levels</li>
      <li><a href="variants.json">variants.json</a> — sizes, levels, postures, threat cards and sites</li>
      <li><a href="cve.html">cve.html</a> — the CVE dataset and its date</li>
      <li><a href="command.html">command.html</a> — the roles and the path of a decision</li>
    </ul>

    <p class="muted">Synthetic organisation. Every name, identifier and address is generated.</p>
  </div>

  <aside class="help">
    <h2>Help</h2>
    <h3>What is InfraMap01?</h3>
    <p>The JanSetu reference map: one synthetic organisation, sized to fleet band T1 and tested at
    threat level TL-3.</p>
    <h3>What is in it?</h3>
    <ul>
      <li>595 people, 565 devices, 3 sites</li>
      <li>120 service-desk tickets</li>
      <li>12 threat cards, 8 in play at TL-3</li>
      <li>network, policies, events sample</li>
    </ul>
    <h3>How to explore</h3>
    <p>Open the <a href="map.html">interactive map</a> to change the size and threat level and see the
    derived numbers.</p>
  </aside>
</main>
<footer class="foot">InfraMap01 v1.0.0 · synthetic organisation · data of 2026-12-29 ·
<a href="https://github.com/janasetu/InfraMap01">source</a></footer>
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
    postures = variants.get("tooling_postures", [])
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
        "postures": [{"id": p["id"], "label": p["label"], "summary": p["summary"]} for p in postures],
        "variants": len(sizes) * len(levels) * max(1, len(postures)),
    }
    (SITE / "catalogue.json").write_text(json.dumps(catalogue, indent=2) + "\n")

    rows = "\n".join(
        f"        <tr><td><code>{s['id']}</code></td><td>{s['label']}</td><td>{s['band']}</td>"
        f"<td>{s['devices']:,}</td><td>{s['sites']}</td><td>{s['staff']:,}</td></tr>"
        for s in sizes
    )
    level_items = "\n".join(
        f"      <li><strong>{t}</strong> — {THREAT_LEVELS[t]}</li>" for t in levels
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
