#!/usr/bin/env python3
"""Build the interactive map page and the machine-readable variant data.

Writes:
    site/map.html        — interactive variant builder (self-contained page)
    site/variants.json   — the same data, for a platform to read
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SITE = ROOT / "site"

SITE_NAMES = {"BLR": "Bengaluru HQ", "LKO": "Lucknow North Hub", "BBS": "Bhubaneswar East Field Hub"}

LEVEL_MEANING = {
    "TL-1": "Baseline — opportunistic, commodity, no targeted adversary",
    "TL-2": "Elevated — organised crime, commodity ransomware, phishing",
    "TL-3": "Substantial — targeted activity, some capability, insider risk",
    "TL-4": "High — well-resourced, persistent",
    "TL-5": "Critical — nation-state, supply chain, critical infrastructure grade",
}

PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>InfraMap01 — interactive map</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<nav class="nav"><div class="wrap navin">
  <a class="brand" href="../index.html">JanSetu <span>· InfraMap portal</span></a>
  <div class="links">
    <a href="../index.html">Home</a>
    <a href="index.html">InfraMap01</a>
    <a class="on" href="map.html">Interactive map</a>
    <a href="../how-to.html">How to use</a>
  </div>
</div></nav>

<main class="wrap layout">
  <div>
    <h1>InfraMap01 — build a variant</h1>
    <p class="lead">Pick a size and a threat level. The numbers below are derived from the fleet bands and the
    telemetry formulas — not typed in. Copy the build command, or download the variant parameters.</p>

    <section class="builder" aria-label="Variant builder">
      <div>
        <label class="ctl" for="size">Size (S1–S9)</label>
        <select id="size"></select>
      </div>
      <div>
        <label class="ctl" for="threat">Threat level (TL-1–TL-5)</label>
        <select id="threat"></select>
      </div>
      <div>
        <label class="ctl" for="devices">Devices <output id="devout">565</output></label>
        <input type="range" id="devices" min="10" max="60000" step="5" value="565">
      </div>
      <div>
        <label class="ctl" for="posture">Tooling posture</label>
        <select id="posture"></select>
      </div>
      <div>
        <label class="ctl" for="seed">Seed</label>
        <input type="number" id="seed" value="20261228">
      </div>
    </section>
    <p class="muted" id="posture-line"></p>

    <div class="grid g4 out">
      <div class="stat"><b id="o-band">T1</b><span>fleet band</span></div>
      <div class="stat"><b id="o-devices">565</b><span>devices</span></div>
      <div class="stat"><b id="o-staff">595</b><span>staff</span></div>
      <div class="stat"><b id="o-cards">8</b><span>threat cards in play</span></div>
    </div>

    <h2>Telemetry budget</h2>
    <table>
      <thead><tr><th>Measure</th><th>Value</th><th>How it is derived</th></tr></thead>
      <tbody>
        <tr><td>Keep-alive ingress</td><td id="o-keep">—</td><td>devices × 96 pings a day ÷ 86,400</td></tr>
        <tr><td>Inventory ingress</td><td id="o-inv">—</td><td>devices × 20 events a day ÷ 86,400</td></tr>
        <tr><td>Aggregate ingress</td><td id="o-tot">—</td><td>the two above, added</td></tr>
        <tr><td>Band ceiling</td><td id="o-ceil">—</td><td>top of the band × 116 ÷ 86,400</td></tr>
        <tr><td>Share of ceiling</td><td id="o-share">—</td><td>aggregate ÷ ceiling</td></tr>
        <tr><td>Wake-up burst</td><td id="o-burst">—</td><td>top of the band ÷ dispersal window</td></tr>
      </tbody>
    </table>

    <h2>Variant preview</h2>
    <p class="muted">What the generator would produce for this size, scaled from the reference map's mix.
    The mix is held constant across sizes: 56.6% Android tablets, 26.5% desktops, 16.8% laptops.</p>
    <div class="grid g3">
      <div class="card"><h3>Fleet</h3><div id="pv-fleet"></div></div>
      <div class="card"><h3>OS</h3><div id="pv-os"></div></div>
      <div class="card"><h3>Compliance</h3><div id="pv-comp"></div></div>
    </div>
    <div class="card" style="margin-top:.8rem"><h3>Patch age</h3><div id="pv-patch"></div></div>
    <p class="muted" id="pv-note"></p>

    <h2>The estate</h2>
    <div class="grid g3" id="sites"></div>

    <h2>Network map</h2>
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
    </svg>
    <p class="muted">Synthetic addressing in RFC 1918 space. Tunnels: WireGuard to the cloud VPC.
    The diagram is the reference map (S2); the numbers above follow the controls.</p>

    <h2>Threat pack at <span id="o-level">TL-3</span></h2>
    <table>
      <thead><tr><th>Card</th><th>Scenario</th><th>Level</th><th>CSF</th><th>800-53</th><th>ATT&amp;CK</th><th>OCSF</th><th>Clock</th></tr></thead>
      <tbody id="pack"></tbody>
    </table>

    <h2>Build this variant</h2>
    <pre><code id="cmd">—</code></pre>
    <div class="btns">
      <button class="btn primary" id="copy">Copy the command</button>
      <button class="btn" id="dl">Download variant.json</button>
    </div>
    <p class="muted" id="variant-id">Variant S2-TL-3</p>
  </div>

  <aside class="help">
    <h2>Help</h2>
    <h3>What this page is</h3>
    <p>A builder. Choose parameters, see the derived numbers, copy the command or download the
    parameters. Nothing here changes the published map.</p>
    <h3>Size</h3>
    <p>Sets devices, band, sites and staff. Bands: T0 10–250 · T1 251–5,000 · T2 5,001–50,000 ·
    T3 50,001–500,000.</p>
    <h3>Devices</h3>
    <p>The slider makes a custom size. The band is read off the count — you do not choose it.</p>
    <h3>Threat level</h3>
    <p>Adds cards. A higher level keeps every card from the lower ones — the pack is cumulative.</p>
    <h3>Seed</h3>
    <p>The generator starts from this number. Same seed and parameters give byte-identical data.</p>
    <h3>EPS</h3>
    <p>Events per second. Heartbeat 96 a node a day, inventory about 20 a node a day; divide by 86,400.</p>
    <h3>Next</h3>
    <ul>
      <li><a href="index.html">Map overview</a></li>
      <li><a href="../how-to.html">How to use an image</a></li>
      <li><a href="catalogue.json">catalogue.json</a></li>
    </ul>
  </aside>
</main>

<script>
const DATA = __DATA__;
const $ = (id) => document.getElementById(id);
const rank = (l) => parseInt(l.split("-")[1], 10);
const BANDS = [
  {id:"T0", hi:250,    w:null},
  {id:"T1", hi:5000,   w:100},
  {id:"T2", hi:50000,  w:34},
  {id:"T3", hi:500000, w:32}
];
const bandOf = (n) => BANDS.find((b) => n <= b.hi) || BANDS[3];

let state = { sizeId: DATA.map.size_id, threat: DATA.map.threat_level, devices: DATA.map.devices, seed: DATA.map.seed, posture: DATA.map.posture };

// fill the two list boxes
DATA.sizes.forEach((s) => {
  const o = document.createElement("option");
  o.value = s.id; o.textContent = s.id + " — " + s.label + " (" + s.devices.toLocaleString() + " devices, " + s.band + ")";
  $("size").appendChild(o);
});
DATA.levels.forEach((l) => {
  const o = document.createElement("option");
  o.value = l.id; o.textContent = l.id + " — " + l.short;
  $("threat").appendChild(o);
});
DATA.postures.forEach((p) => {
  const o = document.createElement("option");
  o.value = p.id; o.textContent = p.id + " — " + p.label;
  $("posture").appendChild(o);
});
$("size").value = state.sizeId;
$("posture").value = state.posture;
$("threat").value = state.threat;
$("devices").value = state.devices;
$("seed").value = state.seed;

function fmt(n, d) { return Number(n).toFixed(d); }

function render() {
  const n = state.devices;
  const b = bandOf(n);
  const size = DATA.sizes.find((s) => s.id === state.sizeId);
  const staff = size && size.devices === n ? size.staff : Math.round(n * DATA.base.staff / DATA.base.devices);
  const cards = DATA.cards.filter((c) => rank(c.level) <= rank(state.threat));
  const keep = n * 96 / 86400, inv = n * 20 / 86400, tot = keep + inv;
  const ceil = b.hi * 116 / 86400;

  $("o-band").textContent = b.id;
  $("o-devices").textContent = n.toLocaleString();
  $("o-staff").textContent = staff.toLocaleString();
  $("o-cards").textContent = cards.length;
  $("o-level").textContent = state.threat;

  $("o-keep").textContent = fmt(keep, 2) + " EPS";
  $("o-inv").textContent = fmt(inv, 2) + " EPS";
  $("o-tot").textContent = fmt(tot, 2) + " EPS";
  $("o-ceil").textContent = fmt(ceil, 1) + " EPS";
  $("o-share").textContent = fmt(100 * tot / ceil, 1) + "%";
  $("o-burst").textContent = b.w ? fmt(b.hi / b.w, 0) + " EPS over " + b.w + " s" : "single host";

  // sites scale with the chosen size
  const sitesEl = $("sites");
  sitesEl.innerHTML = "";
  DATA.sites.forEach((s) => {
    const dv = Math.round(n * s.devices / DATA.base.devices);
    const st = Math.round(staff * s.staff / DATA.base.staff);
    const d = document.createElement("div");
    d.className = "card sitecard";
    d.innerHTML = "<h3>" + s.name + " <span class='tag'>" + s.id + "</span></h3>" +
      "<p class='muted'>" + s.role + "</p>" +
      "<p><strong>" + st.toLocaleString() + "</strong> staff · <strong>" + dv.toLocaleString() + "</strong> devices</p>" +
      "<p class='muted'>" + s.subnet + " · " + s.vlans + "</p>";
    sitesEl.appendChild(d);
  });

  // variant preview: scale the reference mix to the chosen size
  const k = n / DATA.base.devices;
  const pv = DATA.preview;
  const bars = (el, items) => {
    const total = items.reduce((a, x) => a + x[1], 0) || 1;
    el.innerHTML = items.map(([lab, v]) =>
      "<div class='bar'><span>" + lab + "</span><span class='bt'><span class='bf' style='width:" +
      (100 * v / total).toFixed(1) + "%'></span></span><span class='bn'>" + v.toLocaleString() + "</span></div>"
    ).join("");
  };
  bars($("pv-fleet"), Object.entries(pv.fleet).map(([lab, v]) => [lab.replace("android_tablet", "Android tablets"), Math.round(v * k)]));
  bars($("pv-os"), Object.entries(pv.os).map(([lab, v]) => [lab, Math.round(v * k)]));
  bars($("pv-comp"), [
    ["Compliant", Math.round(pv.compliance.COMPLIANT * k)],
    ["Non-compliant", Math.round(pv.compliance.NON_COMPLIANT * k)],
    ["Encrypted", Math.round(pv.encrypted * k)]
  ]);
  bars($("pv-patch"), [
    ["≤ 14 days", Math.round(pv.patch.fresh * k)],
    ["15–60 days", Math.round(pv.patch.mid * k)],
    ["Over 60 days", Math.round(pv.patch.stale * k)]
  ]);
  $("pv-note").textContent = "At " + n.toLocaleString() + " devices the generator writes about " +
    Math.round(pv.tickets * k).toLocaleString() + " tickets, " + cards.length + " threat cards, " +
    staff.toLocaleString() + " people and " + b.id + " band data.";

  const tb = $("pack");
  tb.innerHTML = "";
  cards.forEach((c) => {
    const tr = document.createElement("tr");
    tr.innerHTML = "<td><code>" + c.id + "</code></td><td>" + c.title + "</td><td>" + c.level + "</td>" +
      "<td>" + c.csf + "</td><td>" + c.control + "</td><td>" + (c.attack.join(", ") || "—") + "</td>" +
      "<td>" + c.ocsf.join(", ") + "</td><td>" + c.clock + "</td>";
    tb.appendChild(tr);
  });

  const po = DATA.postures.find((p) => p.id === state.posture) || DATA.postures[0];
  $("posture-line").textContent = po.id + " " + po.label + " — " + po.summary +
    " · endpoint: " + po.engines.endpoint + " · ITSM: " + po.engines.itsm +
    " · SIEM: " + po.engines.siem + " · adapters bound: " + po.adapters;

  const vid = state.sizeId + "-" + state.threat + "-" + state.posture;
  $("variant-id").textContent = "Variant " + vid + " · seed " + state.seed;
  $("cmd").textContent = "python3 code/generate.py --size " + state.sizeId + " --threat " + state.threat +
    " --seed " + state.seed + " --out out/" + vid;
  $("devout").textContent = n.toLocaleString();
}

$("size").addEventListener("change", (e) => {
  state.sizeId = e.target.value;
  const s = DATA.sizes.find((x) => x.id === state.sizeId);
  state.devices = s.devices;
  $("devices").value = s.devices;
  render();
});
$("threat").addEventListener("change", (e) => { state.threat = e.target.value; render(); });
$("posture").addEventListener("change", (e) => { state.posture = e.target.value; render(); });
$("devices").addEventListener("input", (e) => {
  state.devices = parseInt(e.target.value, 10);
  const m = DATA.sizes.find((s) => s.devices === state.devices);
  if (m) state.sizeId = m.id;
  $("size").value = state.sizeId;
  render();
});
$("seed").addEventListener("input", (e) => { state.seed = parseInt(e.target.value, 10) || 0; render(); });

$("copy").addEventListener("click", async () => {
  try { await navigator.clipboard.writeText($("cmd").textContent); $("copy").textContent = "Copied"; }
  catch (err) { $("copy").textContent = "Select and copy the line"; }
});
$("dl").addEventListener("click", () => {
  const payload = {
    schema: "inframap-variant/v0.1",
    map_id: DATA.map.id,
    variant: state.sizeId + "-" + state.threat,
    size: state.sizeId,
    threat_level: state.threat,
    devices: state.devices,
    band: bandOf(state.devices).id,
    seed: state.seed
  };
  const blob = new Blob([JSON.stringify(payload, null, 2) + "\n"], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "variant-" + state.sizeId + "-" + state.threat + ".json";
  a.click();
  URL.revokeObjectURL(a.href);
});

render();
</script>
</body>
</html>
"""


