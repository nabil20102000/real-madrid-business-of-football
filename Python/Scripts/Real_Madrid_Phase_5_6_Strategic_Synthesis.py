# Auto-exported from the corresponding Jupyter notebook.
# Source notebook: Notebooks/Real_Madrid_Phase_5_6_Strategic_Synthesis.ipynb
# Cell structure is preserved using Jupyter-style # %% markers.
# Notebook outputs are not executable source and are not included.

# %%

import pandas as pd
from sqlalchemy import text

# Read-only database access
def read_sql(sql):
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        conn.exec_driver_sql("SET statement_timeout = '90s'")
        return pd.read_sql_query(text(sql), conn)

print("Phase 5.6 database connection helper ready.")

# %%

# PHASE 5.6 — DATABASE CONNECTION SETUP

%pip -q install sqlalchemy psycopg2-binary

import pandas as pd
import getpass

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

# 1. Securely request Neon connection string
DATABASE_URL = getpass.getpass(
    "Enter Neon PostgreSQL connection string: "
)

# 2. Configure PostgreSQL driver
db_url = make_url(DATABASE_URL)

if db_url.drivername in ("postgres", "postgresql", "postgresql+psycopg"):
    db_url = db_url.set(drivername="postgresql+psycopg2")

# Ensure SSL
if "sslmode" not in db_url.query:
    db_url = db_url.update_query_dict({"sslmode": "require"})

# 3. Create database engine
engine = create_engine(
    db_url,
    pool_pre_ping=True
)

# 4. Define read-only SQL function
def read_sql(sql):
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        conn.exec_driver_sql("SET statement_timeout = '90s'")
        return pd.read_sql_query(text(sql), conn)

# 5. Test connection
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")

    connection_test = pd.read_sql_query(
        text("""
            SELECT
                current_database() AS database_name,
                version() AS postgres_version
        """),
        conn
    )

display(connection_test)

print("Phase 5.6 database connection established.")
print("Read-only SQL helper initialized.")

# %%

# PHASE 5.6.1 — CROSS-WORKSTREAM SCHEMA INVENTORY

phase56_schema_df = read_sql("""
SELECT
    table_name,
    ordinal_position,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'core'
AND table_name IN (
    'fact_matches',
    'fact_match_team_stats',
    'fact_player_match_stats',
    'fact_player_season_stats',
    'fact_player_competition_stats',
    'fact_transfers',
    'fact_financials',
    'v_player_season_summary',
    'v_financial_metrics'
)
ORDER BY
    table_name,
    ordinal_position;
""")

display(phase56_schema_df)

print("Total analytical columns:", len(phase56_schema_df))
print("Tables inspected:", phase56_schema_df["table_name"].nunique())

# %%

# PHASE 5.6.1 — INTEGRATION KEY INVENTORY

key_patterns = (
    "season", "date", "player", "competition",
    "reporting_period", "metric", "direction",
    "venue", "result", "goals", "transfer",
    "entity_scope", "data_type", "fee"
)

integration_keys_df = phase56_schema_df[
    phase56_schema_df["column_name"].str.contains(
        "|".join(key_patterns),
        case=False,
        na=False
    )
].copy()

# Summarize columns by analytical object
schema_summary_df = (
    phase56_schema_df
    .groupby("table_name")
    .agg(
        column_count=("column_name", "count"),
        available_columns=(
            "column_name",
            lambda x: ", ".join(x)
        )
    )
    .reset_index()
)

print("ANALYTICAL OBJECT SUMMARY")
display(schema_summary_df)

print("POTENTIAL INTEGRATION KEYS")
display(
    integration_keys_df[
        ["table_name", "column_name", "data_type"]
    ].reset_index(drop=True)
)

print("Total integration fields:", len(integration_keys_df))

# %%

# PHASE 5.6.2 — INTEGRATION KEY VALIDATION

# Identify important potential join keys
key_patterns = [
    "match_id",
    "transfer_id",
    "player_id",
    "player_key_candidate",
    "season",
    "season_role",
    "match_date",
    "competition",
    "competition_edition",
    "competition_scope",
    "reporting_period",
    "metric_name",
    "segment",
    "entity_scope",
    "data_type",
    "direction",
    "transfer_type"
]

phase562_keys_df = phase56_schema_df[
    phase56_schema_df["column_name"].isin(key_patterns)
].copy()

