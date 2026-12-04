# Data Governance, Data Cleaning & Quality Management

**Project:** Real Madrid --- The Business of Football\
**Coverage:** 2015--16 baseline and 2016--17 to 2025--26 main analysis
period\
**Purpose:** Document how the project's source data was ingested,
prepared, standardised, integrated and validated, and identify
limitations that must remain visible during analysis.

------------------------------------------------------------------------

## 1. Purpose and governance principles

This document describes the data-management and quality controls
recorded for the Real Madrid analytical datasets. It is intended to make
the preparation process understandable and traceable to a reviewer,
collaborator or future maintainer.

The project follows these principles:

1.  **Preserve source data.** Original source files remain separate from
    prepared datasets and should not be overwritten by cleaning or
    transformation work.
2.  **Keep provenance visible.** Source references, source-row details
    and correction notes are retained where available.
3.  **Do not invent missing information.** Missing fees, dates, scores,
    venue assignments and other fields remain missing when the source
    does not support a value.
4.  **Separate data populations.** Team match logs are not player-match
    statistics; budgets are not actual results; competition editions are
    not interchangeable with football seasons.
5.  **Record unresolved issues.** Warnings and known limitations are
    documented rather than silently concealed.
6.  **Use versioned releases.** Later validated releases supersede
    earlier working snapshots. Historical counts must not be presented
    as current authoritative totals.

This document describes procedures and decisions recorded in project
materials. It does not claim that every source field is complete or
every derived record has been independently verified.

## 2. Scope and data domains

The analytical scope is Real Madrid across the 2015--16 baseline season
and the main period from 2016--17 through 2025--26. The project
combines:

-   Match and event results
-   Team-level match statistics
-   Player season aggregates
-   Available player competition aggregates
-   Transfer transactions
-   Financial metrics and budgets
-   Trophy records
-   La Liga standings
-   Source, inventory and quality-control metadata

Sporting, player and transfer datasets focus on Real Madrid's men's
first team. Financial records may refer to the standalone club or
consolidated group; the reporting perimeter must be checked for each
observation.

## 3. Source data and provenance

The supplied source materials include:

-   Sports Reference / FBref season player-statistics and match-log
    workbooks for 11 seasons, 2015--16 through 2025--26
-   Real Madrid match-result and competition-specific source files
-   Transfermarkt transfer-overview data
-   Real Madrid annual management reports and financial statements
-   Real Madrid budget documents and official financial announcements
-   Official club and competition references used for trophy and
    league-standing checks

The source inventory and quality log note that some original files do
not retain complete source URLs, retrieval dates or licence/reuse notes.
These provenance gaps remain documentation work; they must not be filled
with guessed URLs or dates.

**Repository handling:** keep unmodified source material in `Data/Raw/`,
external reference material in `Data/External/`, cleaned outputs in
`Data/Cleaned/`, and the approved versioned analytical master release in
`Data/Master/` or the corresponding release structure used by the
repository. The exact local folder arrangement may differ, but the
separation between original sources and derived outputs must remain.

## 4. Data preparation lifecycle

Preparation was completed in successive stages rather than as one
destructive cleaning operation.

### 4.1 Ingestion and initial audit

The Phase 4 documentation describes an ingestion step that reads
prepared master CSVs, checks expected files and required columns,
records row and column counts, missing-cell counts and selected
duplicate-key counts, and compares counts with the dataset inventory
where available. It writes an ingestion manifest and JSON summary.

The documented ingestion script is an audit/ingestion step, not a
cleaning step. It does **not** fill missing values, delete duplicates or
modify raw sources or master CSVs.

### 4.2 Extraction and consolidation

The cleaning report records that the supplied Sports Reference match-log
workbooks were parsed and consolidated. An entirely blank separator row
was excluded. Dated team match-log records were matched to canonical
match IDs using season, date, competition and opponent checks.

FIFA Club World Cup match results were integrated into the match master.
Where a corresponding Sports Reference team match log was unavailable,
result context was retained while unsupported team-stat fields remained
unavailable.

The 2022--23 player-statistics extract inside the original archive was
identified as a two-match extract rather than a full-season
all-competitions dataset. A separately supplied corrected 2022--23
export was used instead.

### 4.3 Parsing and structural repair

The cleaning report and quality log document structural issues in
supplied cup CSV exports:

-   An additional quotation layer in the Spanish Super Cup CSV was
    repaired so fields could be parsed separately.
-   The UEFA Super Cup CSV had a similar quotation-layer issue; records
    were parsed into structured fields.
-   Specific UEFA Super Cup referee and attendance corrections are
    recorded in the quality log, with correction notes retained.

