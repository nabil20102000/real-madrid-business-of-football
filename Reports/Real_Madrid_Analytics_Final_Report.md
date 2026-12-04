# Real Madrid — The Business of Football
## Final Project Report

**Project type:** End-to-end football business intelligence and analytics  
**Coverage:** 2015–16 baseline; principal analytical period 2016–17 to 2025–26  
**Technology stack:** Python, PostgreSQL, SQL and Power BI

## 1. Executive summary

Real Madrid — The Business of Football is an end-to-end data analytics project that brings together sporting performance, player season statistics, transfer activity and financial information. The work progresses from source-data acquisition and preparation through PostgreSQL deployment, exploratory analysis, domain-specific analytics and Power BI reporting.

The Phase 4.16 master release is the documented authoritative data/database package. Phase 5 notebooks cover exploratory analysis, sporting performance, player analytics, transfer intelligence, financial analytics and strategic synthesis. The Phase 5.7 dashboard handoff records Player Analytics as completed, Sporting Performance as created but still requiring KPI cards, and Transfer Analytics, Financial Analytics and strategic synthesis as planned at that handoff.

## 2. Project objectives

- Build a structured historical dataset for Real Madrid.
- Preserve source provenance and distinguish raw, cleaned and curated data.
- Establish a relational PostgreSQL database for repeatable analysis.
- Analyse team match outcomes and performance by season, competition and venue.
- Examine player output using available season and competition aggregates.
- Describe transfer activity and recruitment channels.
- Review financial performance while preserving accounting scope and data type.
- Present findings through a Power BI semantic model and report.

## 3. Scope and sources

The project includes 2015–16 as a baseline season and the principal analysis period through 2025–26. Sources supplied to the project include Sports Reference/FBref season statistics and match logs, Real Madrid official financial reports and budgets, official club announcements, transfer-overview data and competition/league references.

The project covers match results, team match statistics, player season aggregates, player competition aggregates, transfers, financial records, trophies and La Liga standings. Coverage is not identical across domains or seasons.

## 4. Data engineering and governance

Phase 4.1 documents data ingestion and file/schema auditing. The project retains raw source material separately from cleaned and master datasets. Cleaning and integration work includes extraction/consolidation of supplied match logs, canonical match linking, competition-label and text standardisation, repair of malformed cup-export CSV quoting, transfer integration and provisional player identity crosswalks.

Phase 4.16 documents the PostgreSQL deployment and curated master release. Governance artefacts include the dataset inventory, data-quality log, source register, cleaning report and version-specific validation records. The Phase 4.16 release supersedes earlier working snapshots for authoritative master counts.

## 5. Database and technology architecture

The PostgreSQL database is identified in the project handoff as `real_madrid_analytics`, running on Neon PostgreSQL 18.7. The documented architecture separates:
- `raw`: source landing/staging data.
- `core`: curated analytical tables, dimensions, facts and views.
- `audit`: source register, data dictionary, quality and validation evidence.

Python notebooks use SQLAlchemy/Pandas to connect to PostgreSQL. The analytical notebooks use read-only query helpers for exploration. Power BI consumes the curated model through a semantic layer and report definitions.

## 6. Sporting performance findings

The Phase 5.2 output reports 630 eligible played matches: 420 wins, 106 draws and 104 losses, producing a 66.67% win rate. Real Madrid scored 1,399 goals and conceded 652 (+747 goal difference). Home performance was 71.94% wins across 310 matches; away performance was 61.39% across 316 matches. Four neutral-venue matches produced three wins and one draw.

The competition summary includes 418 La Liga matches, 133 UEFA Champions League matches and 44 Copa del Rey matches. Detailed team-stat coverage is available for 616 rows; 14 match rows lack a detailed team log and one row is result-only. Possession, attendance and formation analysis must respect those availability limits.

## 7. Player analytics findings

The player database contains 386 player-season records across 11 seasons and 136 distinct players, plus 343 player-competition records. The player-match fact contains zero records. Player analysis is therefore based on season and competition aggregates, not match-by-match player data.

The player quality audit identifies 63 zero-appearance records. The per-90 validation population contains 323 active records, with selected derived-metric mismatches flagged for review. Player identifiers are provisional name-derived keys and should not be represented as authoritative third-party IDs.

