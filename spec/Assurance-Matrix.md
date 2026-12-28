# Assurance matrix

**Version** 0.1 · **Applies to** INFRAMAP-01

One row per threat card: the frame, the control, the technique, the schema, the clock and
the assertion a run must satisfy. This is the traceability spine — requirement to control
to test to evidence.

Frames used: **NIST CSF 2.0** (the frame), **NIST SP 800-53** (controls), **MITRE ATT&CK**
(scenario coverage), **OCSF** (telemetry schema), **CERT-In** and **DPDP** (the Indian clocks).

| Card | Scenario | CSF 2.0 | 800-53 | ATT&CK | OCSF | Clock | Level |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TC-01 | Lost or stolen field tablet | PR.DS | AC-19 | T1409 | 5001 | DPDP | TL-1 |
| TC-02 | Field credentials scraping e-KYC at 02:10 | DE.AE | AC-2 | T1078 | 3002 | CERT-In 6h | TL-3 |
| TC-03 | Credential stuffing on the grievance portal | DE.CM | AC-7 | T1110.004 | 3002 | — | TL-2 |
| TC-04 | Malware on a call-centre desktop | DE.CM | SI-3 | T1204 | 2004 | CERT-In 6h | TL-2 |
| TC-05 | Personal app on a field tablet | PR.PS | CM-7 | T1204 | 5001 | — | TL-1 |
| TC-06 | Unpatched desktop hit by a known CVE | ID.RA | SI-2 | T1203 | 2004 | CERT-In 6h | TL-3 |
| TC-07 | Certificate expiry breaks tablet sync | PR.PS | SC-17 | — | 4001 | — | TL-1 |
| TC-08 | Rogue API client with a leaked e-KYC token | PR.AA | AC-6 | T1078.004 | 3002 | CERT-In 6h | TL-4 |
| TC-09 | SIM swap on a field tablet | PR.AA | IA-4 | T1451 | 5001 | — | TL-3 |
| TC-10 | Insider bulk export of citizen records | DE.CM | AU-6 | T1213 | 1007 | DPDP | TL-4 |
| TC-11 | Ransomware on the citizen portal workload | RS.MA | CP-9 | T1486 | 2004 | CERT-In 6h | TL-4 |
| TC-12 | Tampered APK update pushed to field tablets | GV.SC | SI-7 | T1195.002 | 5001 | CERT-In 6h | TL-5 |

## Coverage read-out

- **CSF functions touched:** GV, ID, PR, DE, RS. RC (Recover) appears only in the TC-11 assertion, not as a card's category — a gap to close.
- **ATT&CK:** Enterprise and Mobile matrices; 11 of 12 cards carry a technique, TC-07 is
  an availability event with no adversary technique.
- **Clocks:** 8 of 12 cards carry a statutory clock — CERT-In 6-hour on 6, DPDP on 2; 4 carry none.
- **OCSF classes used:** 1007, 2004, 3002, 4001, 5001.

## The clocks

- **CERT-In** — an incident listed in the directions of 28 April 2022 must be reported
  within 6 hours of noticing it; logs kept for a rolling 180 days, in Indian jurisdiction.
  In a run the assertion is: incident opened at simulated 02:10, report due by 08:10.
- **DPDP** — no real personal data; identifiers tokenised; breach notification measured
  from the moment of noticing.
