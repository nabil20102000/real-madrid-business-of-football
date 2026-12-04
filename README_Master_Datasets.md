# Real Madrid — Master Datasets

**Authoritative package referenced:** `Real_Madrid_Master_Datasets_Phase_4_16_2026-11-19.zip`  
**Release:** Phase 4.16 · 19 November 2026

## Project scope

- **Baseline season:** 2015/16.
- **Main analysis period:** 2016/17–2025/26.
- **Club focus:** Real Madrid men's first team for sporting, player and transfer data.
- Financial records may use standalone club or consolidated group reporting per the source period and must retain their entity-scope distinction.

## Master CSV files and Phase 4.16 counts

The following counts were checked against the CSV files inside the Phase 4.16 master ZIP, rather than copied from the earlier 18 November inventory.

| File | Records | Contents |
|---|---:|---|
| `Real_Madrid_All_Matches.csv` | 631 | Match records, including 630 played matches and one cancelled fixture. |
| `Real_Madrid_Match_Team_Stats.csv` | 631 | Match-level team records; 616 detailed Sports Reference match-log rows and 15 result-only rows without detailed team logs. |
| `Real_Madrid_Player_Season_Stats.csv` | 386 | Player-season aggregate records. |
| `Real_Madrid_Player_Competition_Stats.csv` | 343 | Player-competition aggregate records in the Phase 4.16 release. |
| `Real_Madrid_Player_Match_Stats.csv` | 0 | Header-only template; no individual player-by-match source data was supplied. |
| `Real_Madrid_Transfers.csv` | 214 | Transfer transaction overview: 82 arrivals and 132 departures. |
| `Real_Madrid_Player_ID_Crosswalk.csv` | 157 | Player identity crosswalk used by the core model. |
| `Player_Name_Alias_Crosswalk.csv` | 159 | Alias-level crosswalk; distinct from the 157-row player ID crosswalk. |
| `Real_Madrid_Financials.csv` | 204 | Extracted financial observations; preserve metric, period, scope, segment and unit. |
| `Real_Madrid_Trophies.csv` | 23 | Derived trophy records, with official-validation caveats. |
| `Real_Madrid_La_Liga_Standings.csv` | 11 | One Real Madrid league-standing record per season. |

Supporting release artefacts include `Dataset_Inventory.csv`, `Data_Quality_Log.csv`, `Source_Register.csv`, `Data_Dictionary.csv`, `Data_Model_Grain_Map.csv`, validation checks and the Phase 4.16 validation report.

## Important interpretation notes

### Matches and team match statistics

The Phase 4.16 match table contains 631 rows: 630 played matches and one cancelled fixture. Score-based performance KPIs should use eligible played matches, not all event rows.

The team-stat table also contains 631 rows. The Phase 4.16 documentation identifies 616 detailed team match-log rows and 15 result-only rows. Apply the relevant availability indicator before analysing possession, attendance, formations or other detailed team statistics.

### Player statistics

- Player-season aggregates contain 386 rows.
- Player-competition aggregates contain 343 rows.
- Player-match statistics contain zero rows; do not infer individual player-match performance from team match logs.
- `RMPLR-*` player IDs are provisional name-derived keys, not official FBref or Transfermarkt IDs.
- The 157-row player ID crosswalk and 159-row alias crosswalk are different artefacts with different grains; do not treat their counts as contradictory.

### Transfer data

- All 214 supplied transaction rows are retained.
- Exact transfer dates were not supplied consistently and must not be inferred.
- Numeric fees are retained where available; loan fees and permanent fees remain distinct.
- Missing or undisclosed fees are not zero.
- Transfermarkt reported fees are not audited club cash-flow amounts.

### Financial data

- The reporting basis is standalone club accounts through 2020/21 and consolidated group reporting from 2021/22.
- The 2025/26 budget and official results announcement are different data types; do not treat budget figures as actual results.
- The 2025/26 announcement has metric-specific scope; preserve the source notes.
- Marketing revenue is not consistently split into sponsorship and merchandising across the period.

## Data handling

Keep original uploaded sources unchanged in `Data/Raw/`. Place cleaned and curated master CSVs in the appropriate cleaned/master location. Do not duplicate raw source workbooks into the repository's `Excel/` folder. Review the release's data-quality log before analysis.

## Before production use

1. Review provisional player-name keys and aliases.
2. Verify transfer dates and fee details where transaction-level precision is required.
3. Collect player-by-match data if match-level player analysis is required.
4. Check official validation fields before publishing trophy and standings claims.
5. Complete outstanding source URL, retrieval-date and licence documentation.
6. Validate the actual Neon database against the release-specific counts before claiming a successful live load.