The original source ZIPs were not modified by these repairs; corrections
were applied to prepared master outputs.

### 4.4 Standardisation

The recorded standardisation work includes:

-   Standardising competition labels across match data
-   Normalising text values and common encoding/mojibake issues in names
    and labels
-   Standardising season labels and match dates for matching and joining
-   Linking team match-log information to canonical match records
    through match IDs
-   Preserving source-file and source-row references where available
-   Keeping football-season labels distinct from competition-edition
    labels

### 4.5 Integration and provisional identity resolution

The supplied transfer overview was integrated into a transfer table.
Provisional name-derived player keys and a player-name crosswalk were
created to support joins between season, competition and transfer
records.

Generated `RMPLR-*` identifiers are **provisional name-based keys**, not
authoritative FBref, Transfermarkt or other external player IDs. Name
variants and aliases require review before they are treated as
production-grade identity matches.

### 4.6 Financial data preparation

Financial source values were consolidated while retaining distinctions
between budgets and reported actuals and recording changes in reporting
scope.

The reporting basis changes from standalone club reporting through
2020--21 to consolidated group reporting from 2021--22. Financial
records also vary by metric, period, entity scope, segment, data type
and original unit. These attributes must be retained when analysing or
comparing values.

The 2025--26 budget and official results announcement are not equivalent
to a complete set of audited annual financial statements. They must
remain identifiable as their respective source/data types.

## 5. Important cleaning and modelling decisions

### 5.1 Missing values

Missing values are not automatically errors. They may be structurally
expected, unavailable in the source, or not applicable to a particular
record.

-   Missing transfer dates remain blank when exact dates are absent from
    the supplied overview.
-   Missing or undisclosed transfer fees are not converted to zero.
-   Missing market values are not estimated without evidence.
-   Missing scores for a cancelled fixture remain blank.
-   Unsupported home/away, venue, attendance, referee, captain,
    formation or possession values are not inferred.
-   Goalkeeper-only fields may be blank for outfield players.
-   Per-90 values remain NULL where minutes are zero.

### 5.2 Match status and score interpretation

The cancelled 2015--16 Cádiz Copa del Rey return fixture is retained as
a cancelled event, not treated as a played match. Score-based match KPIs
must include only eligible played matches with both Real Madrid score
fields present.

Penalty shootout decisions must remain distinct from the score-based
match outcome. A level match score may still be followed by a shootout
that determines a knockout-tie winner.

### 5.3 Competition edition and football season

Football season and competition edition are separate concepts. The FIFA
Club World Cup 2022 edition was played in February 2023 and remains
edition 2022. The 2025 Club World Cup is mapped to the 2024--25 football
season in the project records. The 2024 FIFA Intercontinental Cup is a
separate competition.

### 5.4 Duplicate handling

The project materials record that a previous claim of four exact
duplicate Copa del Rey rows was not reproduced when the supplied raw
CSVs were re-read. No rows were removed on that unverified claim.

Casemiro's 2015--16 loan return and subsequent permanent transfer are
retained as two distinct transaction events, not treated as duplicate
rows.

Do not remove records solely because names, seasons or clubs appear
similar. Confirm the transaction/event identity and retain a documented
reason for any exclusion.

### 5.5 Team statistics versus player-match statistics

The Sports Reference `md` workbooks are team-level match logs. They are
not individual player-by-match performance tables.

The player-match fact/table remains empty or schema-only because a
comprehensive individual player-match source was not supplied. Team
match logs must not be relabelled or repurposed as player-level match
statistics.

## 6. Authoritative dataset release and inventory

The early cleaning report and initial inventory are historical
preparation snapshots. Their counts were subsequently revised during
later validation and the Phase 4.15/4.16 release process.

The **Phase 4.16 release is the authoritative master dataset/database
package** according to the project handoff. Its expected curated row
counts are:

  ------------------------------------------------------------------------
  Dataset / core table      Phase 4.16 expected rows Notes
  --------------------- ---------------------------- ---------------------
  Matches                                        631 630 played matches
                                                     and 1 cancelled
                                                     record

  Match team stats                               631 Includes 15
                                                     result-only records
                                                     in the later Phase 5
                                                     description

  Player season stats                            386 Season aggregates

  Player competition                             343 Partial competition
  stats                                              coverage

  Player match stats                               0 Schema/template only;
                                                     no supplied
                                                     individual
                                                     player-match dataset

  Transfers                                      214 Transaction overview
                                                     records

  Financials                                     204 Mixed periods, scopes
                                                     and data types

  Trophies                                        23 Derived/validated
                                                     release records;
                                                     retain verification
                                                     caveats

  La Liga standings                               11 One season-level
                                                     record per covered
                                                     season

  Provisional player                             157 Name-derived
  dimension                                          candidates, not
                                                     official IDs

  Player-name alias                              159 Alias mapping support
  crosswalk                                          
  ------------------------------------------------------------------------

