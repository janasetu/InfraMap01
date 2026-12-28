# Sizing — the ruler every number traces to

**Version** 0.1 · **Applies to** INFRAMAP-01

Every count in this map is derived from the fleet bands below, not chosen by hand.

## 1. Fleet bands

| Band | Concurrent nodes | Profile |
| :--- | :--- | :--- |
| **T0** | 10 – 250 | Local / test and pilot: one host, full composition |
| **T1** | 251 – 5,000 | Compact / field edge: single host, local database |
| **T2** | 5,001 – 50,000 | Mid-scale enterprise: clustered services |
| **T3** | 50,001 – 500,000+ | Distributed national |

Bands are contiguous and non-overlapping. A map's band is read off its device count.

## 2. Telemetry budget formulas

Per node per day:

| Flow | Cadence | Volume |
| :--- | :--- | :--- |
| Keep-alive heartbeat | 15 min ± 60 s jitter → 96/day | ≤ 512 bytes |
| Inventory and state telemetry | state-change driven, ≈ 20 events/day | ≤ 4 KB each |
| DEX samples | every 5 min, batched into the check-in | adds bytes, not messages |

Derived ceilings at the top of a band: keep-alive EPS = nodes × 96 ÷ 86,400;
telemetry EPS = nodes × 20 ÷ 86,400; aggregate is the sum.
Wake-up burst = band top ÷ dispersal window (T1 window 100 s, T2 34 s, T3 32 s).

## 3. This map (S2, 565 devices, T1)

| Measure | Value |
| :--- | :--- |
| Band | T1 (251 – 5,000) |
| Keep-alive ingress | 0.63 EPS |
| Inventory ingress | 0.13 EPS |
| Aggregate ingress | 0.76 EPS — 11% of the T1 ceiling of 6.8 EPS |
| Raw telemetry per day | about 74 MB |
| A 30-day month | about 2.0 million telemetry events |

## 4. Reference hardware for the platform host

| Band | vCPU | RAM | Storage |
| :--- | :--- | :--- | :--- |
| T0 | 8 | 32 GB | 250 GB NVMe |
| T1 | 4 | 8 GB | 100 GB NVMe |
| T2 | 16 | 64 GB | 1 TB NVMe |
| T3 | 64 (clustered) | 256 GB | 10 TB NVMe |

T0 exceeds T1 in memory on purpose: it runs the full module composition on one host.

## 5. Size table (from `conf/variants.yaml`)

| Size | Label | Band | Devices | Sites | Staff |
| :--- | :--- | :--- | ---: | ---: | ---: |
| S1 | Single-site office | T0 | 250 | 1 | 260 |
| S2 | JanSetu reference | T1 | 565 | 3 | 595 |
| S3 | District cluster | T1 | 1,000 | 4 | 1,050 |
| S4 | Multi-district programme | T1 | 2,500 | 6 | 2,600 |
| S5 | State programme, T1 top | T1 | 5,000 | 10 | 5,200 |
| S6 | State department, entry | T2 | 10,000 | 20 | 10,400 |
| S7 | State department | T2 | 25,000 | 40 | 26,000 |
| S8 | State department, T2 top | T2 | 50,000 | 60 | 52,000 |
| S9 | National programme | T3 | 60,000 | 80 | 62,000 |
