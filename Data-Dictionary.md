# Data Dictionary — Real Madrid: The Business of Football

This document describes the principal analytical entities, fields and measures used by the project. It is aligned to the Phase 4.16 master dataset release. For exact column-level definitions, consult the `Data_Dictionary.csv` and `Data_Model_Grain_Map.csv` included in that release.

## 1. Project scope

- Baseline season: 2015–16.
- Main analysis period: 2016–17 to 2025–26.
- Club scope: Real Madrid men's first team.
- Domains: matches, team match statistics, player season/competition aggregates, transfers, financial observations, trophies and La Liga standings.

## 2. Master datasets

| Dataset | Grain / contents | Main source family |
|---|---|---|
| `Real_Madrid_All_Matches.csv` | One row per match | FBref match logs and competition/source reconciliation |
| `Real_Madrid_Match_Team_Stats.csv` | One row per match/team record; some rows are result-only | FBref team match logs and result sources |
| `Real_Madrid_Player_Season_Stats.csv` | One row per player-season aggregate | FBref |
| `Real_Madrid_Player_Competition_Stats.csv` | One row per player-competition aggregate | FBref and supported competition exports |
| `Real_Madrid_Player_Match_Stats.csv` | Player-match template; currently zero records | No player-match source populated |
| `Real_Madrid_Transfers.csv` | One row per transaction event | Transfermarkt overview |
| `Real_Madrid_Player_ID_Crosswalk.csv` | Player identity mapping | Project-generated cross-source matching |
| `Player_Name_Alias_Crosswalk.csv` | One row per observed player-name alias | Project-generated identity audit |
| `Real_Madrid_Financials.csv` | One row per reported financial metric/period/scope/segment | Real Madrid official financial documents |
| `Real_Madrid_Trophies.csv` | One row per derived trophy record | Official competition/club sources; validation caveats apply |
| `Real_Madrid_La_Liga_Standings.csv` | One row per Real Madrid league season | League standings sources and official validation |

## 3. Common field definitions

| Field | Meaning | Notes |
|---|---|---|
| `match_id` | Project match identifier | Use as the match-level key where validated. |
| `season` | Football season label | Keep distinct from competition edition. |
| `competition` | Competition name | Standardised project label. |
| `competition_edition` | Specific tournament edition/year | Important for cross-calendar-year tournaments. |
| `match_date` | Match date | Retain source date and timezone assumptions where applicable. |
| `player_id` | Project player key | Provisional; not an official external ID. |
| `player_name` | Player display name | Alias variations are tracked separately. |
| `appearances` / `starts` | Season-level playing participation | Aggregate statistics, not match-level records. |
| `minutes` / `minutes_played` | Aggregate playing minutes | Validate source field naming and units per dataset. |
| `goals` / `assists` | Player aggregate output | Coverage varies by source and competition. |
| `transfer_id` | Project transaction identifier | One row per recorded transaction event. |
| `transfer_type` / `direction` | Transaction classification | Keep arrivals, departures, loans, returns and internal promotions distinct. |
| `fee` / `fee_currency` | Source-reported transfer amount | Missing/undisclosed is not zero; not audited cash flow. |
| `reporting_period` | Financial reporting period | May not align exactly with football season. |
| `metric_name` | Financial metric label | Do not merge unlike definitions. |
| `entity_scope` | Standalone club or consolidated group scope | Critical for longitudinal comparability. |
| `original_unit` | Unit as reported by source | Preserve before EUR normalisation. |
| `segment` | Reporting segment where supplied | Do not aggregate segments without checking scope. |

## 4. Calculated KPIs

| KPI | Calculation | Guardrail |
|---|---|---|
| Win percentage | Wins / eligible played matches × 100 | Exclude cancelled/non-played fixtures. |
| Goals per match | Goals scored / eligible played matches | Use the same match population as denominator. |
| Goal difference | Goals scored − goals conceded | Match population must be consistent. |
| Goals per 90 | Goals / minutes played × 90 | Require valid positive minutes. |
| Assists per 90 | Assists / minutes played × 90 | Require valid positive minutes and source coverage. |
| Goal contributions per 90 | (Goals + assists) / minutes played × 90 | Validate component definitions. |
| Net transfer spend | Defined incoming expenditure − defined outgoing income | Only if comparable numeric fee coverage and classification support it. |
| Revenue growth | (Current − prior comparable revenue) / prior comparable revenue × 100 | Same metric definition, scope and reporting basis. |
| Net profit margin | Net profit / revenue × 100 | Use compatible period and entity scope. |

## 5. Data quality and interpretation rules

1. Match records must be unique at the documented match grain.
2. Cancelled fixtures must not enter played-match performance denominators.
3. Result-only team rows must not be treated as detailed team match logs.
4. Player-season and player-competition aggregates must not be described as player-match statistics.
5. Provisional player IDs and aliases require careful joins.
6. Transfer fees, loan fees, market values and accounting amortisation are different concepts.
7. Missing or undisclosed values must not automatically be replaced with zero.
8. Financial metrics must retain reporting period, entity scope, segment, data type and unit.
9. Standalone and consolidated financial series require an explicit comparability caveat.
10. A relationship between financial investment and sporting outcomes does not establish causation.

## 6. Source and maintenance

See [`Data-Sources.md`](Data-Sources.md), `Data_Governance/Source_Register.csv`, `Data_Governance/Dataset_Inventory.csv` and `Data_Governance/Data_Quality_Log.csv`. Update this dictionary when the authoritative master release or data model changes.
