# Outputs — Real Madrid: The Business of Football

This directory contains exported analytical results and validation evidence. It does not contain source notebooks, raw/cleaned master datasets, Power BI report files, or PDF narrative reports.

## Contents

| Folder | Source | Contents |
|---|---|---|
| `01_Exploratory_Analysis/` | Phase 5.1 | 13 profiling CSV exports and manifest |
| `02_Sporting_Performance/` | Phase 5.2 | Sporting KPI/coverage/reconciliation CSVs, charts, methodology and manifest |
| `03_Player_Analytics/` | Phase 5.3 | CSV tables extracted from cached notebook outputs |
| `04_Transfer_Analytics/` | Phase 5.4 | CSV tables extracted from cached notebook outputs |
| `05_Financial_Analytics/` | Phase 5.5 | CSV tables extracted from cached notebook outputs |
| `06_Strategic_Analysis/` | Phase 5.6 | CSV tables extracted from cached notebook outputs |
| `07_Database_Validation/` | Phases 4.11–4.16 | Audit reports, validation outputs, reconciliation evidence and selected remediation audit artefacts |

## Important phase chronology

The validation folders preserve historical phase snapshots. They are not all expected to show identical counts because later phases made controlled changes to derivative datasets:

- Phase 4.11 audits the earlier eleven-season player-stat release.
- Phase 4.12 validates an earlier match/competition master snapshot (630 match rows, including 629 played and one cancelled).
- Phase 4.13 documents controlled remediation, including the harmonised competition-player data and related audit evidence.
- Phase 4.16 documents the later master/database release (631 match rows, including 630 played and one cancelled).

Do not combine or overwrite these phase snapshots. Use the Phase 4.16 release as the later master handoff where the project documentation identifies it as authoritative. The older audit results remain useful historical evidence of how the dataset evolved.

## What is intentionally excluded

- Phase 4.13 cleaned master CSVs and harmonised master datasets: keep these in `Data/Cleaned/` or the designated master-data location, not here.
- Python notebooks and scripts: keep in `Python/`.
- SQL deployment scripts: keep in `SQL/`.
- Power BI files and screenshots: keep in `PowerBI/` and `Assets/`.
- Narrative analytical reports: keep in `Reports/`.

## Reproducibility

The Phase 5.1 and Phase 5.2 exports were supplied as output ZIP archives and are included as exported. This package does not rerun notebooks or query Neon. For Phases 5.3–5.6, CSV tables were extracted from cached DataFrame outputs embedded in the supplied notebooks. These are saved notebook snapshots, not fresh database extracts.

For database validation, distinguish offline package checks and historical audit evidence from a successful execution against the live Neon database. The presence of validation SQL or a validation report does not by itself prove the current live database state.


## Phase 5.3–5.6 cached output extraction

- `Player_Analytics/`: 48 CSV tables extracted from cached notebook display outputs.
- `Transfer_Analytics/`: 18 CSV tables extracted from cached notebook display outputs.
- `Financial_Analytics/`: 20 CSV tables extracted from cached notebook display outputs.
- `Strategic_Analysis/`: 23 CSV tables extracted from cached notebook display outputs.
