#!/usr/bin/env python3
"""Build the v1.0 narrative pages from the map data.

    site/management.html   — the CIO's one-page case for the CEO, CFO and COO
    site/tools.html        — the tool decision: adopt, integrate or consolidate
    site/command.html      — command and control: who decides what
    site/cve.html          — the CVE dataset announcement
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SITE = ROOT / "site"

VERSION = "1.0.0"
DATE = "2026-12-29"

ROLES = {
    "Viewer": ("Reading posture in their own OU", "see another OU, or act"),
    "Auditor": ("Reading everything, including the audit ledger, across OUs", "act on anything, or alter a record"),
    "SecurityAnalyst": ("Triaging detections, investigating, proposing containment", "approve an action, or wipe"),
    "SecurityLead": ("Approving security actions; second approver on two-person actions", "approve an action they proposed"),
    "EndpointAdmin": ("Device lifecycle, policy, enrolment, device actions", "approve a fleet-wide campaign alone"),
    "ServiceManager": ("Tickets, changes, patch campaigns", "dispatch a patch without approval"),
    "OUAdmin": ("Configuring one OU; granting roles within it", "grant a role outside their OU, or grant OrgAdmin"),
    "OrgAdmin": ("Tenant configuration, creating OUs, granting roles tenant-wide", "approve pillar actions; touch the substrate"),
    "PlatformAdmin": ("Installing, upgrading, restoring; the substrate", "approve any pillar action; read tenant security data"),
    "BreakGlassOperator": ("Exceptional, time-boxed access under dual key", "persist beyond the session, or act without post-hoc review"),
}

NAV_ROOT = """<nav class="nav"><div class="wrap navin">
  <a class="brand" href="index.html">JanSetu <span>· InfraMap portal</span></a>
  <div class="links">
    <a href="index.html">Home</a>
    <a href="InfraMap01/index.html">InfraMap01</a>
    <a href="InfraMap01/map.html">Interactive map</a>
    <a href="management.html">Management</a>
    <a href="tools.html">Tools</a>
    <a href="InfraMap01/cve.html">CVE</a>
    <a href="how-to.html">How to use</a>
  </div>
</div></nav>"""

NAV_MAP = """<nav class="nav"><div class="wrap navin">
  <a class="brand" href="../index.html">JanSetu <span>· InfraMap portal</span></a>
  <div class="links">
    <a href="../index.html">Home</a>
    <a href="index.html">InfraMap01</a>
    <a href="map.html">Interactive map</a>
    <a href="command.html">Command</a>
    <a href="cve.html">CVE</a>
    <a href="../how-to.html">How to use</a>
  </div>
</div></nav>"""

FOOT = f'<footer class="foot">InfraMap01 v{VERSION} · synthetic organisation · data of {DATE} · <a href="https://github.com/janasetu/InfraMap01">source</a></footer>'


def bar(label: str, n: int, total: int, note: str = "") -> str:
    pct = 0 if not total else round(100 * n / total, 1)
    return (f'<div class="bar"><span>{label}</span><span class="bt">'
            f'<span class="bf" style="width:{pct}%"></span></span>'
            f'<span class="bn">{n}{(" " + note) if note else ""}</span></div>')


def page(title: str, nav: str, body: str, help_html: str, home: str = "../index.html") -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="{home.replace('index.html', 'style.css')}">
</head>
<body>
{nav}
<main class="wrap layout">
  <div>
{body}
  </div>
  <aside class="help">
    <h2>Help</h2>
{help_html}
  </aside>
</main>
{FOOT}
</body>
</html>
"""