phase562_keys_df = phase562_keys_df.sort_values(
    ["table_name", "column_name"]
).reset_index(drop=True)

print("INTEGRATION KEY INVENTORY")
display(phase562_keys_df)

print("KEY AVAILABILITY BY TABLE")

phase562_summary_df = (
    phase562_keys_df
    .groupby("table_name")
    .agg(
        available_key_count=("column_name", "count"),
        available_keys=(
            "column_name",
            lambda x: ", ".join(x)
        )
    )
    .reset_index()
)

display(phase562_summary_df)

print("Total candidate integration keys:", len(phase562_keys_df))

# %%

# ============================================================
# PHASE 5.6.3 — COMPOSITE KEY UNIQUENESS & INTEGRITY
# ============================================================

phase563_key_specs = [
    ("fact_matches",
     ["match_id"], ["match_id"]),

    ("fact_match_team_stats",
     ["match_id"], ["match_id"]),

    ("fact_player_match_stats",
     ["match_id", "player_id"], ["match_id", "player_id"]),

    ("fact_player_season_stats",
     ["player_id", "season", "season_role", "competition_scope"],
     ["player_id", "season", "season_role"]),

    ("fact_player_competition_stats",
     ["player_id", "season", "competition", "competition_edition"],
     ["player_id", "season", "competition", "competition_edition"]),

    ("fact_transfers",
     ["transfer_id"], ["transfer_id"]),

    ("fact_financials",
     ["reporting_period", "metric_name", "segment",
      "entity_scope", "data_type"],
     ["reporting_period", "metric_name", "entity_scope", "data_type"]),

    ("v_financial_metrics",
     ["reporting_period", "metric_name", "segment",
      "entity_scope", "data_type"],
     ["reporting_period", "metric_name", "entity_scope", "data_type"]),

    ("v_player_season_summary",
     ["player_key_candidate", "season", "season_role",
      "competition_scope"],
     ["player_key_candidate", "season", "season_role"])
]

phase563_queries = []

for table, key_cols, required_cols in phase563_key_specs:

    key_sql = ", ".join(key_cols)

    missing_condition = " OR ".join(
        f"{col} IS NULL" for col in required_cols
    )

    valid_condition = " AND ".join(
        f"{col} IS NOT NULL" for col in required_cols
    )

    distinct_expression = (
        key_cols[0] if len(key_cols) == 1
        else f"({key_sql})"
    )

    phase563_queries.append(f"""
        SELECT
            '{table}' AS table_name,
            '{' + ' + '.join(key_cols) + '}' AS candidate_key,

            COUNT(*) AS total_records,

            COUNT(*) FILTER (
                WHERE {missing_condition}
            ) AS missing_key_records,

            COUNT(*) FILTER (
                WHERE {valid_condition}
            ) AS eligible_records,

            COUNT(DISTINCT {distinct_expression})
                FILTER (WHERE {valid_condition})
                AS distinct_keys,

            (
                SELECT COUNT(*)
                FROM (
                    SELECT {key_sql}
                    FROM core.{table}
                    WHERE {valid_condition}
                    GROUP BY {key_sql}
                    HAVING COUNT(*) > 1
                ) d
            ) AS duplicate_key_groups,

            (
                SELECT COALESCE(SUM(duplicate_count), 0)
                FROM (
                    SELECT COUNT(*) AS duplicate_count
                    FROM core.{table}
                    WHERE {valid_condition}
                    GROUP BY {key_sql}
                    HAVING COUNT(*) > 1
                ) d
            ) AS records_in_duplicate_groups

        FROM core.{table}
    """)

phase563_sql = "\nUNION ALL\n".join(phase563_queries)

phase563_key_audit_df = read_sql(phase563_sql)

print("PHASE 5.6.3 — KEY INTEGRITY RESULTS")

display(
    phase563_key_audit_df.sort_values(
        ["table_name"]
    ).reset_index(drop=True)
)

print("TOTAL OBJECTS TESTED:", len(phase563_key_audit_df))

print(
    "TOTAL DUPLICATE KEY GROUPS:",
    phase563_key_audit_df["duplicate_key_groups"].sum()
)

print(
    "TOTAL MISSING KEY RECORDS:",
    phase563_key_audit_df["missing_key_records"].sum()
)

# %%

