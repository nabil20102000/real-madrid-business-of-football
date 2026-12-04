# Real Madrid — PostgreSQL / Neon SQL

This folder contains the **actual Phase 4.16 PostgreSQL deployment scripts** and the Phase 4.16 architecture/validation documentation.

The target platform for this project is Neon-hosted PostgreSQL. Neon is PostgreSQL-compatible, so the SQL DDL and query scripts use PostgreSQL syntax. The `psql` import script additionally uses the `\copy` client command.

## Folder contents

- `01_Schema_Creation/`: creates `raw`, `core`, `audit`, raw staging tables and curated/audit tables.
- `02_Data_Loading/`: imports the Phase 4.16 CSV package into `raw`, then loads curated `core` and `audit` tables.
- `03_Validation/`: checks expected row counts and key relationships.
- `04_Analytical_Views/`: creates initial read-only analytical views.
- `05_Administration/`: optional database creation and destructive schema reset scripts.
- `Database_Architecture_Phase_4_16.md`: original Phase 4.16 architecture and loading documentation.
- `Phase_4_16_Validation_Report.md`: original offline validation report and limitations.

## Deployment order

The scripts are numbered in execution order. For an existing Neon database named `real_madrid_analytics`:

1. Run `01_Schema_Creation/01_create_schemas.sql`.
2. Run `01_Schema_Creation/02_create_raw_staging.sql`.
3. Run `02_Data_Loading/03_load_raw_csvs.psql` from a working directory that contains the extracted `Real_Madrid_Phase_4_16/` folder and its `data/` subfolder.
4. Run `01_Schema_Creation/04_create_core_tables.sql`.
5. Run `02_Data_Loading/05_load_core.sql`.
6. Run `03_Validation/06_validate.sql`.
7. Run `04_Analytical_Views/07_create_views.sql`.

The CSV import script uses `\copy` paths relative to the current working directory. The SQL folder alone is not sufficient to perform a fresh load: the matching Phase 4.16 data package must also be present at the path expected by the script.

## Connecting to Neon

Use the connection string from the Neon project dashboard in `psql` or your approved database client. Keep credentials outside this repository, for example in a local environment variable. Never commit a real connection string, password, `.env` file, or API key.

Example pattern (replace locally; do not commit a real value):

```bash
psql "$DATABASE_URL" -X -v ON_ERROR_STOP=1 -f SQL/01_Schema_Creation/01_create_schemas.sql
```

For `03_load_raw_csvs.psql`, run from the project directory containing `Real_Madrid_Phase_4_16/`, and provide its actual script path.

## Important safety notes

- `03_load_raw_csvs.psql` truncates the raw staging tables before importing. It is a reload operation, not a harmless read-only query.
- `05_load_core.sql` truncates curated core/audit targets before reloading them. Do not rerun against a live database without understanding the effect and confirming backups/reload intent.
- `08_reset_schemas.sql` drops the `raw`, `core`, and `audit` schemas with `CASCADE`. It is destructive and is included for transparency only. Do not run it on the working Neon database.
- `00_create_database.sql` is an optional administrator script. For an existing Neon database, do not run it; create/manage the database through Neon as appropriate.
- Run validation after a controlled deployment and retain the output. A script file in GitHub is not, by itself, proof that the live Neon database has successfully executed it.

## Correction history

`05_load_core.sql` includes the **definitive `dim_season` correction** recorded in cells 13–14 of `Real_Madrid_Phase_4_16_PostgreSQL_Deployment_Colab.ipynb`. The corrected block preserves the season from the transfer source while assigning `NULL` to `season_role`, because that source does not contain a season-role field. This is the final correction documented by the notebook and supersedes the earlier intermediate edits in cells 10–11.

## Expected Phase 4.16 core row counts

| Table | Expected rows |
|---|---:|
| `core.fact_matches` | 631 |
| `core.fact_match_team_stats` | 631 |
| `core.fact_player_season_stats` | 386 |
| `core.fact_player_competition_stats` | 343 |
| `core.fact_player_match_stats` | 0 |
| `core.fact_transfers` | 214 |
| `core.fact_financials` | 204 |
| `core.fact_trophies` | 23 |
| `core.fact_laliga_standings` | 11 |
| `core.dim_player` | 157 |
| `core.player_name_alias_crosswalk` | 159 |

These are the Phase 4.16 package's expected validation counts. Confirm them against the live Neon database using `06_validate.sql`; do not assume the live database has these counts solely because the scripts are present.

## Source and status

Scripts were extracted from `Real_Madrid_Master_Datasets_Phase_4_16_2026-11-19.zip`. The final `05_load_core.sql` season-dimension block was updated to the definitive correction in the supplied Phase 4.16 deployment notebook. The accompanying Phase 4.16 report states that its package checks were offline checks and that live PostgreSQL execution was not run in that original preparation environment. Your Neon deployment should therefore be treated as independently verified only after running the validation script on Neon and retaining its successful result.
