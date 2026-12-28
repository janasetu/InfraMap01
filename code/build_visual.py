#!/usr/bin/env python3
"""Build the visual map page: site/map.html

Reads data/*.json and conf/*.yaml and writes one self-contained HTML page
with inline CSS and one inline SVG diagram. No external assets.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SITE = ROOT / "site"

SITE_NAMES = {"BLR": "Bengaluru HQ", "LKO": "Lucknow North Hub", "BBS": "Bhubaneswar East Field Hub"}


def bar(label: str, n: int, total: int, colour: str = "#4b7bec") -> str:
    pct = 0 if not total else round(100 * n / total, 1)
    return (
        f'<div class="bar"><span class="bl">{label}</span>'
        f'<span class="bt"><span class="bf" style="width:{pct}%;background:{colour}"></span></span>'
        f'<span class="bn">{n}</span></div>'
    )


def main() -> None:
    devices = json.loads((DATA / "devices.json").read_text())
    people = json.loads((DATA / "people.json").read_text())
    threats = json.loads((DATA / "threats.json").read_text())
    network = json.loads((DATA / "network.json").read_text())
    org = json.loads((DATA / "org.json").read_text())
    variants = yaml.safe_load((ROOT / "conf" / "variants.yaml").read_text())
    library = yaml.safe_load((ROOT / "conf" / "threat-library.yaml").read_text())["cards"]

    n_dev = len(devices)
    n_ppl = len(people)
    types = Counter(d["type"] for d in devices)
    oses = Counter(d["os"] for d in devices)
    comp = Counter(d["compliance"] for d in devices)
    state = Counter(d["state"] for d in devices)
    enc = sum(1 for d in devices if d["encrypted"])
    ages = [d["days_since_patch"] for d in devices]
    fresh = sum(1 for a in ages if a <= 14)
    mid = sum(1 for a in ages if 15 <= a <= 60)
    stale = sum(1 for a in ages if a > 60)

    by_site_dev = Counter(d["site"] for d in devices)
    by_site_ppl = Counter(p["site"] for p in people)

    # site cards
    site_cards = []
    for sid, s in network["sites"].items():
        dv = [d for d in devices if d["site"] == sid]
        tc = Counter(d["type"] for d in dv)
        mix = ", ".join(f"{n} {t.replace('android_tablet', 'tablet')}" for t, n in tc.items())
        vlans = " · ".join(f'{v["name"]} {v["subnet"]}' for v in s["vlans"])
        site_cards.append(
            f'<div class="card"><h3>{SITE_NAMES[sid]} <span class="tag">{sid}</span></h3>'
            f'<p class="muted">{org["sites"][list(SITE_NAMES).index(sid)]["role"]}</p>'
            f'<p><strong>{by_site_ppl[sid]}</strong> staff · <strong>{by_site_dev[sid]}</strong> devices ({mix})</p>'
            f'<p class="muted">subnet {s["subnet"]} · {vlans}</p>'
            f'<p class="muted">uplinks {", ".join(s["uplinks"])}</p></div>'
        )

    # threat pack rows
    rank = {"TL-1": 1, "TL-2": 2, "TL-3": 3, "TL-4": 4, "TL-5": 5}
    pack = sorted(threats["cards"], key=lambda c: (rank[c["level"]], c["id"]))
    card_rows = "".join(
        f'<tr><td><code>{c["id"]}</code></td><td>{c["title"]}</td><td>{c["level"]}</td>'
        f'<td>{c["csf"]}</td><td>{c["control"]}</td>'
        f'<td>{", ".join(c["attack"]) or "—"}</td><td>{", ".join(str(x) for x in c["ocsf"])}</td>'
        f'<td>{c["clock"]}</td></tr>'
        for c in pack
    )

    # variant grid
    levels = variants["threat_levels"]
    head = "".join(f"<th>{lv}</th>" for lv in levels)
    rows = []
    for s in variants["sizes"]:
        cells = "".join(
            f'<td class="{"on" if (s["id"] == "S2" and lv == threats["threat_level"]) else ""}">{s["devices"]:,}</td>'
            for lv in levels
        )
        rows.append(f'<tr><th>{s["id"]} · {s["label"]} · {s["band"]}</th>{cells}</tr>')

    svg = f"""
<svg viewBox="0 0 880 330" role="img" aria-label="Network map: three sites tunnel to a cloud VPC">
  <defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>
  <g fill="none" stroke="currentColor" stroke-width="1.5">
    <rect x="16" y="20" width="210" height="70" rx="8"/>
    <rect x="16" y="125" width="210" height="70" rx="8"/>
    <rect x="16" y="230" width="210" height="70" rx="8"/>
    <rect x="560" y="70" width="300" height="180" rx="8"/>
    <path d="M226 55 C 400 55, 400 130, 560 130" marker-end="url(#a)"/>
    <path d="M226 160 L 560 160" marker-end="url(#a)"/>
    <path d="M226 265 C 400 265, 400 200, 560 200" marker-end="url(#a)"/>
  </g>
  <g fill="currentColor" font-size="13" font-family="system-ui, sans-serif">
    <text x="30" y="45" font-weight="600">Bengaluru HQ · 10.10.0.0/16</text>
    <text x="30" y="63">65 staff · 65 laptops · 4 IT</text>
    <text x="30" y="80" font-size="11">ISP-A + ISP-B · UTM · WireGuard</text>
    <text x="30" y="150" font-weight="600">Lucknow North Hub · 10.20.0.0/16</text>
    <text x="30" y="168">180 staff · 150 desktops</text>
    <text x="30" y="185" font-size="11">ISP-A · UTM · WireGuard</text>
    <text x="30" y="255" font-weight="600">Bhubaneswar East Field Hub · 10.30.0.0/16</text>
    <text x="30" y="273">350 staff · 320 tablets + 30 laptops</text>
    <text x="30" y="290" font-size="11">ISP-A + ISP-B · 4G/5G field links</text>
    <text x="576" y="96" font-weight="600">Cloud VPC · 10.100.0.0/16</text>
    <text x="576" y="118">app 10.100.10.0/24</text>
    <text x="576" y="136">data 10.100.20.0/24</text>
    <text x="576" y="154">mgmt 10.100.30.0/24</text>
    <text x="576" y="184" font-size="12">Citizen grievance portal</text>
    <text x="576" y="202" font-size="12">Call-centre CRM · enrolment sync API</text>
    <text x="576" y="228" font-size="11">India Stack stubs: e-KYC · DigiLocker · e-District · PFMS</text>
  </g>