# ============================================================
# PHASE 5.6.3 — FINAL PLAYER MATCH DATA DIAGNOSTIC
# ============================================================

phase563_player_match_counts_df = read_sql("""
SELECT
    'raw.real_madrid_player_match_stats' AS table_name,
    COUNT(*) AS total_records
FROM raw.real_madrid_player_match_stats

UNION ALL

SELECT
    'core.fact_player_match_stats',
    COUNT(*)
FROM core.fact_player_match_stats;
""")

display(phase563_player_match_counts_df)

# Inspect available source and destination columns

phase563_player_match_columns_df = read_sql("""
SELECT
    table_schema,
    table_name,
    ordinal_position,
    column_name,
    data_type
FROM information_schema.columns
WHERE
    (table_schema = 'raw'
     AND table_name = 'real_madrid_player_match_stats')
    OR
    (table_schema = 'core'
     AND table_name = 'fact_player_match_stats')
ORDER BY table_schema, ordinal_position;
""")

display(phase563_player_match_columns_df)

# %%

# ============================================================
# PHASE 5.6.4.1 — MATCH ↔ TEAM STATISTICS COVERAGE
# ============================================================

phase564_match_coverage_df = read_sql("""
WITH match_ids AS (
    SELECT match_id
    FROM core.fact_matches
),
team_ids AS (
    SELECT match_id
    FROM core.fact_match_team_stats
)
SELECT
    (SELECT COUNT(*) FROM match_ids)
        AS total_matches,

    (SELECT COUNT(DISTINCT match_id) FROM match_ids)
        AS unique_match_ids,

    (SELECT COUNT(*) FROM team_ids)
        AS total_team_stat_records,

    (SELECT COUNT(DISTINCT match_id) FROM team_ids)
        AS unique_team_stat_match_ids,

    (
        SELECT COUNT(*)
        FROM match_ids m
        WHERE EXISTS (
            SELECT 1
            FROM team_ids t
            WHERE t.match_id = m.match_id
        )
    ) AS matches_with_team_statistics,

    (
        SELECT COUNT(*)
        FROM match_ids m
        WHERE NOT EXISTS (
            SELECT 1
            FROM team_ids t
            WHERE t.match_id = m.match_id
        )
    ) AS matches_without_team_statistics,

    (
        SELECT COUNT(*)
        FROM team_ids t
        WHERE NOT EXISTS (
            SELECT 1
            FROM match_ids m
            WHERE m.match_id = t.match_id
        )
    ) AS team_statistics_without_match;
""")

display(phase564_match_coverage_df)

# %%

# ============================================================
# PHASE 5.6.4.2 — PLAYER WORKSTREAM INTEGRATION
# ============================================================

phase564_player_coverage_df = read_sql("""
WITH season_players AS (
    SELECT DISTINCT
        player_id,
        player_key_candidate,
        season
    FROM core.fact_player_season_stats
),
competition_players AS (
    SELECT DISTINCT
        player_id,
        player_key_candidate,
        season
    FROM core.fact_player_competition_stats
)
SELECT
    (SELECT COUNT(*) FROM season_players)
        AS season_player_records,

    (SELECT COUNT(*) FROM competition_players)
        AS competition_player_records,

    (
        SELECT COUNT(*)
        FROM season_players s
        WHERE s.player_id IS NOT NULL
          AND EXISTS (
              SELECT 1
              FROM competition_players c
              WHERE c.player_id = s.player_id
                AND c.season = s.season
          )
    ) AS matched_player_seasons_by_id,

    (
        SELECT COUNT(*)
        FROM season_players s
        WHERE s.player_key_candidate IS NOT NULL
          AND EXISTS (
              SELECT 1
              FROM competition_players c
              WHERE c.player_key_candidate =
                    s.player_key_candidate
                AND c.season = s.season
          )
    ) AS matched_player_seasons_by_candidate,

    (
        SELECT COUNT(*)
        FROM season_players s
        WHERE NOT EXISTS (
            SELECT 1
            FROM competition_players c
            WHERE c.player_id = s.player_id
              AND c.season = s.season
        )
    ) AS season_records_without_competition_match,

    (
        SELECT COUNT(*)
        FROM competition_players c
        WHERE NOT EXISTS (
            SELECT 1
            FROM season_players s
            WHERE s.player_id = c.player_id
              AND s.season = c.season
        )
    ) AS competition_records_without_season_match;
""")