## 8. Transfer intelligence findings

The transfer table contains 214 transactions, reconciled one-to-one between raw and fact records in the Phase 5.4 notebook. Seasonal activity is highest in 2019–20 (37 transactions) and lowest in 2021–22 (10). The recruitment-source output identifies Real Madrid Castilla as the largest source with 27 acquisitions.

The dataset supports movement volume, direction and type analysis. It does not support complete spend or return-on-investment calculations: the data-quality log reports 91 of 214 records without numeric fees, and market-value fields are missing in the Phase 5.4 field profile.

## 9. Financial analytics findings and comparability

The financial table contains 204 observations across reporting periods, metrics, data types and scopes. The documented reporting basis changes from club standalone through 2020–21 to consolidated group from 2021–22. The 2025–26 data includes a budget and an official announcement with a metric-specific perimeter.

Financial analysis must separate actuals, budgets and announcement values; preserve metric definitions, reporting period, segment, entity scope and unit; and avoid unqualified comparisons across the reporting transition. Marketing revenue should not be decomposed into sponsorship and merchandising without source evidence.

## 10. Strategic synthesis

The integrated dataset supports descriptive comparisons of sporting outcomes, player-season contributions, transfer activity and financial context. It does not establish causation. Transfer fees are incomplete, player identifiers are provisional, player-match statistics are unavailable and financial scope changes over time. Cross-domain conclusions must disclose these constraints and avoid causal claims unsupported by a suitable research design.

## 11. Power BI dashboard

The Phase 5.7 handoff describes a six-page working dashboard design:
- Club Overview.
- Player Analytics — completed at handoff.
- Sporting Performance — page created; KPI cards remained to be built.
- Transfer Analytics — planned.
- Financial Analytics — planned.
- Strategic synthesis — planned as a possible page or final report section.

The handoff lists the Sporting Performance KPI baseline: 630 matches, 66.67% win percentage, 420 wins, 106 draws, 104 losses, 1,399 goals scored and 652 conceded. The handoff text mentions eight cards but supplies seven KPI values; no eighth measure is assumed in this report.

## 12. Limitations

- No player-match performance fact records are available.
- Player competition aggregates have partial coverage.
- Provisional name-derived player IDs require alias review.
- Transfer fees and market values are incomplete; exact transfer dates are not consistently available.
- Detailed team statistics are not available for every match.
- Financial reporting scope changes between standalone club and consolidated group.
- 2025–26 budget and announcement data are not equivalent to a complete audited annual statement set.
- Some provenance metadata and source licence notes remain incomplete.

## 13. Recommendations and future development

1. Complete remaining Power BI dashboard work and validate every page against the current PBIP/PBIX.
2. Review player identity aliases and flagged per-90 metric mismatches.
3. Obtain a reliable player-match dataset if match-level player analysis is required.
4. Improve transfer fee/date provenance and market-value coverage.
5. Preserve financial reporting scope and actual/budget distinctions in every measure and visual.
6. Complete missing source URLs, retrieval dates and licence/reuse notes.
7. Add automated regression checks for row counts, schema, referential integrity and KPI reconciliation.

## 14. Conclusion

The project establishes a documented pipeline from football and financial source data to curated PostgreSQL datasets, Python analytics and a Power BI reporting layer. Its strongest outputs are the validated match-performance baseline, season-level player dataset, reconciled transfer register and structured financial observations. The final presentation should retain the project's transparency about coverage, data quality and reporting comparability rather than overstating what the data can prove.

## 15. Core project artefacts

- Phase 4.1 ingestion notebook and ingestion manifest/summary.
- Phase 4.16 PostgreSQL deployment notebook, master datasets and validation records.
- Phase 5.1 exploratory profiling notebook and outputs.
- Phase 5.2 sporting performance notebook and outputs.
- Phase 5.3 player analytics notebook.
- Phase 5.4 transfer intelligence notebook.
- Phase 5.5 financial analytics notebook.
- Phase 5.6 strategic synthesis notebook.
- Phase 5.7 Power BI dashboard handoff.
- Power BI Project (`.pbip`) and semantic model/report definitions.
- Data governance README, cleaning report, inventory, quality log and source register.