</svg>"""

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>InfraMap01 — visual map</title>
<style>
  :root {{ color-scheme: light dark; }}
  body {{ font-family: system-ui, -apple-system, "Segoe UI", sans-serif; margin: 0; }}
  main {{ max-width: 920px; margin: 0 auto; padding: 2.2rem 1.2rem 4rem; }}
  h1 {{ font-size: 1.6rem; margin: 0 0 .2rem; }}
  h2 {{ font-size: 1.1rem; margin: 2.2rem 0 .6rem; }}
  p, li {{ line-height: 1.5; }}
  .muted {{ opacity: .72; font-size: .88rem; }}
  .tag {{ display: inline-block; border: 1px solid currentColor; border-radius: 999px;
         padding: .05rem .5rem; font-size: .74rem; margin-right: .3rem; }}
  .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: .7rem; margin: 1.2rem 0; }}
  .stat {{ border: 1px solid rgba(128,128,128,.35); border-radius: 10px; padding: .8rem .9rem; }}
  .stat b {{ display: block; font-size: 1.5rem; }}
  .sites {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: .7rem; }}
  .card {{ border: 1px solid rgba(128,128,128,.35); border-radius: 10px; padding: .9rem 1rem; }}
  .card h3 {{ margin: 0 0 .3rem; font-size: 1rem; }}
  .bar {{ display: grid; grid-template-columns: 150px 1fr 60px; gap: .5rem; align-items: center; margin: .3rem 0; font-size: .9rem; }}
  .bt {{ height: 10px; background: rgba(128,128,128,.2); border-radius: 6px; overflow: hidden; }}
  .bf {{ display: block; height: 100%; }}
  .bn {{ text-align: right; font-variant-numeric: tabular-nums; }}
  table {{ border-collapse: collapse; width: 100%; font-size: .84rem; }}
  th, td {{ text-align: left; padding: .35rem .45rem; border-bottom: 1px solid rgba(128,128,128,.3); }}
  td.on {{ outline: 2px solid #4b7bec; }}
  svg {{ width: 100%; height: auto; color: inherit; }}
  a {{ color: inherit; }}
</style>
</head>
<body>
<main>
  <h1>InfraMap01 — JanSetu Digital Seva Foundation</h1>
  <p class="muted">Synthetic organisation · INFRAMAP-01 · seed {org.get('seed', 20261228)} · generated from conf/</p>

  <div class="stats">
    <div class="stat"><b>{n_dev}</b>devices</div>
    <div class="stat"><b>{n_ppl}</b>staff</div>
    <div class="stat"><b>{org['totals']['sites']}</b>sites</div>
    <div class="stat"><b>{threats['threat_level']}</b>{len(threats['cards'])} of {len(library)} threat cards in play</div>
  </div>

  <h2>The estate</h2>
  <div class="sites">
    {''.join(site_cards)}
  </div>

  <h2>Network map</h2>
  {svg}
  <p class="muted">Synthetic addressing in RFC 1918 space. Tunnels: WireGuard to the cloud VPC.</p>

  <h2>Fleet</h2>
  {bar('Android tablets', types.get('android_tablet', 0), n_dev)}
  {bar('Desktops', types.get('desktop', 0), n_dev)}
  {bar('Laptops', types.get('laptop', 0), n_dev)}
  <p class="muted">OS: {', '.join(f'{k} {v}' for k, v in oses.most_common())}</p>
  <h2>Compliance and patch age</h2>
  {bar('Compliant', comp.get('COMPLIANT', 0), n_dev, '#2f9e44')}
  {bar('Non-compliant', comp.get('NON_COMPLIANT', 0), n_dev, '#e03131')}
  {bar('Encrypted', enc, n_dev, '#2f9e44')}
  {bar('Patched ≤ 14 days', fresh, n_dev, '#2f9e44')}
  {bar('15–60 days', mid, n_dev, '#f08c00')}
  {bar('Over 60 days', stale, n_dev, '#e03131')}
  <p class="muted">State: {', '.join(f'{k} {v}' for k, v in state.items())}</p>

  <h2>Threat pack at {threats['threat_level']}</h2>
  <table>
    <thead><tr><th>Card</th><th>Scenario</th><th>Level</th><th>CSF</th><th>800-53</th><th>ATT&amp;CK</th><th>OCSF</th><th>Clock</th></tr></thead>
    <tbody>{card_rows}</tbody>
  </table>

  <h2>Size × threat-level matrix</h2>
  <table>
    <thead><tr><th>Size</th>{head}</tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  <p class="muted">Highlighted: S2 at {threats['threat_level']} — the reference map. Each cell is a buildable variant.</p>

  <p class="muted">Part of the <a href="../">JanSetu portal</a>.</p>
</main>
</body>
</html>
"""
    (SITE / "map.html").write_text(html)
    print("visual map built:", SITE / "map.html")


if __name__ == "__main__":
    main()