display(phase564_player_coverage_df)

# %%

# ============================================================
# PHASE 5.6.4.3 — TRANSFER ↔ PLAYER STATISTICS COVERAGE
# ============================================================

phase564_transfer_coverage_df = read_sql("""
SELECT
    COUNT(*) AS total_transfers,

    COUNT(*) FILTER (
        WHERE t.player_id IS NULL
    ) AS transfers_missing_player_id,

    COUNT(*) FILTER (
        WHERE t.season IS NULL
    ) AS transfers_missing_season,

    COUNT(*) FILTER (
        WHERE EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
              AND p.season = t.season
        )
    ) AS transfers_matched_by_player_id,

    COUNT(*) FILTER (
        WHERE EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_key_candidate =
                  t.player_key_candidate
              AND p.season = t.season
        )
    ) AS transfers_matched_by_player_candidate,

    COUNT(*) FILTER (
        WHERE NOT EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
              AND p.season = t.season
        )
    ) AS transfers_without_player_season_match

FROM core.fact_transfers t;
""")

display(phase564_transfer_coverage_df)

# %%

# ============================================================
# PHASE 5.6.4.4 — FINANCIAL ↔ SPORTING PERIOD ALIGNMENT
# ============================================================

phase564_period_coverage_df = read_sql("""
WITH sporting_periods AS (
    SELECT DISTINCT season
    FROM core.fact_matches
    WHERE season IS NOT NULL

    UNION

    SELECT DISTINCT season
    FROM core.fact_player_season_stats
    WHERE season IS NOT NULL

    UNION

    SELECT DISTINCT season
    FROM core.fact_transfers
    WHERE season IS NOT NULL
),
financial_periods AS (
    SELECT DISTINCT reporting_period
    FROM core.fact_financials
    WHERE reporting_period IS NOT NULL
)
SELECT
    COUNT(*) AS total_sporting_periods,

    COUNT(*) FILTER (
        WHERE EXISTS (
            SELECT 1
            FROM financial_periods f
            WHERE f.reporting_period = s.season
        )
    ) AS periods_with_financial_data,

    COUNT(*) FILTER (
        WHERE NOT EXISTS (
            SELECT 1
            FROM financial_periods f
            WHERE f.reporting_period = s.season
        )
    ) AS sporting_periods_without_financial_data

FROM sporting_periods s;
""")

display(phase564_period_coverage_df)

# %%

# ============================================================
# PHASE 5.6.5.1 — UNMATCHED PLAYER-SEASON CLASSIFICATION
# ============================================================

phase565_player_exceptions_df = read_sql("""
WITH unmatched AS (
    SELECT
        p.player_name,
        p.player_id,
        p.player_key_candidate,
        p.season,
        p.season_role,
        p.competition_scope,
        p.appearances
    FROM core.fact_player_season_stats p
    WHERE NOT EXISTS (
        SELECT 1
        FROM core.fact_player_competition_stats c
        WHERE c.player_id = p.player_id
          AND c.season = p.season
    )
)
SELECT
    season,
    season_role,
    competition_scope,

    CASE
        WHEN appearances = 0 THEN 'ZERO APPEARANCES'
        WHEN appearances > 0 THEN 'ACTIVE PLAYER'
        ELSE 'MISSING APPEARANCES'
    END AS record_class,

    COUNT(*) AS records,
    SUM(appearances) AS total_appearances

FROM unmatched
GROUP BY
    season,
    season_role,
    competition_scope,
    record_class
ORDER BY season, record_class;
""")

display(phase565_player_exceptions_df)

# %%

# ============================================================
# PHASE 5.6.5.2 — ORPHAN COMPETITION RECORDS
# ============================================================

phase565_competition_exceptions_df = read_sql("""
SELECT
    c.player_name,
    c.player_id,
    c.player_key_candidate,
    c.season,
    c.competition,
    c.competition_edition,
    c.appearances,
    c.data_status

FROM core.fact_player_competition_stats c

WHERE NOT EXISTS (
    SELECT 1
    FROM core.fact_player_season_stats p
    WHERE p.player_id = c.player_id
      AND p.season = c.season
)

ORDER BY c.season, c.player_name;
""")

display(phase565_competition_exceptions_df)

# %%

# ============================================================
# PHASE 5.6.5.3 — UNMATCHED TRANSFER CLASSIFICATION
# ============================================================

