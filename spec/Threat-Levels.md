# Threat levels

**Version** 0.1 · **Applies to** INFRAMAP-01

A threat level is a parameter of the map. It selects which cards of the threat library are
in play; it does not change the estate. The same organisation can be tested at any level.

| Level | Name | Who is assumed | Cards in play |
| :--- | :--- | :--- | :--- |
| **TL-1** | Baseline | Opportunistic; commodity; no targeted adversary | TC-01, TC-05, TC-07 |
| **TL-2** | Elevated | Organised crime; commodity ransomware; phishing | + TC-03, TC-04 |
| **TL-3** | Substantial | Targeted activity; some capability; insider risk | + TC-02, TC-06, TC-09 |
| **TL-4** | High | Well-resourced, persistent | + TC-08, TC-10, TC-11 |
| **TL-5** | Critical | Nation-state, supply chain, critical infrastructure grade | + TC-12 |

A card enters the pack when `card.level <= map.threat_level`. The pack is written into
`data/threats.json` at generation time; the full library stays in `conf/threat-library.yaml`.

## Card fields

| Field | Meaning |
| :--- | :--- |
| `id` | TC-nn |
| `title`, `summary` | What happens |
| `level` | The level at which the card enters the pack |
| `csf` | NIST CSF 2.0 category the scenario asserts |
| `control` | NIST SP 800-53 control identifier |
| `attack` | MITRE ATT&CK technique identifier(s); empty where the event is not adversarial |
| `ocsf` | OCSF class UID(s) the scenario produces |
| `clock` | Statutory clock the scenario exercises: `CERT-In 6h`, `DPDP`, or `none` |
| `assertion` | The one-sentence pass condition for the scenario |

## Raising the level

Raising the level adds cards; it never removes one. A map tested at TL-4 is also tested at
TL-1 through TL-3. The pack is cumulative by construction.