def main() -> None:
    devices = json.loads((DATA / "devices.json").read_text())
    people = json.loads((DATA / "people.json").read_text())
    threats = json.loads((DATA / "threats.json").read_text())
    network = json.loads((DATA / "network.json").read_text())
    org = json.loads((DATA / "org.json").read_text())
    variants = yaml.safe_load((ROOT / "conf" / "variants.yaml").read_text())
    library = yaml.safe_load((ROOT / "conf" / "threat-library.yaml").read_text())["cards"]

    sizes = variants["sizes"]
    size_id = next((s["id"] for s in sizes if s["devices"] == len(devices)), "S2")

    sites = []
    for sid, s in network["sites"].items():
        sites.append({
            "id": sid,
            "name": SITE_NAMES.get(sid, sid),
            "role": next(x["role"] for x in org["sites"] if x["id"] == sid),
            "staff": sum(1 for p in people if p["site"] == sid),
            "devices": sum(1 for d in devices if d["site"] == sid),
            "subnet": s["subnet"],
            "vlans": " · ".join(f'{v["name"]} {v["subnet"]}' for v in s["vlans"]),
        })

    from collections import Counter

    ages = [d["days_since_patch"] for d in devices]
    preview = {
        "fleet": dict(Counter(d["type"] for d in devices)),
        "os": dict(Counter(d["os"] for d in devices)),
        "compliance": dict(Counter(d["compliance"] for d in devices)),
        "encrypted": sum(1 for d in devices if d["encrypted"]),
        "patch": {
            "fresh": sum(1 for a in ages if a <= 14),
            "mid": sum(1 for a in ages if 15 <= a <= 60),
            "stale": sum(1 for a in ages if a > 60),
        },
        "tickets": 120,
    }

    data = {
        "map": {
            "id": org["map_id"], "name": org["name"], "vertical": org["vertical"], "band": org["band"],
            "devices": len(devices), "sites": org["totals"]["sites"],
            "threat_level": threats["threat_level"], "size_id": size_id, "seed": 20261228,
            "posture": "TP-0",
        },
        "base": {"staff": len(people), "devices": len(devices)},
        "sizes": [{"id": s["id"], "label": s["label"], "band": s["band"],
                   "devices": s["devices"], "sites": s["sites"], "staff": s["staff"]} for s in sizes],
        "levels": [{"id": lv, "short": LEVEL_MEANING[lv].split(" — ")[0], "meaning": LEVEL_MEANING[lv]} for lv in variants["threat_levels"]],
        "cards": [{"id": c["id"], "title": c["title"], "level": c["level"], "csf": c["csf"],
                   "control": c["control"], "attack": c["attack"], "ocsf": c["ocsf"], "clock": c["clock"]}
                  for c in library],
        "sites": sites,
        "preview": preview,
        "postures": variants.get("tooling_postures", []),
    }

    (SITE / "variants.json").write_text(json.dumps(data, indent=2) + "\n")
    (SITE / "map.html").write_text(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    print("interactive map built:", SITE / "map.html")


if __name__ == "__main__":
    main()