phase565_transfer_exceptions_df = read_sql("""
SELECT
    t.season,
    t.direction,
    t.transfer_type,
    COUNT(*) AS unmatched_transfers

FROM core.fact_transfers t

WHERE NOT EXISTS (
    SELECT 1
    FROM core.fact_player_season_stats p
    WHERE p.player_id = t.player_id
      AND p.season = t.season
)

GROUP BY
    t.season,
    t.direction,
    t.transfer_type

ORDER BY
    t.season,
    t.direction,
    t.transfer_type;
""")

display(phase565_transfer_exceptions_df)

# %%

# ============================================================
# PHASE 5.6.5.4 — PLAYER-SEASON CROSS-SEASON DIAGNOSIS
# ============================================================

phase565_player_crosscheck_df = read_sql("""
WITH unmatched AS (
    SELECT p.*
    FROM core.fact_player_season_stats p
    WHERE NOT EXISTS (
        SELECT 1
        FROM core.fact_player_competition_stats c
        WHERE c.player_id = p.player_id
          AND c.season = p.season
    )
)
SELECT
    u.player_name,
    u.player_id,
    u.player_key_candidate,
    u.season,
    u.season_role,
    u.appearances,

    CASE
        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_competition_stats c
            WHERE c.player_id = u.player_id
               OR c.player_key_candidate = u.player_key_candidate
        )
        THEN 'PLAYER EXISTS IN OTHER COMPETITION RECORDS'
        ELSE 'NO COMPETITION RECORD FOR PLAYER'
    END AS classification,

    COALESCE((
        SELECT STRING_AGG(DISTINCT c.season, ', ' ORDER BY c.season)
        FROM core.fact_player_competition_stats c
        WHERE c.player_id = u.player_id
           OR c.player_key_candidate = u.player_key_candidate
    ), 'None') AS competition_seasons

FROM unmatched u
ORDER BY u.season, u.player_name;
""")

display(phase565_player_crosscheck_df)

# %%

# ============================================================
# PHASE 5.6.5.5 — COMPETITION ORPHAN SEASON DIAGNOSIS
# ============================================================

phase565_orphan_crosscheck_df = read_sql("""
SELECT
    c.player_name,
    c.player_id,
    c.player_key_candidate,
    c.season,
    c.competition,
    c.competition_edition,
    c.appearances,

    CASE
        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = c.player_id
               OR p.player_key_candidate = c.player_key_candidate
        )
        THEN 'PLAYER EXISTS IN ANOTHER SEASON'
        ELSE 'NO PLAYER SEASON RECORD'
    END AS classification,

    COALESCE((
        SELECT STRING_AGG(DISTINCT p.season, ', ' ORDER BY p.season)
        FROM core.fact_player_season_stats p
        WHERE p.player_id = c.player_id
           OR p.player_key_candidate = c.player_key_candidate
    ), 'None') AS player_seasons

FROM core.fact_player_competition_stats c

WHERE NOT EXISTS (
    SELECT 1
    FROM core.fact_player_season_stats p
    WHERE p.player_id = c.player_id
      AND p.season = c.season
)

ORDER BY c.player_name;
""")

display(phase565_orphan_crosscheck_df)

# %%

# ============================================================
# PHASE 5.6.5.6 — TRANSFER CROSS-SEASON DIAGNOSIS
# ============================================================

phase565_transfer_crosscheck_df = read_sql("""
WITH unmatched AS (
    SELECT t.*
    FROM core.fact_transfers t
    WHERE NOT EXISTS (
        SELECT 1
        FROM core.fact_player_season_stats p
        WHERE p.player_id = t.player_id
          AND p.season = t.season
    )
)
SELECT
    t.season,
    t.direction,
    t.transfer_type,

    CASE
        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
               OR p.player_key_candidate = t.player_key_candidate
        )
        THEN 'PLAYER EXISTS IN ANOTHER SEASON'
        ELSE 'NO PLAYER SEASON RECORD'
    END AS classification,

    COUNT(*) AS transfer_records

FROM unmatched t

GROUP BY
    t.season,
    t.direction,
    t.transfer_type,
    classification

ORDER BY
    t.season,
    t.direction,
    t.transfer_type,
    classification;
""")

display(phase565_transfer_crosscheck_df)

# %%