The earlier first-pass inventory recorded 630 matches, 630 match-team
rows, 345 player-competition rows, 22 trophies and 158 crosswalk rows.
These are **superseded historical counts**, not the final Phase 4.16
baseline.

The final Phase 4.16 release should be used when describing current row
counts. Where a local CSV inventory still shows earlier counts, update
or clearly label it as a historical snapshot rather than silently mixing
versions.

## 7. Data-quality checks and validation controls

### 7.1 File and schema checks

-   Expected files and required columns are checked during ingestion.
-   Row counts, column counts and missing-cell counts are recorded.
-   Selected duplicate-key counts are profiled.
-   Dataset counts are compared with the inventory where available.

### 7.2 Match and team-stat integrity

-   Team match-log records are linked to canonical match IDs using
    season, date, competition and opponent checks.
-   The Phase 4.16 handoff records an exact set match between 631 match
    IDs and 631 match-team IDs.
-   Score-based results are reconciled using Real Madrid goals for and
    against.
-   Cancelled and result-only records are kept distinct from fully
    logged played matches.
-   Detailed team-stat analysis uses only records where
    `match_log_available = TRUE`.

### 7.3 Player and identity checks

-   The corrected 2022--23 all-competitions export replaced the
    incomplete two-match extract.
-   Provisional name-derived player IDs and an alias crosswalk were
    created.
-   The player-match dataset remains empty because the source data does
    not contain comprehensive individual player-match statistics.
-   Player-competition coverage is explicitly partial.

### 7.4 Transfer checks

-   The transfer overview contains 214 transactions: 82 arrivals and 132
    departures in the first-pass cleaning report.
-   Exact dates are absent from the supplied season overview.
-   Fee status is preserved, including loans, free transfers, internal
    promotions, loan returns, releases and retirements.
-   The quality log reports 91 of 214 rows without a numeric fee.
-   Missing fees are not interpreted as zero.

### 7.5 Financial checks

-   Reporting scope is retained per row.
-   Budget and actual data types remain distinct.
-   Original units and EUR-million normalisation context are retained in
    the data model.
-   Source-reported rounding/presentation discrepancies are documented
    rather than silently harmonised.
-   Revenue categories are not split where the source reports only an
    aggregate.

### 7.6 Phase 4.16 preflight

The project handoff records a Phase 4.16 preflight of 35 checks: 34
offline checks passed, zero offline failures, and one live PostgreSQL
deployment check was marked not run in that handoff. A later Phase 5
kickoff records the Neon PostgreSQL database `real_madrid_analytics` as
deployed. These are separate milestones: offline package validation and
subsequent live database deployment.

## 8. Open findings and known limitations

The quality log contains findings with different severities and
statuses, including INFO, CHECK, WARNING, MISSING and RESOLVED. The same
finding identifiers appear more than once in later log entries, so the
log should be interpreted by its full finding text and status, not by
assuming every identifier is unique.

  -----------------------------------------------------------------------
  Area                                Limitation / control
  ----------------------------------- -----------------------------------
  Match venue                         Four neutral-venue UEFA Champions
                                      League match-log records have no
                                      home/away assignment in the source;
                                      do not infer one.

  Copa del Rey                        Seven matches are flagged as
                                      requiring extra time;
                                      regulation-time scores are not
                                      consistently available.

  Spanish Super Cup 2017              Venue and source attribution are
                                      blank for two records; do not
                                      invent provenance.

  Club World Cup team logs            CWC match results are present, but
                                      corresponding Sports Reference team
                                      match logs are unavailable for
                                      those fixtures.

  Player IDs                          Name-based keys remain provisional
                                      and require alias/collision review.

  Player-match data                   No comprehensive player-by-match
                                      statistics were supplied.

  Player competition splits           Coverage is not complete for La
                                      Liga and Champions League.

  Transfer dates                      Exact dates are absent from the
                                      supplied overview.

  Transfer fees                       91 of 214 first-pass transfer rows
                                      have no numeric fee; fee categories
                                      must remain distinct.

  Financial scope                     Standalone club reporting through
                                      2020--21 differs from consolidated
                                      group reporting from 2021--22.

  2025--26 financials                 Budget and official announcement
                                      summary are available; full annual
                                      financial statements/auditor report
                                      were not in the recorded file set.

  Financial presentation              The quality log records small
                                      source discrepancies in 2025--26
                                      budget and EBITDA presentation.

  Revenue categories                  Sponsorship and merchandising are
                                      not consistently disclosed as
                                      separate numerical series.

  Trophies and standings              Derived records require
                                      cross-checking against official
                                      honours/final tables before
                                      publication.

  Provenance                          Some raw files lack exact source
                                      URLs, retrieval dates or licence
                                      notes.
  -----------------------------------------------------------------------

