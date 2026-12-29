#!/usr/bin/env python3
"""Validate the generated InfraMap data against its own rules.

Exit code 0 = pass. Any failure prints one line per problem.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

BAD_PATTERNS = {
    "aadhaar-like 12 digits": re.compile(r"(?<!\d)\d{12}(?!\d)"),
    "pan-like": re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b"),
    "phone-like": re.compile(r"\+91[-\s]?\d{10}"),
}
BAD_KEYS = ("password", "secret", "api_key", "apikey", "private_key", "passwd")


def main() -> int:
    errors: list[str] = []
    manifest = json.loads((DATA / "manifest.json").read_text())
    people = json.loads((DATA / "people.json").read_text())
    devices = json.loads((DATA / "devices.json").read_text())
    tickets = json.loads((DATA / "tickets.json").read_text())
    org = json.loads((DATA / "org.json").read_text())
    threats = json.loads((DATA / "threats.json").read_text())

    # 1. counts
    expected = org["totals"]
    for key, got in (("staff", len(people)), ("devices", len(devices)),
                     ("tickets", len(tickets)), ("sites", expected["sites"])):
        if got != expected[key]:
            errors.append(f"count {key}: got {got}, expected {expected[key]}")

    # 2. ids unique
    for name, rows, key in (("people", people, "person_id"), ("devices", devices, "device_id"),
                            ("tickets", tickets, "ticket_id")):
        ids = [r[key] for r in rows]
        if len(ids) != len(set(ids)):
            errors.append(f"duplicate ids in {name}")

    # 3. device <-> person links
    by_person = {p["person_id"]: p for p in people}
    by_device = {d["device_id"]: d for d in devices}
    for d in devices:
        if d["assigned_to"] not in by_person:
            errors.append(f"{d['device_id']} assigned to unknown person {d['assigned_to']}")
        else:
            p = by_person[d["assigned_to"]]
            if p.get("device_id") != d["device_id"]:
                errors.append(f"person {p['person_id']} device_id mismatch")
    for p in people:
        if p.get("device_id") and p["device_id"] not in by_device:
            errors.append(f"{p['person_id']} points at unknown device {p['device_id']}")

    # 4. tokens
    for d in devices:
        if not d["serial_token"].startswith("SNT-"):
            errors.append(f"{d['device_id']} bad serial token")
        if not d["mac_token"].startswith("MCT-"):
            errors.append(f"{d['device_id']} bad mac token")
        if d["type"] == "android_tablet" and not (d["imei_token"] or "").startswith("IMT-"):
            errors.append(f"{d['device_id']} tablet without imei token")
        if d["type"] != "android_tablet" and d["imei_token"] is not None:
            errors.append(f"{d['device_id']} non-tablet with imei token")

    # 5. synthetic markers
    for rows in (people, devices, tickets):
        for r in rows:
            if r.get("synthetic") is not True:
                errors.append(f"record without synthetic marker: {r.get('person_id') or r.get('device_id') or r.get('ticket_id')}")

    # 6. emails
    for p in people:
        if not p["email"].endswith("@example.invalid"):
            errors.append(f"{p['person_id']} email not example.invalid")

    # 7. no real-identifier patterns in the fields that carry human text
    for p in people:
        for field in ("name", "email"):
            for label, pat in BAD_PATTERNS.items():
                m = pat.search(str(p.get(field, "")))
                if m:
                    errors.append(f"people.{field}: {label} pattern found: {m.group(0)[:40]}")
    for t in tickets:
        for label, pat in BAD_PATTERNS.items():
            m = pat.search(t.get("subject", ""))
            if m:
                errors.append(f"tickets.subject: {label} pattern found: {m.group(0)[:40]}")

    # 8. no secret-like keys
    def walk(obj, where):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if any(b in k.lower() for b in BAD_KEYS):
                    errors.append(f"{where}: suspicious key {k}")
                walk(v, where)
        elif isinstance(obj, list):
            for v in obj:
                walk(v, where)

    for name, obj in (("people", people), ("devices", devices), ("tickets", tickets),
                      ("threats", threats), ("org", org)):
        walk(obj, name)

    # 9. manifest digests
    for fname, meta in manifest["files"].items():
        p = DATA / fname
        if not p.exists():
            errors.append(f"manifest lists missing file {fname}")
            continue
        if hashlib.sha256(p.read_bytes()).hexdigest() != meta["sha256"]:
            errors.append(f"digest mismatch for {fname}")

    # 9b. CVE dataset present and internally consistent
    cve_path = DATA / "cve-dataset.json"
    if not cve_path.exists():
        errors.append("cve-dataset.json missing — run code/cve_sync.py")
    else:
        cve = json.loads(cve_path.read_text())
        if not cve.get("dataset_date"):
            errors.append("cve-dataset.json: no dataset_date")
        if cve.get("counts", {}).get("in_scope") != len(cve.get("entries", [])):
            errors.append("cve-dataset.json: in_scope count does not match entries")
        for e in cve.get("entries", [])[:50]:
            if not e.get("cve", "").startswith("CVE-"):
                errors.append(f"cve-dataset.json: bad id {e.get('cve')}")

    # 10. threat pack is consistent with its level
    level = int(threats["threat_level"].split("-")[1])
    for c in threats["cards"]:
        if int(c["level"].split("-")[1]) > level:
            errors.append(f"threat card {c['id']} above pack level {threats['threat_level']}")

    if errors:
        print("VALIDATION FAILED")
        for e in errors:
            print(" -", e)
        return 1
    print(f"validation passed: {len(people)} people, {len(devices)} devices, "
          f"{len(tickets)} tickets, {len(threats['cards'])} threat cards")
    return 0


if __name__ == "__main__":
    sys.exit(main())
