# InfraMap — specification

**Version** 1.0 · **Status** released · **Applies to** INFRAMAP-01

An InfraMap is a synthetic organisation rendered as data: its people, devices, network,
policies, tickets, threat library and scenarios, generated deterministically from a seed.
It exists so a security platform can be tested end to end without a real estate.

## 1. What an InfraMap is

| Part | Question it answers | Where it lives |
| :--- | :--- | :--- |
| `conf/` | What organisation is this, at what size, at what threat level? | `map.yaml`, `variants.yaml`, `threat-library.yaml`, `network.yaml`, `policies.yaml` |
| `spec/` | What do the fields mean and what rules bind them? | this folder |
| `code/` | How is the data built and checked? | `generate.py`, `validate.py`, `build_site.py` |
| `data/` | What is the generated map? | `people.json`, `devices.json`, `tickets.json`, `events-sample.jsonl`, `threats.json`, `org.json`, `network.json`, `manifest.json` |
| `site/` | How is it published? | `index.html`, `catalogue.json` |

## 2. Rules

1. **Synthetic only.** No real person, company, registration number, phone number,
   Aadhaar, PAN or address. Every record carries `"synthetic": true`. Emails use
   `example.invalid`. Identifiers are tokens, never raw values.
2. **Deterministic.** The same seed and the same configuration produce byte-identical
   output. `manifest.json` records the sha256 of every data file.
3. **A variant is parameters, not a copy.** `conf/variants.yaml` holds the size table and
   the threat-level list; `code/generate.py` builds any combination from them.
4. **Size is derived, not guessed.** Counts come from `spec/Sizing.md`; the band
   (T0–T3) follows from the device count.
5. **No credentials.** Nothing in this repository is a secret, a key or a token that
   opens anything. The `*_token` fields are synthetic identifiers, not credentials.
6. **One map, one organisation.** The map describes one organisation; its sites are
   organisational units inside it.

## 3. The variant model

```
size (S1..S9)  x  threat level (TL-1..TL-5)  x  tooling posture (TP-0..TP-3)  =  180 variants
```

- A **size** sets staff, devices, sites and band.
- A **threat level** selects the scenario pack: every threat card whose `level` is at or
  below the chosen level is in play.
- A **tooling posture** sets what the organisation already owns: TP-0 greenfield, TP-1 an
  endpoint tool, TP-2 two of three, TP-3 fully tooled — an engine or an adapter per category.
- The fleet mix is held constant across sizes: 56.6% Android tablets, 26.5% desktops,
  16.8% laptops.

Variant generation currently scales people and devices on the base three-site topology;
fanning the site count out per the size table is a P2 item (see `PLAN.md`).

## 4. Lifecycle

1. Edit `conf/` — the only source of truth.
2. `python3 code/generate.py` — rebuild `data/`.
3. `python3 code/validate.py` — the gate; CI runs the same script.
4. `python3 code/build_site.py` — rebuild `site/`.
5. Commit the config, the data and the site together. A published map is immutable:
   changing it is a new version, not an edit in place.

## 4a. The CVE dataset

`data/cve-dataset.json` is a pinned snapshot of CISA KEV + EPSS + NVD CVSS, filtered to the
estate's vendors. `code/cve_sync.py` refreshes it; the manifest records its date and digest.
The date is the baseline: a tool reads, checks the estate against it, and acts.

## 5. What this map is not

It is not a deployment, not a threat intelligence feed, and not a claim of compliance.
It is a fixture: the organisation a platform is tested against.