The detailed finding descriptions, recommended actions and statuses are
recorded in `Data_Quality_Log.csv`. Do not replace that log with this
summary; retain it as the detailed issue register.

## 9. Financial comparability rules

Financial data requires additional controls because observations do not
all share the same reporting basis.

-   Do not combine standalone club and consolidated group observations
    into one unqualified trend.
-   Keep actual results separate from budgets and forecasts.
-   Keep the original metric, period, segment, entity scope, data type
    and unit visible.
-   Do not sum unlike metrics or reporting periods.
-   Do not construct a single club-wide total without a documented
    comparability rule.
-   Do not split aggregate marketing revenue into sponsorship and
    merchandising without source evidence.
-   Preserve source references for figures extracted from official HTML
    tables; do not invent PDF page references.

## 10. Governance artefacts and their roles

Keep these files together in `Data_Governance/`:

  -----------------------------------------------------------------------
  File                                Role
  ----------------------------------- -----------------------------------
  `README.md`                         This overview of governance,
                                      cleaning methodology, validation
                                      and limitations

  `Dataset_Inventory.csv` or `.xlsx`  Dataset-level file names, record
                                      counts, coverage, status and
                                      limitations

  `Data_Quality_Log.csv` or `.xlsx`   Detailed findings, severity,
                                      recommended action and status

  `Source_Register.csv`               Source inventory and provenance
                                      information

  `Data_Cleaning_Report.md`           Historical first-pass account of
                                      cleaning and preparation

  Phase 4.15/4.16 validation reports  Version-specific validation
                                      evidence, checks and release notes

  Data dictionary / schema column map Field definitions, types and
                                      table/column mapping
  -----------------------------------------------------------------------

Where both CSV and Excel versions exist, identify one as the maintained
source of truth and avoid allowing copies to drift independently.

## 11. Safe handling and reproducibility

-   Keep raw source archives unchanged and separate from cleaned
    outputs.
-   Keep Phase 4.15 and Phase 4.16 release archives as immutable
    historical artefacts.
-   Do not commit database passwords, Neon connection strings, API keys
    or other secrets.
-   Use read-only database access for analytical exploration unless a
    documented deployment or migration task requires write access.
-   Do not run destructive reset scripts as part of routine analysis.
-   Save SQL queries, notebook versions, output tables and
    interpretations with clear phase/version labels.
-   Record any future correction with its source, reason, affected
    records, date and validation outcome.
-   Review source licensing and reuse terms before publishing raw
    third-party data in a public repository.

## 12. Recommended review before publication

Before treating the repository's data package as a public release:

1.  Confirm that the Dataset Inventory reflects the authoritative Phase
    4.16 counts, or label older inventory snapshots clearly.
2.  Review every open item in the Data Quality Log and update statuses
    only when evidence supports the change.
3.  Complete missing source URLs, retrieval dates and licence/reuse
    notes where recoverable.
4.  Review provisional player aliases and potential name collisions.
5.  Verify derived trophy and La Liga standing records against official
    sources.
6.  Preserve the financial reporting-scope break and 2025--26
    budget/announcement distinctions in all reports.
7.  Confirm that no secrets or restricted source material are included
    in the public repository.
8.  Keep raw data, cleaned data, master releases and analytical outputs
    clearly separated.

## 13. Source documents used for this README

This document is based on the project materials supplied in the
repository/conversation, particularly:

-   `Data_Cleaning_Report.md`
-   `Dataset_Inventory.csv`
-   `Data_Quality_Log.csv`
-   `README_Master_Datasets.md`
-   `README_Phase_4.md`
-   Phase 4 project checkpoint document
-   `Real_Madrid_Project_Handoff_Summary_2026-11-19.md`
-   `Real_Madrid_Phase_5_Kickoff_and_Roadmap.md`
-   Phase 4.15/4.16 release and validation handoff information

**Documentation note:** The first-pass cleaning report and inventory
predate the final Phase 4.16 release. Where their figures differ from
the Phase 4.16 handoff, this README identifies the later Phase 4.16
values as authoritative. This README is a governance summary; the
underlying inventory, quality log, source register and validation
reports remain the detailed evidence.
