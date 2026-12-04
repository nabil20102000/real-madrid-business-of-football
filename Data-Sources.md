# Data Sources and Coverage

This document distinguishes source families used in the delivered project from sources that were considered during early planning. Presence in the initial research plan does not imply that a source populated the final master datasets.

## 1. Sources represented in the delivered data

| Source | Project use | Coverage / qualification |
|---|---|---|
| FBref / Sports Reference | Team match logs, player season statistics and supported player competition statistics | Coverage varies by competition and season; team match logs are not player-match data. |
| Transfermarkt | Transfer transaction overview and reported fee information | Exact dates and numeric fees are incomplete; market values are not populated consistently. |
| Real Madrid official website and financial reports | Annual management reports, financial statements, budgets and official financial announcements | Preserve reporting period, standalone/consolidated scope, metric, segment and actual/budget/announcement type. |
| Official competition / league records | Validation and contextual checks for standings and trophy records | Consult the validation fields and source register before treating derived records as verified. |
| Project-generated crosswalks and audits | Player identity resolution and source reconciliation | IDs are provisional name-derived keys, not official external identifiers. |

## 2. Sources considered during initial planning

The following sources appeared in the initial source plan. Their inclusion here records project research context, not proof that they were used to populate the final Phase 4.16 master CSVs.

| Source | Initial intended use | Status in this project documentation |
|---|---|---|
| OpenFootball | Historical Spanish fixtures/results | Considered during planning; do not assume it is the source of every final match record. |
| API-Football | Fixtures, events, lineups and player statistics | Coverage was to be audited; not identified as a primary source in the Phase 4.16 master release documentation. |
| football-data.org | Fixture/result cross-check | Considered as a secondary verification source. |
| StatsBomb Open Data | Event-level tactical analysis | Selected competition coverage only; not a populated primary master dataset in the Phase 4.16 inventory. |

## 3. Source links

- FBref: https://fbref.com/
- Transfermarkt: https://www.transfermarkt.com/
- Real Madrid management reports and financial statements archive: https://www.realmadrid.com/en-US/about-real-madrid/the-club/transparency/management-reports-financial-statements-archive
- OpenFootball: https://github.com/openfootball/espana
- API-Football documentation: https://www.api-football.com/documentation-v3
- football-data.org: https://www.football-data.org/
- StatsBomb Open Data: https://github.com/statsbomb/open-data

## 4. Data collection and governance principles

1. Preserve original source files before transformation.
2. Record source URL, retrieval date, source file and licence/terms where available.
3. Validate schema, row counts, duplicate keys, date ranges and missingness.
4. Distinguish reported values, estimates, budgets and actuals.
5. Retain original financial units and reporting scope.
6. Respect provider terms, licensing and access restrictions.
7. Document incomplete coverage and unresolved discrepancies.

For source-level provenance, use `Data_Governance/Source_Register.csv` as the operational register and this document as the human-readable overview.
