# Data model

**Version** 0.1 · **Applies to** INFRAMAP-01 · **Schema** `inframap-data/v0.1`

## people.json

| Field | Type | Note |
| :--- | :--- | :--- |
| `person_id` | string | `JDSF-P-nnnn` |
| `name` | string | synthetic |
| `synthetic` | bool | always `true` |
| `site` | enum | BLR, LKO, BBS |
| `ou` | string | `OU-<site>` |
| `role_title` | enum | Leadership, Finance, Audit, ProgrammeManager, Compliance, IT, ProgrammeSupport, HelplineAgent, DistrictCoordinator, QAOfficer, HubTrainer, FieldEnumerator |
| `platform_role` | enum | one of the ten platform roles; IT holds the four admin roles, Audit holds Auditor, the rest Viewer |
| `email` | string | `pNNNN@example.invalid` |
| `device_id` | string or null | the device assigned to this person |

## devices.json

| Field | Type | Note |
| :--- | :--- | :--- |
| `device_id` | string | `JDSF-D-nnnn` |
| `type` | enum | android_tablet, desktop, laptop |
| `os` | string | Android 14, Android 13, Ubuntu 22.04, Windows 11 |
| `site`, `ou` | string | from the owner |
| `assigned_to` | string | `person_id` |
| `state` | enum | ACTIVE, MAINTENANCE, DECOMMISSIONED |
| `compliance` | enum | COMPLIANT, NON_COMPLIANT |
| `encrypted` | bool | disk encryption state |
| `days_since_patch` | int | 0 – 180 |
| `serial_token`, `mac_token`, `imei_token` | string or null | synthetic tokens, never raw values; `imei_token` only on tablets |
| `token_kid` | string | key id of the token set |

## tickets.json

`ticket_id` (JDSF-T-nnnn), `subject`, `site`, `ou`, `category`
(hardware, connectivity, app, access, other), `priority` (P1–P4), `state`
(open, in_progress, resolved), `opened_at`, `device_id`.

## events-sample.jsonl

One JSON object per line: `time`, `class_uid`, `class_name`, `device_id`, `site`,
`activity`. Classes used: 5001 Device Inventory Info, 3002 Authentication,
2004 Detection Finding. A sample only — the full stream is generated at run time.

## threats.json

`threat_level` (TL-1..TL-5), `cards` (the pack in play at that level), `all_cards`
(the full library). Card fields: see `spec/Threat-Levels.md`.

## org.json, network.json, manifest.json

`org.json` — the charter summary and totals.
`network.json` — sites, VLANs, subnets, tunnels, cloud VPC, apps.
`manifest.json` — size, threat level, seed, counts and the sha256 of every data file.
