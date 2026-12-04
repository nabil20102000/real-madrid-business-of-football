# Real Madrid — The Business of Football

An end-to-end football business intelligence project examining Real Madrid's sporting performance, player output, transfer activity and financial context across the 2015–16 baseline and the main 2016–17 to 2025–26 analysis period.

## Project overview

The project combines source-data preparation, data governance, PostgreSQL modelling, Python analysis and an interactive Power BI report. Its purpose is to build a traceable analytical foundation and communicate findings while making data coverage and limitations explicit.

## Technology stack

- **Python / Jupyter:** ingestion, profiling, data preparation, validation and domain analysis.
- **Neon PostgreSQL:** hosted PostgreSQL database with `raw`, `core` and `audit` schemas.
- **SQL:** schema creation, controlled loading, validation and analytical views.
- **Power BI:** semantic modelling, measures and interactive reporting.

## Project architecture

Source files → Python ingestion and preparation → governed master datasets → Neon PostgreSQL (`raw` / `core` / `audit`) → Power BI and analytical reports.

See [`Assets/Diagrams/Project_Architecture.png`](Assets/Diagrams/Project_Architecture.png) and [`Assets/Diagrams/Data_Pipeline.png`](Assets/Diagrams/Data_Pipeline.png).

## Power BI dashboard

The current report contains five pages: Club Overview, Player Analytics, Sporting Performance, Transfer Analytics and Financial Analytics. Screenshots are available in `Assets/Screenshots/Power_BI/`. The editable PBIP project is in `PowerBI/Project/`.

## Repository guide

| Directory / file | Contents |
|---|---|
| `Assets/` | Project banner, architecture diagrams and genuine dashboard screenshots |
| `Data/` | Raw source files, historical packages and the extracted Phase 4.16 cleaned master release |
| `Data_Governance/` | Dataset inventory, source register, data quality log and cleaning documentation |
| `Python/` | Original notebooks and Python source exports |
| `SQL/` | PostgreSQL/Neon schema, loading, validation and analytical-view scripts |
| `PowerBI/` | Editable Power BI Project (PBIP) and semantic model |
| `Reports/` | Technical, analytical, strategic and final project reports |
| `Outputs/` | Exported analytical tables, charts and historical validation evidence |

## Data scope and interpretation

- 2015–16 is treated as the baseline season; the principal analysis period is 2016–17 to 2025–26.
- The extracted Phase 4.16 master release is in `Data/Cleaned/Phase_4_16_2026-11-19/`; historical releases remain in `Data/Processed/`.
- Player-match statistics are not available in the Phase 4.16 master release; the player-match table is a header-only template.
- Player IDs are provisional name-derived keys, not official external identifiers.
- Transfer fees and dates are incomplete; missing or undisclosed fees must not be interpreted as zero.
- Financial reporting changes from standalone club reporting through 2020–21 to consolidated group reporting from 2021–22. Budgets and reported actuals must remain distinct.
- Detailed team match-log coverage is not complete for every match; result-only rows must not be presented as detailed performance statistics.

## Reproducibility and security

1. Review the relevant folder README before running scripts or notebooks.
2. Keep original source files unchanged in `Data/Raw/`.
3. Use the Phase 4.16 SQL scripts only with an understanding of their load/reset effects.
4. Store Neon credentials and other secrets in local environment variables or a local `.env` file excluded from Git.
5. Do not commit database passwords, API keys, private connection strings or credentials.
6. Validate the actual database before claiming successful live deployment; saved notebook outputs and offline checks are not proof of current live state.

## Documentation

- [Master dataset inventory and interpretation](README_Master_Datasets.md)
- [Data dictionary](Data-Dictionary.md)
- [Data sources and coverage](Data-Sources.md)
- [Data governance](Data_Governance/README.md)
- [Python notebooks and scripts](Python/README.md)
- [SQL deployment documentation](SQL/README.md)
- [Reports index](Reports/README.md)
- [Outputs index](Outputs/README.md)

## License

This repository is distributed under the MIT License. See [`LICENSE`](LICENSE). Third-party data remains subject to the terms and licences of its respective providers.