# ============================================================
# PHASE 5.6.5.7 — INDIVIDUAL TRANSFER EXCEPTION AUDIT
# ============================================================

phase565_transfer_detail_df = read_sql("""
SELECT
    t.*,

    CASE
        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
              AND p.season = t.season
        )
        THEN 'MATCHED BY PLAYER ID'

        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_key_candidate =
                  t.player_key_candidate
              AND p.season = t.season
        )
        THEN 'MATCHED BY PLAYER KEY'

        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
               OR p.player_key_candidate =
                  t.player_key_candidate
        )
        THEN 'PLAYER EXISTS IN ANOTHER SEASON'

        ELSE 'NO PLAYER SEASON RECORD'
    END AS integration_classification,

    COALESCE((
        SELECT STRING_AGG(
            DISTINCT p.season,
            ', ' ORDER BY p.season
        )
        FROM core.fact_player_season_stats p
        WHERE p.player_id = t.player_id
           OR p.player_key_candidate =
              t.player_key_candidate
    ), 'None') AS available_player_seasons

FROM core.fact_transfers t

WHERE NOT EXISTS (
    SELECT 1
    FROM core.fact_player_season_stats p
    WHERE p.player_id = t.player_id
      AND p.season = t.season
)

ORDER BY
    t.season,
    t.direction,
    t.player_name;
""")

display(phase565_transfer_detail_df)

print(
    "Unmatched transfer records:",
    len(phase565_transfer_detail_df)
)

# %%

# ============================================================
# PHASE 5.6.5.7 — INDIVIDUAL TRANSFER EXCEPTION AUDIT
# ============================================================

phase565_transfer_detail_df = read_sql("""
SELECT
    t.*,

    CASE
        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
              AND p.season = t.season
        )
        THEN 'MATCHED BY PLAYER ID'

        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_key_candidate =
                  t.player_key_candidate
              AND p.season = t.season
        )
        THEN 'MATCHED BY PLAYER KEY'

        WHEN EXISTS (
            SELECT 1
            FROM core.fact_player_season_stats p
            WHERE p.player_id = t.player_id
               OR p.player_key_candidate =
                  t.player_key_candidate
        )
        THEN 'PLAYER EXISTS IN ANOTHER SEASON'

        ELSE 'NO PLAYER SEASON RECORD'
    END AS integration_classification,

    COALESCE((
        SELECT STRING_AGG(
            DISTINCT p.season,
            ', ' ORDER BY p.season
        )
        FROM core.fact_player_season_stats p
        WHERE p.player_id = t.player_id
           OR p.player_key_candidate =
              t.player_key_candidate
    ), 'None') AS available_player_seasons

FROM core.fact_transfers t

WHERE NOT EXISTS (
    SELECT 1
    FROM core.fact_player_season_stats p
    WHERE p.player_id = t.player_id
      AND p.season = t.season
)

ORDER BY
    t.season,
    t.direction,
    t.player_name;
""")

display(phase565_transfer_detail_df)

print(
    "Unmatched transfer records:",
    len(phase565_transfer_detail_df)
)

# %%

# ============================================================
# PHASE 5.6.5.8 — FINAL TRANSFER EXCEPTION CLASSIFICATION
# ============================================================

phase565_transfer_final_df = read_sql("""
WITH classified AS (
    SELECT
        t.transfer_id,
        t.player_id,
        t.player_key_candidate,
        t.player_name,
        t.season,
        t.direction,
        t.transfer_type,
        t.from_club,
        t.to_club,
        t.reported_fee_text,

        CASE
            WHEN EXISTS (
                SELECT 1
                FROM core.fact_player_season_stats p
                WHERE p.player_id = t.player_id
                  AND p.season = t.season
            )
            THEN 'SAME-SEASON MATCH BY PLAYER ID'

            WHEN EXISTS (
                SELECT 1
                FROM core.fact_player_season_stats p
                WHERE p.player_key_candidate =
                      t.player_key_candidate
                  AND p.season = t.season
            )
            THEN 'SAME-SEASON MATCH BY PLAYER KEY'

            WHEN EXISTS (
                SELECT 1
                FROM core.fact_player_season_stats p
                WHERE p.player_id = t.player_id
                   OR p.player_key_candidate =
                      t.player_key_candidate
            )
            THEN 'PLAYER EXISTS IN OTHER SEASON'

            ELSE 'NO PLAYER SEASON RECORD'
        END AS integration_classification

    FROM core.fact_transfers t
)

SELECT
    integration_classification,
    direction,
    transfer_type,
    COUNT(*) AS transfer_records,
    COUNT(DISTINCT player_id) AS unique_players

FROM classified

GROUP BY
    integration_classification,
    direction,
    transfer_type

ORDER BY
    integration_classification,
    direction,
    transfer_type;
""")

