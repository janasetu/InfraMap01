#!/usr/bin/env python3
"""InfraMap01 generator.

Deterministic: the same seed and the same configuration give byte-identical output.
Synthetic only: no real person, company, identifier or address is produced.

Usage:
    python3 code/generate.py                 # base map (S2, TL-3) -> data/
    python3 code/generate.py --size S3 --threat TL-4 --out out/S3-TL4
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONF = ROOT / "conf"
DATA = ROOT / "data"
BASE_DATE = datetime(2026, 12, 28, tzinfo=timezone.utc)

FIRST = [
    "Aarav", "Aditi", "Akash", "Ananya", "Anil", "Anjali", "Arjun", "Asha",
    "Deepa", "Dev", "Divya", "Gaurav", "Geeta", "Harish", "Isha", "Jaya",
    "Kabir", "Kavita", "Kiran", "Lakshmi", "Manish", "Meera", "Mohan", "Nandini",
    "Neha", "Nikhil", "Nisha", "Pankaj", "Pooja", "Prakash", "Priya", "Rahul",
    "Rajesh", "Rani", "Ravi", "Rekha", "Rohit", "Sadhana", "Sameer", "Sangeeta",
    "Sanjay", "Shalini", "Shankar", "Shreya", "Sneha", "Sunil", "Swati", "Usha",
    "Vandana", "Varun", "Vijay", "Vinod", "Yash", "Zoya", "Ira", "Om",
]

LAST = [
    "Acharya", "Barman", "Behera", "Bose", "Chakraborty", "Chatterjee", "Das",
    "Dash", "Dutta", "Ganguly", "Ghosh", "Gupta", "Jena", "Joshi", "Kulkarni",
    "Kumar", "Mahapatra", "Majumdar", "Mishra", "Mohanty", "Nair", "Nayak",
    "Padhi", "Panda", "Patel", "Patnaik", "Pradhan", "Prasad", "Rao", "Rath",
    "Rout", "Sahu", "Sarkar", "Saxena", "Sen", "Sharma", "Shukla", "Singh",
    "Sinha", "Srivastava", "Swain", "Tripathy", "Varma", "Verma", "Yadav",
]

TICKET_SUBJECTS = [
    "Tablet screen cracked after a fall",
    "Tablet will not charge",
    "Field app crashes on form submit",
    "No mobile data at the block office",
    "Sync stuck at 0 per cent since morning",
    "Cannot log in after a password reset",
    "Desktop freezes during a call",
    "Headset not detected on the call-centre desktop",
    "SIM replacement requested for a field tablet",
    "App update not applied after overnight push",
    "Certificate warning on the sync screen",
    "Grievance portal returns a blank page",
    "Printer queue stuck in the training room",
    "New enumerator needs a device and an account",
    "Device reported lost in transit",
]


def allocate(total: int, weights: dict[str, float]) -> dict[str, int]:
    """Largest-remainder allocation so the parts always sum to total."""
    keys = list(weights)
    wsum = sum(weights.values()) or 1.0
    raw = {k: total * weights[k] / wsum for k in keys}
    base = {k: int(raw[k]) for k in keys}
    left = total - sum(base.values())
    order = sorted(keys, key=lambda k: (-(raw[k] - base[k]), k))
    for k in order[:left]:
        base[k] += 1
    return base


def load_conf() -> tuple[dict, dict, dict, dict]:
    map_conf = yaml.safe_load((CONF / "map.yaml").read_text())
    variants = yaml.safe_load((CONF / "variants.yaml").read_text())
    threats = yaml.safe_load((CONF / "threat-library.yaml").read_text())
    network = yaml.safe_load((CONF / "network.yaml").read_text())
    return map_conf, variants, threats, network


def token(seed: int, kind: str, value: str) -> str:
    digest = hashlib.sha256(f"{seed}|{kind}|{value}".encode()).hexdigest()[:12].upper()
    return {"serial": "SNT-", "mac": "MCT-", "imei": "IMT-"}[kind] + digest


def build(map_conf: dict, variants: dict, size_id: str, threat: str, seed_override: int | None = None) -> dict:
    seed = int(seed_override if seed_override is not None else map_conf["map"]["seed"])
    rng = random.Random(seed)
    sizes = {s["id"]: s for s in variants["sizes"]}
    size = sizes[size_id]
    sites = map_conf["organisation"]["sites"]

    # --- people ---------------------------------------------------------
    staff_total = int(size["staff"])
    site_weights = {s["id"]: float(s["staff"]) for s in sites}
    site_staff = allocate(staff_total, site_weights)

    people: list[dict] = []
    pid = 0
    role_weights: dict[str, dict[str, float]] = {}
    for s in sites:
        role_weights[s["id"]] = {r: float(n) for r, n in s["roles"].items()}

    for s in sites:
        sid = s["id"]
        roles = allocate(site_staff[sid], role_weights[sid])
        for role, n in roles.items():
            for _ in range(n):
                pid += 1
                person_id = f"JDSF-P-{pid:04d}"
                name = f"{rng.choice(FIRST)} {rng.choice(LAST)}"
                people.append({
                    "person_id": person_id,
                    "name": name,
                    "synthetic": True,
                    "site": sid,
                    "ou": f"OU-{sid}",
                    "role_title": role,
                    "platform_role": platform_role(role, pid),
                    "email": f"p{pid:04d}@example.invalid",
                })

    # --- devices --------------------------------------------------------
    devices_total = int(size["devices"])
    mix = variants["fleet_mix"]
    type_counts = allocate(devices_total, {k: float(v) for k, v in mix.items()})

    def pick(pool: list[dict], taken: set[str], n: int) -> list[dict]:
        out = [p for p in pool if p["person_id"] not in taken][:n]
        return out

    taken: set[str] = set()
    assigned: dict[str, list[dict]] = {}

    def take(device_type: str, pool: list[dict]) -> None:
        need = type_counts.get(device_type, 0) - len(assigned.get(device_type, []))
        if need <= 0:
            return
        chosen = pick(pool, taken, need)
        assigned.setdefault(device_type, []).extend(chosen)
        taken.update(p["person_id"] for p in chosen)

    def site_pool(sid: str) -> list[dict]:
        return [p for p in people if p["site"] == sid]

    take("android_tablet", [p for p in people if p["role_title"] == "FieldEnumerator"])
    take("android_tablet", people)
    take("desktop", [p for p in people if p["role_title"] == "HelplineAgent"])
    take("desktop", [p for p in people if p["role_title"] == "DistrictCoordinator"])
    take("desktop", [p for p in people if p["role_title"] == "QAOfficer"])
    take("desktop", people)
    take("laptop", [p for p in people if p["role_title"] == "HubTrainer"])
    take("laptop", site_pool("BLR"))
    take("laptop", people)

    owner_of: dict[str, str] = {}
    for dtype, persons in assigned.items():
        for p in persons:
            owner_of[p["person_id"]] = dtype

    devices: list[dict] = []
    did = 0
    for p in people:
        dtype = owner_of.get(p["person_id"])
        if dtype is None:
            continue
        did += 1
        device_id = f"JDSF-D-{did:04d}"
        os_name = pick_os(dtype, rng)
        days = patch_age(rng)
        encrypted = rng.random() < 0.93
        compliant = encrypted and days <= 60
        devices.append({
            "device_id": device_id,
            "synthetic": True,
            "type": dtype,
            "os": os_name,
            "site": p["site"],
            "ou": p["ou"],
            "assigned_to": p["person_id"],
            "state": rng.choice(["ACTIVE"] * 48 + ["MAINTENANCE"] + ["DECOMMISSIONED"]),
            "compliance": "COMPLIANT" if compliant else "NON_COMPLIANT",
            "encrypted": encrypted,
            "days_since_patch": days,
            "serial_token": token(seed, "serial", f"S-{did}"),
            "mac_token": token(seed, "mac", f"M-{did}"),
            "imei_token": token(seed, "imei", f"I-{did}") if dtype == "android_tablet" else None,
            "token_kid": "k1",
        })
        p["device_id"] = device_id

    for p in people:
        p.setdefault("device_id", None)

    # --- tickets --------------------------------------------------------
    tickets = []
    for i in range(1, 121):
        opened = BASE_DATE - timedelta(days=rng.randint(0, 29), hours=rng.randint(0, 23))
        priority = rng.choice(["P1", "P2", "P2", "P3", "P3", "P3", "P4"])
        state = rng.choice(["open", "in_progress", "in_progress", "resolved", "resolved"])
        site = rng.choice(["BLR", "LKO", "LKO", "BBS", "BBS", "BBS"])
        tickets.append({
            "ticket_id": f"JDSF-T-{i:04d}",
            "synthetic": True,
            "subject": rng.choice(TICKET_SUBJECTS),
            "site": site,
            "ou": f"OU-{site}",
            "category": rng.choice(["hardware", "connectivity", "app", "access", "other"]),
            "priority": priority,
            "state": state,
            "opened_at": opened.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "device_id": rng.choice(devices)["device_id"] if devices else None,
        })

    # --- event sample ---------------------------------------------------
    events = []
    sample = devices[:60]
    for d in sample:
        base = BASE_DATE.replace(hour=0, minute=0, second=0)
        for k in range(4):
            t = base + timedelta(minutes=rng.randint(0, 1439))
            events.append({
                "time": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "class_uid": 5001,
                "class_name": "Device Inventory Info",
                "device_id": d["device_id"],
                "site": d["site"],
                "activity": "inventory_sync",
            })
    for d in sample[:20]:
        t = BASE_DATE.replace(hour=rng.randint(0, 23), minute=rng.randint(0, 59))
        events.append({
            "time": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "class_uid": 3002,
            "class_name": "Authentication",
            "device_id": d["device_id"],
            "site": d["site"],
            "activity": rng.choice(["logon_success", "logon_failure"]),
        })
    for d in sample[:8]:
        t = BASE_DATE.replace(hour=rng.randint(0, 23), minute=rng.randint(0, 59))
        events.append({
            "time": t.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "class_uid": 2004,
            "class_name": "Detection Finding",
            "device_id": d["device_id"],
            "site": d["site"],
            "activity": "policy_violation",
        })
    events.sort(key=lambda e: e["time"])

    # --- threat pack ----------------------------------------------------
    cards = yaml_threats()
    pack = [c for c in cards if level_rank(c["level"]) <= level_rank(threat)]

    return {
        "people": people,
        "devices": devices,
        "tickets": tickets,
        "events": events,
        "threats": {"threat_level": threat, "cards": pack, "all_cards": cards},
    }


def yaml_threats() -> list[dict]:
    return yaml.safe_load((CONF / "threat-library.yaml").read_text())["cards"]


def level_rank(level: str) -> int:
    return int(level.split("-")[1])


def platform_role(role_title: str, pid: int) -> str:
    if role_title == "IT":
        return ["OrgAdmin", "SecurityLead", "EndpointAdmin", "ServiceManager"][(pid - 1) % 4]
    if role_title == "Audit":
        return "Auditor"
    return "Viewer"


def pick_os(dtype: str, rng: random.Random) -> str:
    if dtype == "android_tablet":
        return rng.choice(["Android 14"] * 7 + ["Android 13"] * 3)
    if dtype == "desktop":
        return rng.choice(["Ubuntu 22.04"] * 2 + ["Windows 11"])
    return rng.choice(["Ubuntu 22.04"] * 3 + ["Windows 11"] * 2)


def patch_age(rng: random.Random) -> int:
    band = rng.choice(["fresh"] * 5 + ["mid"] * 3 + ["stale"] * 2)
    if band == "fresh":
        return rng.randint(0, 14)
    if band == "mid":
        return rng.randint(15, 60)
    return rng.randint(61, 180)


def write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="S2")
    ap.add_argument("--threat", default=None)
    ap.add_argument("--out", default=str(DATA))
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    map_conf, variants, threats, network = load_conf()
    threat = args.threat or map_conf["map"]["threat_level"]
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    built = build(map_conf, variants, args.size, threat, args.seed)

    write_json(out / "people.json", built["people"])
    write_json(out / "devices.json", built["devices"])
    write_json(out / "tickets.json", built["tickets"])
    with (out / "events-sample.jsonl").open("w") as fh:
        for e in built["events"]:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    write_json(out / "threats.json", built["threats"])

    org = {
        "synthetic": True,
        "map_id": map_conf["map"]["id"],
        "name": map_conf["map"]["name"],
        "vertical": map_conf["map"]["vertical"],
        "band": map_conf["map"]["band"],
        "sites": map_conf["organisation"]["sites"],
        "totals": {
            "staff": len(built["people"]),
            "devices": len(built["devices"]),
            "tickets": len(built["tickets"]),
            "sites": len(map_conf["organisation"]["sites"]),
        },
    }
    write_json(out / "org.json", org)
    write_json(out / "network.json", network)

    files = {}
    for f in sorted(out.iterdir()):
        if f.name == "manifest.json" or not f.is_file():
            continue
        files[f.name] = {
            "bytes": f.stat().st_size,
            "sha256": hashlib.sha256(f.read_bytes()).hexdigest(),
        }
    manifest = {
        "schema": "inframap-data/v0.1",
        "map_id": map_conf["map"]["id"],
        "size": args.size,
        "threat_level": threat,
        "seed": args.seed if args.seed is not None else map_conf["map"]["seed"],
        "synthetic": True,
        "counts": org["totals"],
        "files": files,
    }
    cve_path = out / "cve-dataset.json"
    if cve_path.exists():
        cve = json.loads(cve_path.read_text())
        manifest["cve"] = {
            "dataset": cve.get("dataset"),
            "dataset_date": cve.get("dataset_date"),
            "in_scope": cve.get("counts", {}).get("in_scope"),
        }
    write_json(out / "manifest.json", manifest)
    print(json.dumps(manifest["counts"]))


if __name__ == "__main__":
    main()
