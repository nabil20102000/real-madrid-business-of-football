# Real Madrid — Python & Power BI Implementation Report

**Project:** Real Madrid — The Business of Football  
**Coverage:** 2015–16 baseline; main analytical period 2016–17 to 2025–26  
**Report purpose:** Document the Python notebook work and the current Power BI dashboard implementation using the supplied notebooks and Phase 5.7 dashboard handoff.

> **Status convention:** This report distinguishes work documented as completed from work described as planned or remaining. It does not treat a notebook's existence as proof that every cell was executed successfully, nor does it describe planned dashboard pages as completed.

---

## 1. Executive summary

The project uses Python notebooks for data ingestion, database deployment support and analytical work, and Power BI for interactive reporting. The supplied notebook sequence covers Phase 4.1 and Phase 4.16, followed by Phase 5.1–5.6. The Power BI handoff documents a multi-page dashboard build, with Player Analytics completed, Sporting Performance created but still requiring KPI cards, and Transfer Analytics, Financial Analytics and strategic synthesis remaining at the time of that handoff.

The analytical platform combines match, team, player, transfer and financial information. Important constraints are carried into the analysis: the player-match fact contains no records, player identifiers are provisional name-based keys, transfer dates and fees are incomplete, player competition splits are partial, and financial reporting scope changes over time.

## 2. Python implementation

### 2.1 Phase 4.1 — Data ingestion

**Notebook:** `RM_Phase_4_1_Data_Ingestion.ipynb`

The notebook is designed to accept the updated master-dataset ZIP, extract it into the project’s `Data/Cleaned/` directory and inspect a defined set of ten datasets. The dataset specification identifies expected filenames, required columns and selected key fields. It reads CSV files, checks their availability and schema, and prepares ingestion reporting.

The companion Phase 4 documentation describes the ingestion outputs as:
- `ingestion_manifest.csv`
- `ingestion_summary.json`

The manifest/summary records are intended to capture file-level information such as row counts, column counts, missing-cell counts and selected duplicate-key counts, with comparisons against the dataset inventory where available.

**Scope boundary:** this ingestion stage is an audit and loading-readiness step. It is not the cleaning stage; it does not fill missing values, delete duplicates or rewrite raw/master source files.

### 2.2 Phase 4.16 — PostgreSQL deployment

**Notebook:** `Real_Madrid_Phase_4_16_PostgreSQL_Deployment_Colab.ipynb`

This notebook supports the Phase 4.16 PostgreSQL deployment workflow. The project handoff describes the database design as three schemas:

| Schema | Purpose documented in the handoff |
|---|---|
| `raw` | Landing/staging tables retaining incoming CSV values as text before conversion |
| `core` | Curated relational analytical model |
| `audit` | Provenance, inventory, data-quality, validation and load-history records |

The handoff specifies 21 raw staging tables, 14 core tables (four dimensions, nine fact tables and one player-alias bridge), and 11 audit tables. It also documents the deployment SQL sequence for database creation, schemas, raw staging, CSV loading, core tables, core loading, validation and views. An optional reset script is explicitly destructive and is not part of routine execution.

The later Phase 5 kickoff identifies the database as `real_madrid_analytics` on Neon PostgreSQL 18.7. This supports the status that the database was subsequently connected and used for Phase 5 analysis. Deployment scripts and credentials should remain separate; secrets must never be committed to the repository.

### 2.3 Phase 5.1 — Exploratory analysis and analytical readiness

**Notebook:** `Real_Madrid_Phase_5_1_Exploratory_Analysis.ipynb`

The Phase 5 roadmap defines this workstream as a readiness review of the deployed database. Its scope includes:
- Database identity and table/object inventory
- Rechecking expected Phase 4 row counts
- Season and competition coverage
- Missingness and field-level profiles
- Match and team-stat coverage
- Player-season and player-competition coverage
- Transfer fee/date completeness
- Financial reporting scope and comparability
- Export of profiling outputs for review

The roadmap states that this stage should inform which comparisons are defensible in subsequent analyses. It is an analytical profiling stage, not a new source-data collection or cleaning phase.

### 2.4 Phase 5.2 — Sporting performance analytics

**Notebook:** `Real_Madrid_Phase_5_2_Sporting_Performance_Analytics.ipynb`

This workstream analyses match outcomes and team performance across seasons, competitions and venues. The Phase 5 roadmap identifies match outcomes, season/competition trends, home/away patterns, goal trends and detailed team metrics where available as its focus.

The Phase 5.7 handoff records the following validated KPI baseline for the Sporting Performance page:

| KPI | Handoff value |
|---|---:|
| Eligible matches played | 630 |
| Wins | 420 |
| Draws | 106 |
| Losses | 104 |
| Win percentage | 66.67% |
| Goals scored | 1,399 |
| Goals conceded | 652 |

The handoff defines eligible played matches as those with both Real Madrid score fields present. The 630-match denominator is therefore an analytical eligibility definition, not simply a count of all event rows in every historical dataset snapshot.

Detailed team metrics should only be used where a corresponding team match log is available. Result-only records must not be presented as if they contain possession, formation or other detailed team statistics.

### 2.5 Phase 5.3 — Player analytics

**Notebook:** `Real_Madrid_Phase_5_3_Player_Analytics.ipynb`

The Phase 5 roadmap defines the player workstream around season-level aggregates, including appearances, minutes, goals, assists, per-90 rates and role/position comparisons. The dashboard handoff describes the Player Analytics page as completed and lists its implemented analytical elements:

- Top scorers
- Assist providers
- Goal contributions
- Player slicer
- Season trend
- Position comparison
- Efficiency scatter
- Goal-contribution-efficiency visual

**Data limitation:** the database contains no individual player-by-match records. The player-match fact is intentionally empty/schema-only. Consequently, the player analysis is based on available season aggregates and supported competition aggregates; it must not be described as match-by-match player tracking.

Player identifiers are provisional name-based keys and aliases require care when joining across source systems.

### 2.6 Phase 5.4 — Transfer intelligence

**Notebook:** `Real_Madrid_Phase_5_4_Transfer_Intelligence.ipynb`

The roadmap defines this workstream as examining incoming and outgoing activity, transfer types, observed fees, loan activity, market values and squad investment. Case studies are appropriate only where the source evidence is sufficient.

The master transfer dataset is documented as containing 214 transaction rows: 82 arrivals and 132 departures in the first-pass inventory/report. The supplied overview does not provide exact transfer dates for every transaction, and 91 of 214 rows have no numeric fee recorded in the quality log.

Missing or undisclosed fees must not be interpreted as zero. Loans, free transfers, internal promotions, loan returns, releases and retirements should remain distinguishable. The dashboard handoff describes Transfer Analytics as planned at the time of the handoff; it should not be represented as a completed Power BI page on that evidence alone.

### 2.7 Phase 5.5 — Financial analytics

**Notebook:** `Real_Madrid_Phase_5_5_Financial_Analytics.ipynb`

The notebook connects to the `real_madrid_analytics` PostgreSQL database using a connection string entered through a hidden prompt. It uses a read-only SQL helper and checks the current database and PostgreSQL version before profiling financial objects.

The notebook’s financial profiling includes inventorying financial-related tables and columns in the database. The roadmap defines the broader analytical focus as revenue, operating income, EBITDA, net profit, equity, debt and cash metrics, with comparable metric series and scope notes as intended outputs.

**Comparability controls:**
- Standalone club reporting through 2020–21 differs from consolidated group reporting from 2021–22.
- Budgets and reported actuals are different data types.
- Period, entity scope, segment, metric and original unit must be retained.
- Aggregate marketing revenue must not be split into sponsorship and merchandising without source evidence.
- The 2025–26 budget and official results announcement must not be described as a complete audited annual financial statement set.

The Power BI handoff describes Financial Analytics as planned at the time it was prepared.

### 2.8 Phase 5.6 — Strategic synthesis

**Notebook:** `Real_Madrid_Phase_5_6_Strategic_Synthesis.ipynb`

The Phase 5 roadmap defines strategic synthesis as exploring relationships between financial resources, transfer activity and sporting outcomes. The intended output is evidence-led findings, with descriptive associations clearly distinguished from causal claims.

Any conclusions must respect the coverage and comparability limitations documented in the source data. In particular, incomplete transfer fee data, provisional player identities, no player-match dataset and the financial reporting-perimeter change restrict the strength of possible conclusions.

The dashboard handoff lists strategic synthesis as planned, potentially as a dedicated page or as a final report section. The existence of the notebook does not, by itself, establish that the synthesis has been signed off as a final dashboard deliverable.

## 3. Power BI implementation

### 3.1 Dashboard structure

The Phase 5.7 handoff describes a six-page working dashboard design. The handoff records the following page status:

| Page / workstream | Status at handoff | Documented contents / next action |
|---|---|---|
| Page 1 — Club Overview | Previously identified | Page title: `Real Madrid — Club Overview`; detailed contents should be confirmed in the PBIX itself |
| Page 2 — Player Analytics | Completed | Top scorers, assist providers, goal contributions, player slicer, season trend, position comparison, efficiency scatter and goal-contribution-efficiency visual |
| Page 3 — Sporting Performance | Page created; KPI cards not yet built | Build the Matches Played KPI first, then the remaining KPI cards |
| Page 4 — Transfer Analytics | Planned | Use validated transfer data and integration results |
| Page 5 — Financial Analytics | Planned | Use validated financial records and preserve reporting-scope distinctions |
| Strategic synthesis | Planned | Could be a dedicated page or final report section |

The handoff explicitly notes that six pages were the working design; the Phase 5 roadmap does not prescribe an exact page count. The strategic synthesis may therefore be delivered as a report section rather than a dashboard page.

### 3.2 Sporting Performance KPI handoff

The Phase 5.7 handoff provides the following values for the Sporting Performance page:

- Matches Played: 630
- Win Percentage: 66.67%
- Wins: 420
- Draws: 106
- Losses: 104
- Goals Scored: 1,399
- Goals Conceded: 652

The handoff text refers to eight KPI cards but the supplied table lists seven KPI values. The dashboard should be checked before assuming an eighth card or inventing an additional measure.

### 3.3 Power BI source-control recommendation

The repository should retain the Power BI Project (`.pbip`) structure as the editable source of the report and semantic model, including its `.Report/` and `.SemanticModel/` folders. A `.pbix` may be retained as a packaged backup/export. The PBIX file itself was not text-readable during preparation of this report, so page contents beyond the Phase 5.7 handoff have not been independently inspected here.

## 4. Analytical data model and limitations relevant to Python and Power BI

The Phase 4.16 handoff describes a layered PostgreSQL model with raw, core and audit schemas. The core model includes season, competition, competition-edition and provisional player dimensions; match, match-team, player-season, player-competition, player-match, transfer, financial, trophy and La Liga standings facts; and a player-name alias bridge.

The following constraints must be visible in Python outputs, SQL queries and Power BI visuals:

1. Player-match statistics contain zero records; do not claim individual player match-by-match analysis.
2. Team match-stat records include result-only rows; detailed team metrics require an availability flag or equivalent filter.
3. Player IDs are provisional name-derived identifiers, not official external IDs.
4. Player competition aggregates do not provide complete La Liga and Champions League player splits.
5. Transfer dates and fees are incomplete; missing values are not zero.
6. Financial records differ by reporting scope, period, segment, data type and unit.
7. Derived trophy and league-standing records retain verification caveats.

## 5. Reproducibility and security

- Keep the notebooks in their phase-specific folders and preserve their original filenames.
- Keep source datasets, cleaned datasets, master releases and analytical outputs separate.
- Use the documented project requirements and database setup instructions when reproducing notebook runs.
- Enter database connection strings through secure prompts or environment configuration; never hard-code credentials.
- Keep analytical database access read-only unless a documented deployment task requires write access.
- Preserve the validation reports and output packages associated with each phase.
- Record any future change to measures, filters, source tables or page logic.

## 6. Recommended report-folder contents

```text
Reports/
├── Technical/
│   └── Python_and_Power_BI_Implementation_Report.md
├── Executive/
├── Phase_Reports/
└── Final_Project_Report/
```

This report belongs in `Reports/Technical/`. The executive summary and final project report should be separate deliverables so that technical implementation detail is not duplicated unnecessarily.

## 7. Source files used

This report was prepared from the supplied project materials, including:

- `RM_Phase_4_1_Data_Ingestion.ipynb`
- `Real_Madrid_Phase_4_16_PostgreSQL_Deployment_Colab.ipynb`
- `Real_Madrid_Phase_5_1_Exploratory_Analysis.ipynb`
- `Real_Madrid_Phase_5_2_Sporting_Performance_Analytics.ipynb`
- `Real_Madrid_Phase_5_3_Player_Analytics.ipynb`
- `Real_Madrid_Phase_5_4_Transfer_Intelligence.ipynb`
- `Real_Madrid_Phase_5_5_Financial_Analytics.ipynb`
- `Real_Madrid_Phase_5_6_Strategic_Synthesis.ipynb`
- `Real_Madrid_Phase_5_7_Dashboard_Handoff.docx`
- `Real_Madrid_Phase_5_Kickoff_and_Roadmap.md`
- `Real_Madrid_Project_Handoff_Summary_2026-11-19.md`
- `README_Master_Datasets.md`
- `Data_Quality_Log.csv`

**Evidence note:** The PBIX binary was not text-readable for this report. Dashboard implementation status and page contents are therefore based on the Phase 5.7 handoff, not an independent inspection of every visual in the PBIX.