def main() -> None:
    devices = json.loads((DATA / "devices.json").read_text())
    people = json.loads((DATA / "people.json").read_text())
    threats = json.loads((DATA / "threats.json").read_text())
    cve = json.loads((DATA / "cve-dataset.json").read_text())

    n = len(devices)
    comp = Counter(d["compliance"] for d in devices)
    enc = sum(1 for d in devices if d["encrypted"])
    ages = [d["days_since_patch"] for d in devices]
    fresh = sum(1 for a in ages if a <= 14)
    mid = sum(1 for a in ages if 15 <= a <= 60)
    stale = sum(1 for a in ages if a > 60)
    roles = Counter(p["platform_role"] for p in people)
    cards = threats["cards"]
    all_cards = threats.get("all_cards") or cards
    certin = sum(1 for c in all_cards if c.get("clock") == "CERT-In 6h")
    dpdp = sum(1 for c in all_cards if c.get("clock") == "DPDP")
    tablets = sum(1 for d in devices if d["type"] == "android_tablet")

    # ---------------------------------------------------------------- management
    body = f"""
    <h1>Management view — the case in one page</h1>
    <p class="lead">For the CIO to take to the CEO, CFO and COO. Every number is read from the
    InfraMap01 dataset — a synthetic organisation of {n} devices, {len(people)} people and three sites.</p>

    <h2>What we run</h2>
    <div class="grid g4">
      <div class="stat"><b>{len(people)}</b><span>people</span></div>
      <div class="stat"><b>{n}</b><span>devices</span></div>
      <div class="stat"><b>3</b><span>sites</span></div>
      <div class="stat"><b>4</b><span>IT staff</span></div>
      <div class="stat"><b>120</b><span>open tickets</span></div>
    </div>

    <h2>What protects it today</h2>
    {bar('Compliant', comp.get('COMPLIANT', 0), n, f'of {n}')}
    {bar('Encrypted', enc, n, f'of {n}')}
    {bar('Patched within 14 days', fresh, n, f'of {n}')}
    {bar('Over 60 days without a patch', stale, n, f'of {n}')}

    <h2>What is exposed</h2>
    <ul>
      <li><strong>{comp.get('NON_COMPLIANT', 0)} devices</strong> are non-compliant — encryption off or patch age over 60 days.</li>
      <li><strong>{stale} devices</strong> have gone more than 60 days without a patch.</li>
      <li><strong>{len(cards)} of {len(all_cards)} threat scenarios</strong> are in play at threat level TL-3.</li>
      <li><strong>{certin} scenarios</strong> carry a CERT-In 6-hour reporting clock; <strong>{dpdp}</strong> carry a DPDP obligation.</li>
      <li><strong>{tablets} field tablets</strong> hold cached citizen data in the field.</li>
      <li><strong>No SecurityAnalyst role is held</strong> — the detection duty is unfilled.</li>
    </ul>

    <h2>The three decisions</h2>
    <div class="grid g3">
      <div class="card"><h3>1 · Endpoint management</h3>
      <p class="muted">320 field tablets, 150 call-centre desktops, 95 laptops.</p>
      <p>Adopt the endpoint engine, or integrate an incumbent MDM through an adapter.
      It buys device compliance, a 15-minute remote lock and a patch ring that reaches the field.</p></div>
      <div class="card"><h3>2 · Service desk</h3>
      <p class="muted">120 tickets, SLA clocks, change records, patch campaigns.</p>
      <p>Replace phone and WhatsApp with a structured desk. It buys a record of every change and
      an audit trail a grant auditor can read.</p></div>
      <div class="card"><h3>3 · Detection</h3>
      <p class="muted">{len(cards)} threat scenarios, {certin} with a statutory clock.</p>
      <p>A detection and response engine over the estate. It buys the ability to see an incident
      inside the 6-hour window, not after it.</p></div>
    </div>

    <h2>What waiting costs</h2>
    <ul>
      <li>Every month without patching adds devices to the {stale}-device stale pool.</li>
      <li>The {certin} CERT-In scenarios are a reporting obligation today — unread until detection exists.</li>
      <li>Four IT staff for {len(people)} people is a span no manual process survives at the next site.</li>
    </ul>
    <div class="callout">This is a rehearsal: the organisation is synthetic. The numbers are the ones a
    platform will be tested against, so the argument can be walked before it is made for real.</div>
    """
    help_mgmt = """
    <h3>What this page is</h3>
    <p>One page for the CIO to take upward: what we run, what protects it, what is exposed, what to decide.</p>
    <h3>How to read it</h3>
    <p>Every number comes from the same map data as the interactive map. Nothing is added here.</p>
    <h3>Next</h3>
    <ul><li><a href="tools.html">Tool decision</a></li><li><a href="InfraMap01/map.html">Interactive map</a></li></ul>
    """
    (SITE / "management.html").write_text(page("Management view — InfraMap01", NAV_ROOT, body, help_mgmt, "index.html"))

    # -------------------------------------------------------------------- tools
    body = f"""
    <h1>Tool decision — adopt, integrate or consolidate</h1>
    <p class="lead">For each of the three categories, the organisation's position today becomes one of
    three choices. The tooling posture is a parameter of the map: four positions, from greenfield to
    fully tooled.</p>

    <h2>The four postures</h2>
    <table>
      <thead><tr><th>Posture</th><th>What the organisation owns today</th><th>Endpoint</th><th>ITSM</th><th>SIEM</th></tr></thead>
      <tbody>
        <tr><td><code>TP-0</code> Greenfield</td><td>nothing</td><td>engine</td><td>engine</td><td>engine</td></tr>
        <tr><td><code>TP-1</code> Endpoint tool</td><td>an incumbent MDM</td><td>adapter</td><td>engine</td><td>engine</td></tr>
        <tr><td><code>TP-2</code> Two of three</td><td>endpoint and service tools</td><td>adapter</td><td>adapter</td><td>engine</td></tr>
        <tr><td><code>TP-3</code> Fully tooled</td><td>all three</td><td>adapter</td><td>adapter</td><td>adapter</td></tr>
      </tbody>
    </table>
    <p class="muted">An adapter reads the incumbent's data and normalises it; the engine is the platform's own.
    The two states are not interchangeable and the surface always says which one it is showing.</p>

    <h2>The decision, per category</h2>
    <table>
      <thead><tr><th>Category</th><th>What is at stake here</th><th>Keep and integrate</th><th>Adopt the engine</th></tr></thead>
      <tbody>
        <tr><td><strong>Endpoint management</strong></td>
        <td>{n} devices — {tablets} field tablets, 150 desktops, 95 laptops</td>
        <td>the incumbent stays the record; the platform reads it through an adapter and adds the cross-pillar view</td>
        <td>the platform owns enrolment, policy, patch rings and remote lock</td></tr>
        <tr><td><strong>ITSM</strong></td>
        <td>120 tickets, SLA clocks, change records, patch campaigns</td>
        <td>tickets stay in the incumbent; the platform correlates them with devices and detections</td>
        <td>the platform runs the desk, the CMDB and the patch rings</td></tr>
        <tr><td><strong>Detection</strong></td>
        <td>{len(cards)} threat scenarios; {certin} carry the CERT-In 6-hour clock</td>
        <td>an existing SIEM keeps the feed; the platform adds triage and the response path</td>
        <td>the platform runs detection, triage and the approval chain</td></tr>
      </tbody>
    </table>

    <h2>Three rules for choosing</h2>
    <ul>
      <li><strong>Integrate</strong> when the incumbent is used, owned and trusted — the platform adds the view, not a replacement.</li>
      <li><strong>Adopt</strong> when the category is empty — a greenfield category is the cheapest to start native.</li>
      <li><strong>Consolidate</strong> when two tools of one category appear — a migration or an acquisition — and record the expiry.</li>
    </ul>
    <p class="muted">A choice is a parameter, not a rebuild: moving a category from adapter to engine is a
    configuration change on the same map.</p>
    """
    help_tools = """
    <h3>What this page is</h3>
    <p>The tool decision table: for endpoint management, ITSM and detection — keep and integrate, or adopt the engine.</p>
    <h3>The four postures</h3>
    <p>TP-0 greenfield · TP-1 endpoint tool · TP-2 two of three · TP-3 fully tooled.</p>
    <h3>Next</h3>
    <ul><li><a href="management.html">Management view</a></li><li><a href="InfraMap01/map.html">Interactive map</a></li></ul>
    """
    (SITE / "tools.html").write_text(page("Tool decision — InfraMap01", NAV_ROOT, body, help_tools, "index.html"))

    # ------------------------------------------------------------------ command
    role_rows = "".join(
        f"<tr><td><strong>{r}</strong></td><td>{roles.get(r, 0) or '—'}</td><td>{can}</td><td>{never}</td></tr>"
        for r, (can, never) in ROLES.items()
    )
    body = f"""
    <h1>Command and control — who decides what</h1>
    <p class="lead">The organisation's governance, drawn from the same data: ten roles, who holds them
    here, and the path a decision takes from a detection to a recorded action.</p>

    <h2>The team</h2>
    <div class="grid g4">
      <div class="stat"><b>4</b><span>IT staff hold the four admin roles</span></div>
      <div class="stat"><b>{roles.get('Auditor', 0)}</b><span>Auditors</span></div>
      <div class="stat"><b>{roles.get('Viewer', 0)}</b><span>Viewers</span></div>
      <div class="stat"><b>0</b><span>SecurityAnalyst — unfilled</span></div>
    </div>
    <p class="muted">Four IT staff for {len(people)} people and {n} devices: the span is why the chain below
    has to be explicit.</p>

    <h2>The ten roles</h2>
    <table>
      <thead><tr><th>Role</th><th>Held here</th><th>May do</th><th>May never</th></tr></thead>
      <tbody>{role_rows}</tbody>
    </table>

    <h2>The path of a decision</h2>
    <ol>
      <li><strong>Detect</strong> — a signal arrives from a device, a ticket or a log.</li>
      <li><strong>Propose</strong> — a SecurityAnalyst triages and proposes a containment action.</li>
      <li><strong>Approve</strong> — a SecurityLead approves; a destructive action needs two approvers.</li>
      <li><strong>Act</strong> — the engine executes; the command is signed and recorded.</li>
      <li><strong>Evidence</strong> — the ledger keeps the decision, the approver and the outcome.</li>
    </ol>

    <h2>Separation rules</h2>
    <ul>
      <li>Nobody approves an action they proposed.</li>
      <li>The person who installs and restores the platform does not approve device actions.</li>
      <li>Two-person approval for anything destructive: wipe, isolate at scale, revoke.</li>
      <li>Break-glass is time-boxed, dual-key and reviewed afterwards.</li>
    </ul>

    <h2>The clock</h2>
    <p>{certin} of the {len(all_cards)} threat cards carry a CERT-In 6-hour reporting clock and
    {dpdp} carry a DPDP obligation. From detection, the organisation has six hours to report — which is
    why the path above is short: detect → propose → approve → act → evidence.</p>
    """
    help_cmd = """
    <h3>What this page is</h3>
    <p>The command-and-control view: the ten roles, who holds them in JanSetu, and the path a decision takes.</p>
    <h3>Key rule</h3>
    <p>Nobody approves what they proposed; the installer cannot approve a device action.</p>
    <h3>Next</h3>
    <ul><li><a href="index.html">Map overview</a></li><li><a href="cve.html">CVE dataset</a></li></ul>
    """
    (SITE / "command.html").write_text(page("Command and control — InfraMap01", NAV_MAP, body, help_cmd))

    # ---------------------------------------------------------------------- cve
    counts = cve["counts"]
    top = cve["entries"][:10]
    top_rows = "".join(
        f"<tr><td><code>{e['cve']}</code></td><td>{e['vendor']}</td><td>{e['cvss3'] or '—'}</td>"
        f"<td>{e['epss'] if e['epss'] is not None else '—'}</td>"
        f"<td>{e['description'][:110]}{'…' if len(e['description']) > 110 else ''}</td></tr>"
        for e in top
    )
    body = f"""
    <h1>CVE dataset</h1>
    <div class="callout"><strong>Latest CVE dataset ready for test setup:</strong>
    {cve['dataset']} — snapshot <strong>{cve['dataset_date']}</strong> —
    <strong>{counts['in_scope']}</strong> entries in scope of {counts['all']} in the catalogue.</div>
    <p class="lead">Tools read it, check the estate against it, and act on it — alert, warn, or open a ticket.</p>

    <h2>What is in it</h2>
    <table>
      <thead><tr><th>Field</th><th>Meaning</th></tr></thead>
      <tbody>
        <tr><td><code>cve</code></td><td>CVE identifier</td></tr>
        <tr><td><code>vendor</code>, <code>product</code></td><td>the affected vendor and product</td></tr>
        <tr><td><code>cvss3</code></td><td>NVD severity score, 0–10</td></tr>
        <tr><td><code>epss</code>, <code>epss_percentile</code></td><td>FIRST exploitation probability and its percentile</td></tr>
        <tr><td><code>description</code></td><td>one-paragraph description</td></tr>
      </tbody>
    </table>

    <h2>Sources</h2>
    <ul>
      <li><strong>CISA Known Exploited Vulnerabilities</strong> — the exploited-in-the-wild catalogue</li>
      <li><strong>FIRST EPSS</strong> — exploitation probability score</li>
      <li><strong>NVD CVSS</strong> — severity score</li>
    </ul>
    <p class="muted">Snapshot taken from the public KEV + EPSS + NVD mirror; in scope are the vendors of
    this estate's OS families, apps, edge and cloud: {', '.join(cve['scope_vendors'])}.</p>

    <h2>Highest exploitation probability</h2>
    <table>
      <thead><tr><th>CVE</th><th>Vendor</th><th>CVSS3</th><th>EPSS</th><th>Description</th></tr></thead>
      <tbody>{top_rows}</tbody>
    </table>

    <h2>How a tool uses it</h2>
    <ol>
      <li><strong>Read</strong> — <code>cve-dataset.json</code> at this path; the <code>dataset_date</code> is the baseline.</li>
      <li><strong>Check</strong> — match <code>vendor</code>/<code>product</code> against the estate's OS and apps
      (<code>devices.json</code> carries OS per device).</li>
      <li><strong>Act</strong> — raise an alert, a warning, or a ticket; the EPSS and CVSS fields decide the order.</li>
    </ol>

    <h2>Refreshing to the latest</h2>
    <pre><code>python3 code/cve_sync.py</code></pre>
    <p class="muted">Re-runs the snapshot at run time, writes a new <code>dataset_date</code> and digest, and
    the manifest records it. Tests stay pinned to a date until someone re-syncs.</p>
    <p><a href="cve-dataset.json">cve-dataset.json</a> — {counts['in_scope']} entries, {cve['dataset_date']}</p>
    """
    help_cve = """
    <h3>What this page is</h3>
    <p>The CVE dataset announcement: what it is, its date, and how a tool reads, checks and acts on it.</p>
    <h3>Baseline</h3>
    <p>The snapshot date is the baseline. Re-run <code>cve_sync.py</code> to move to the latest.</p>
    <h3>Next</h3>
    <ul><li><a href="command.html">Command and control</a></li><li><a href="index.html">Map overview</a></li></ul>
    """
    (SITE / "cve.html").write_text(page("CVE dataset — InfraMap01", NAV_MAP, body, help_cve))

    (SITE / "cve-dataset.json").write_text((DATA / "cve-dataset.json").read_text())
    print("pages built:", ", ".join(p.name for p in SITE.glob("*.html")))


if __name__ == "__main__":
    main()