display(phase565_transfer_final_df)

print(
    "Total classified transfers:",
    phase565_transfer_final_df["transfer_records"].sum()
)

# %%

# ============================================================
# PHASE 5.6.6 — FINAL TRANSFER INTEGRATION VALIDATION
# ============================================================

phase566_final_validation_df = read_sql("""

WITH transfer_classification AS (
    SELECT
        t.*,

        CASE
            WHEN EXISTS (
                SELECT 1
                FROM core.fact_player_season_stats p
                WHERE p.player_id = t.player_id
                  AND p.season = t.season
            )
            THEN 'SAME-SEASON MATCH BY PLAYER ID'

            WHEN EXISTS (
                SELECT 1
                FROM core.fact_player_season_stats p
                WHERE p.player_key_candidate =
                      t.player_key_candidate
                  AND p.season = t.season
            )
            THEN 'SAME-SEASON MATCH BY PLAYER KEY'

            WHEN EXISTS (
                SELECT 1
                FROM core.fact_player_season_stats p
                WHERE p.player_id = t.player_id
                   OR p.player_key_candidate =
                      t.player_key_candidate
            )
            THEN 'PLAYER EXISTS IN OTHER SEASON'

            ELSE 'NO PLAYER SEASON RECORD'
        END AS integration_status

    FROM core.fact_transfers t
),

duplicate_ids AS (
    SELECT COUNT(*) AS duplicate_groups
    FROM (
        SELECT transfer_id
        FROM core.fact_transfers
        GROUP BY transfer_id
        HAVING COUNT(*) > 1
    ) d
),

raw_fact_reconciliation AS (
    SELECT COUNT(*) AS unmatched_keys
    FROM raw.real_madrid_transfers r
    FULL OUTER JOIN core.fact_transfers f
        ON r.transfer_id = f.transfer_id
    WHERE r.transfer_id IS NULL
       OR f.transfer_id IS NULL
)

SELECT

    (SELECT COUNT(*)
     FROM raw.real_madrid_transfers)
        AS raw_records,

    (SELECT COUNT(*)
     FROM core.fact_transfers)
        AS fact_records,

    (SELECT COUNT(DISTINCT transfer_id)
     FROM core.fact_transfers)
        AS unique_transfer_ids,

    (SELECT duplicate_groups
     FROM duplicate_ids)
        AS duplicate_transfer_id_groups,

    (SELECT COUNT(*)
     FROM core.fact_transfers
     WHERE transfer_id IS NULL)
        AS missing_transfer_ids,

    (SELECT COUNT(*)
     FROM core.fact_transfers
     WHERE player_id IS NULL)
        AS missing_player_ids,

    (SELECT COUNT(*)
     FROM core.fact_transfers
     WHERE season IS NULL)
        AS missing_seasons,

    (SELECT COUNT(*)
     FROM transfer_classification)
        AS classified_records,

    (SELECT COUNT(*)
     FROM transfer_classification
     WHERE integration_status =
       'SAME-SEASON MATCH BY PLAYER ID')
        AS same_season_id_matches,

    (SELECT COUNT(*)
     FROM transfer_classification
     WHERE integration_status =
       'SAME-SEASON MATCH BY PLAYER KEY')
        AS same_season_key_matches,

    (SELECT COUNT(*)
     FROM transfer_classification
     WHERE integration_status =
       'PLAYER EXISTS IN OTHER SEASON')
        AS other_season_matches,

    (SELECT COUNT(*)
     FROM transfer_classification
     WHERE integration_status =
       'NO PLAYER SEASON RECORD')
        AS no_player_season_matches,

    (SELECT unmatched_keys
     FROM raw_fact_reconciliation)
        AS raw_fact_key_mismatches;

""")

display(phase566_final_validation_df)

print("PHASE 5.6.6 — VALIDATION SUMMARY")
print("Transfer integration control checks executed.")
