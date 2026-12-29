#!/usr/bin/env python3
"""Post-process the built pages: clean URLs, shared nav with the brand mark, favicon.

Run after the builders:
    python3 code/clean_links.py            # rewrites site/*.html in place
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

ROOT_ITEMS = [
    ("Home", "index"),
    ("InfraMap01", "InfraMap01/"),
    ("Interactive map", "InfraMap01/map"),
    ("Management", "management"),
    ("Tools", "tools"),
    ("CVE", "InfraMap01/cve"),
    ("How to use", "how-to"),
]

MAP_ITEMS = [
    ("Home", "../"),
    ("InfraMap01", "index"),
    ("Interactive map", "map"),
    ("Command", "command"),
    ("CVE", "cve"),
    ("Management", "../management"),
    ("Tools", "../tools"),
    ("How to use", "../how-to"),
]


def nav_html(prefix: str, active: str) -> str:
    items = ROOT_ITEMS if prefix == "" else MAP_ITEMS
    links = "".join(
        f'<a{" class=\"on\"" if label == active else ""} href="{href}">{label}</a>'
        for label, href in items
    )
    return (
        '<nav class="nav"><div class="wrap navin">\n'
        f'  <a class="brand" href="{prefix}index"><img src="{prefix}brand/logo-mark.png" alt="JanSetu" height="30">'
        '<span>· InfraMap portal</span></a>\n'
        f'  <div class="links">{links}</div>\n'
        '</div></nav>'
    )


def transform(html: str, prefix: str) -> str:
    m = re.search(r'<a[^>]*class="on"[^>]*>([^<]+)</a>', html)
    active = m.group(1).strip() if m else ""
    html = re.sub(r'<nav class="nav">.*?</nav>', lambda _: nav_html(prefix, active), html,
                  count=1, flags=re.S)

    if 'rel="icon"' not in html:
        head = (f'<link rel="icon" href="{prefix}brand/favicon-32.png">\n'
                f'<link rel="apple-touch-icon" href="{prefix}brand/apple-touch-icon.png">\n')
        html = html.replace("</head>", head + "</head>", 1)

    # clean URLs: drop .html, and turn InfraMap01/index into the directory form
    html = re.sub(r'href="([^"]+?)\.html"', r'href="\1"', html)
    html = html.replace('href="InfraMap01/index"', 'href="InfraMap01/"')
    return html


def main() -> None:
    n = 0
    for f in sorted(SITE.glob("*.html")):
        f.write_text(transform(f.read_text(), "../"))
        n += 1
    print(f"cleaned {n} pages in {SITE}")


if __name__ == "__main__":
    main()
