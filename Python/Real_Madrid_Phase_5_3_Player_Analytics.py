# Auto-exported from the corresponding Jupyter notebook.
# Source notebook: Notebooks/Real_Madrid_Phase_5_3_Player_Analytics.ipynb
# Cell structure is preserved using Jupyter-style # %% markers.
# Notebook outputs are not executable source and are not included.

# %%
!pip -q install "sqlalchemy>=2.0,<3" "psycopg2-binary>=2.9" pandas matplotlib

# %%
from getpass import getpass
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
import re, json, zipfile
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

raw_dsn = getpass("Paste Neon URI (hidden input): ").strip()
match = re.search(r'postgres(?:ql)?://[^\s\'"]+', raw_dsn)
if not match:
    raise ValueError("No PostgreSQL URI found. Copy the direct Connection string from Neon.")

dsn = match.group(0).rstrip(";")
url = make_url(dsn)
url = url.set(drivername="postgresql+psycopg2", database="real_madrid_analytics")

engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 20}
)

with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    conn.exec_driver_sql("SET statement_timeout = '90s'")
    identity = dict(conn.execute(text("""
        SELECT current_database() AS database_name,
               current_user AS database_role,
               version() AS server_version,
               current_setting('transaction_read_only') AS read_only
    """)).mappings().one())

print("Connection: SUCCESS")
print("Database:", identity["database_name"])
print("Role:", identity["database_role"])
print("Server:", identity["server_version"].split(",")[0])
print("Read-only:", identity["read_only"])

assert identity["database_name"] == "real_madrid_analytics"
assert identity["read_only"] == "on"
print("PHASE 5.2 CONNECTION VERIFIED")

# %%
def read_sql(sql):
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        conn.exec_driver_sql("SET statement_timeout = '90s'")
        return pd.read_sql_query(text(sql), conn)

required_columns = {
    "fact_matches": {
        "match_id", "season", "season_role", "match_date", "competition",
        "competition_edition", "opponent", "real_madrid_venue",
        "real_madrid_goals_for", "real_madrid_goals_against",
        "match_status", "penalty_shootout", "penalty_winner"
    },
    "fact_match_team_stats": {
        "match_id", "season", "competition", "competition_edition",
        "goals_for", "goals_against", "possession_pct", "attendance",
        "match_log_available", "statistics_level"
    },
    "fact_laliga_standings": {
        "season", "season_role", "final_position", "played", "wins",
        "draws", "losses", "goals_for", "goals_against",
        "goal_difference", "points", "league_champion"
    }
}

schema_records = []
for table_name, expected in required_columns.items():
    cols = read_sql(f"""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_schema = 'core' AND table_name = '{table_name}'
        ORDER BY ordinal_position
    """)["column_name"].tolist()
    missing = sorted(expected - set(cols))
    schema_records.append({
        "table_name": table_name,
        "actual_columns": len(cols),
        "required_columns_checked": len(expected),
        "missing_required_columns": ", ".join(missing) if missing else "",
        "status": "PASS" if not missing else "REVIEW"
    })

schema_check_df = pd.DataFrame(schema_records)
display(schema_check_df)

if not (schema_check_df["status"] == "PASS").all():
    raise RuntimeError("Schema does not match the Phase 4.16 column map. Stop and inspect.")

# %%
print("read_sql available:", callable(read_sql))
print("Database engine available:", 'engine' in globals())

# %%

# PHASE 5.3.1 — PLAYER DATABASE INVENTORY

player_tables_df = read_sql("""
SELECT
    table_schema,
    table_name,
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_schema = 'core'
  AND (
      LOWER(table_name) LIKE '%player%'
      OR LOWER(column_name) LIKE '%player%'
  )
ORDER BY
    table_name,
    ordinal_position;
""")

display(player_tables_df)

print("PLAYER-RELATED TABLES:")
print(player_tables_df["table_name"].unique())

# %%

# VERIFY PLAYER MATCH STATISTICS

player_match_stats_check_df = read_sql("""
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT match_id) AS unique_matches
FROM core.fact_player_match_stats;
""")

display(player_match_stats_check_df)

# %%

# PHASE 5.3.1 — PLAYER TABLE RECORD COUNTS

player_table_counts_df = read_sql("""
SELECT 'dim_player' AS table_name,
       COUNT(*) AS total_records
FROM core.dim_player

UNION ALL

SELECT 'fact_player_competition_stats',
       COUNT(*)
FROM core.fact_player_competition_stats

UNION ALL

SELECT 'fact_player_match_stats',
       COUNT(*)
FROM core.fact_player_match_stats

UNION ALL

SELECT 'fact_player_season_stats',
       COUNT(*)
FROM core.fact_player_season_stats

UNION ALL

SELECT 'fact_transfers',
       COUNT(*)
FROM core.fact_transfers

UNION ALL

SELECT 'player_name_alias_crosswalk',
       COUNT(*)
FROM core.player_name_alias_crosswalk

UNION ALL

SELECT 'v_player_season_summary',
       COUNT(*)
FROM core.v_player_season_summary;
""")

display(player_table_counts_df)

# %%

# PHASE 5.3.1 — COMPLETE PLAYER COLUMN INVENTORY

player_column_summary_df = read_sql("""
SELECT
    table_name,
    COUNT(*) AS column_count,
    STRING_AGG(
        column_name || ' (' || data_type || ')',
        ', ' ORDER BY ordinal_position
    ) AS columns
FROM information_schema.columns
WHERE table_schema = 'core'
  AND table_name IN (
      'dim_player',
      'fact_player_competition_stats',
      'fact_player_match_stats',
      'fact_player_season_stats',
      'fact_transfers',
      'player_name_alias_crosswalk',
      'v_player_season_summary'
  )
GROUP BY table_name
ORDER BY table_name;
""")

display(player_column_summary_df)

# %%

# PHASE 5.3.1 — COMPLETE PLAYER SCHEMA INSPECTION

import pandas as pd

player_schema_df = read_sql("""
SELECT
    table_name,
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_schema = 'core'
  AND table_name IN (
      'dim_player',
      'fact_player_season_stats',
      'fact_player_competition_stats',
      'player_name_alias_crosswalk',
      'v_player_season_summary',
      'fact_transfers'
  )
ORDER BY table_name, ordinal_position;
""")

with pd.option_context(
    'display.max_rows', None,
    'display.max_columns', None,
    'display.max_colwidth', 100
):
    display(player_schema_df)

# %%

# PHASE 5.3.1 — PLAYER TABLE CONSTRAINTS

player_constraints_df = read_sql("""
SELECT
    tc.table_name,
    tc.constraint_type,
    tc.constraint_name,
    kcu.column_name,
    ccu.table_name AS referenced_table,
    ccu.column_name AS referenced_column

FROM information_schema.table_constraints tc

LEFT JOIN information_schema.key_column_usage kcu
    ON tc.constraint_name = kcu.constraint_name
    AND tc.table_schema = kcu.constraint_schema

LEFT JOIN information_schema.constraint_column_usage ccu
    ON tc.constraint_name = ccu.constraint_name
    AND tc.table_schema = ccu.constraint_schema

WHERE tc.table_schema = 'core'
  AND tc.table_name IN (
      'dim_player',
      'fact_player_season_stats',
      'fact_player_competition_stats',
      'player_name_alias_crosswalk',
      'fact_transfers'
  )
  AND tc.constraint_type IN (
      'PRIMARY KEY',
      'FOREIGN KEY',
      'UNIQUE'
  )

ORDER BY tc.table_name, tc.constraint_type;
""")

display(player_constraints_df)

# %%

# PHASE 5.3.1 — VERIFIED CONSTRAINT DEFINITIONS

player_constraints_verified_df = read_sql("""
SELECT
    tbl.relname AS table_name,
    con.conname AS constraint_name,

    CASE con.contype
        WHEN 'p' THEN 'PRIMARY KEY'
        WHEN 'f' THEN 'FOREIGN KEY'
        WHEN 'u' THEN 'UNIQUE'
        ELSE con.contype::TEXT
    END AS constraint_type,

    pg_get_constraintdef(con.oid) AS constraint_definition

FROM pg_constraint con

JOIN pg_class tbl
    ON tbl.oid = con.conrelid

JOIN pg_namespace ns
    ON ns.oid = tbl.relnamespace

WHERE ns.nspname = 'core'
  AND tbl.relname IN (
      'dim_player',
      'fact_player_season_stats',
      'fact_player_competition_stats',
      'player_name_alias_crosswalk',
      'fact_transfers'
  )
  AND con.contype IN ('p', 'f', 'u')

ORDER BY
    tbl.relname,
    con.contype,
    con.conname;
""")

display(player_constraints_verified_df)

# %%

# PHASE 5.3.1 — PLAYER SEASON DATA QUALITY

player_season_quality_df = read_sql("""
SELECT
    COUNT(*) AS total_records,

    COUNT(DISTINCT player_key_candidate)
        AS unique_players,

    COUNT(DISTINCT season)
        AS unique_seasons,

    COUNT(DISTINCT (
        player_key_candidate, season
    )) AS unique_player_season_pairs,

    COUNT(*) FILTER (
        WHERE player_id IS NULL
    ) AS missing_player_ids,

    COUNT(*) FILTER (
        WHERE player_name IS NULL
           OR BTRIM(player_name) = ''
    ) AS missing_player_names,

    COUNT(*) FILTER (
        WHERE position IS NULL
           OR BTRIM(position) = ''
    ) AS missing_positions,

    COUNT(*) FILTER (
        WHERE appearances IS NULL
    ) AS missing_appearances,

    COUNT(*) FILTER (
        WHERE starts IS NULL
    ) AS missing_starts,

    COUNT(*) FILTER (
        WHERE minutes IS NULL
    ) AS missing_minutes,

    COUNT(*) FILTER (
        WHERE goals IS NULL
    ) AS missing_goals,

    COUNT(*) FILTER (
        WHERE assists IS NULL
    ) AS missing_assists,

    COUNT(*) FILTER (
        WHERE goal_contributions IS NULL
    ) AS missing_goal_contributions,

    COUNT(*) FILTER (
        WHERE appearances = 0
    ) AS zero_appearance_records,

    COUNT(*) FILTER (
        WHERE minutes = 0
    ) AS zero_minute_records,

    COUNT(*) FILTER (
        WHERE appearances < 0
           OR starts < 0
           OR minutes < 0
           OR goals < 0
           OR assists < 0
    ) AS negative_metric_records

FROM core.fact_player_season_stats;
""")

display(player_season_quality_df)

# %%

# PHASE 5.3.1 — PLAYER SEASON COVERAGE

player_season_coverage_df = read_sql("""
SELECT
    season,
    season_role,

    COUNT(*) AS player_records,

    COUNT(DISTINCT player_key_candidate)
        AS unique_players,

    SUM(appearances) AS total_appearances,
    SUM(starts) AS total_starts,
    SUM(minutes) AS total_minutes,
    SUM(goals) AS total_goals,
    SUM(assists) AS total_assists,

    COUNT(*) FILTER (
        WHERE appearances = 0
    ) AS zero_appearance_players,

    COUNT(*) FILTER (
        WHERE minutes IS NULL
    ) AS missing_minute_records

FROM core.fact_player_season_stats

GROUP BY season, season_role

ORDER BY season;
""")

display(player_season_coverage_df)

# %%

# PHASE 5.3.1 — ZERO APPEARANCE INVESTIGATION

zero_appearance_audit_df = read_sql("""
SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE appearances = 0
    ) AS zero_appearance_records,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND minutes IS NULL
    ) AS zero_apps_missing_minutes,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND goals IS NULL
    ) AS zero_apps_missing_goals,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND assists IS NULL
    ) AS zero_apps_missing_assists,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND goal_contributions IS NULL
    ) AS zero_apps_missing_contributions,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND minutes IS NULL
    ) AS played_missing_minutes,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND goals IS NULL
    ) AS played_missing_goals,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND assists IS NULL
    ) AS played_missing_assists,

    COUNT(*) FILTER (
        WHERE starts > appearances
    ) AS starts_exceed_appearances,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND starts > 0
    ) AS zero_apps_with_starts

FROM core.fact_player_season_stats;
""")

display(zero_appearance_audit_df)

# %%

# PHASE 5.3.1 — ZERO APPEARANCE PLAYER DETAILS

zero_appearance_details_df = read_sql("""
SELECT
    player_key_candidate,
    player_id,
    player_name,
    position,
    season,
    season_role,
    appearances,
    starts,
    minutes,
    goals,
    assists,
    goal_contributions,
    source_name,
    source_file

FROM core.fact_player_season_stats

WHERE appearances = 0

ORDER BY season, player_name;
""")

print("Zero-appearance records:",
      len(zero_appearance_details_df))

display(zero_appearance_details_df)

# %%

# PHASE 5.3.1 — PER-90 METRIC VALIDATION

player_per90_validation_df = read_sql("""
WITH active_players AS (
    SELECT *
    FROM core.fact_player_season_stats
    WHERE appearances > 0
),

calculated AS (
    SELECT
        *,

        minutes::numeric / 90 AS calculated_nineties,

        goals::numeric * 90 /
            NULLIF(minutes, 0) AS calculated_goals_per90,

        assists::numeric * 90 /
            NULLIF(minutes, 0) AS calculated_assists_per90,

        goal_contributions::numeric * 90 /
            NULLIF(minutes, 0) AS calculated_contributions_per90,

        non_penalty_goals::numeric * 90 /
            NULLIF(minutes, 0) AS calculated_non_penalty_goals_per90,

        (goal_contributions - penalties_scored)::numeric * 90 /
            NULLIF(minutes, 0)
            AS calculated_non_penalty_contributions_per90

    FROM active_players
)

SELECT
    COUNT(*) AS active_player_records,

    COUNT(*) FILTER (
        WHERE nineties IS NULL
    ) AS missing_nineties,

    COUNT(*) FILTER (
        WHERE goals_per90 IS NULL
    ) AS missing_goals_per90,

    COUNT(*) FILTER (
        WHERE assists_per90 IS NULL
    ) AS missing_assists_per90,

    COUNT(*) FILTER (
        WHERE goal_contributions_per90 IS NULL
    ) AS missing_contributions_per90,

    COUNT(*) FILTER (
        WHERE nineties IS NOT NULL
          AND ABS(nineties - calculated_nineties) > 0.01
    ) AS nineties_mismatches,

    COUNT(*) FILTER (
        WHERE goals_per90 IS NOT NULL
          AND ABS(goals_per90 - calculated_goals_per90) > 0.01
    ) AS goals_per90_mismatches,

    COUNT(*) FILTER (
        WHERE assists_per90 IS NOT NULL
          AND ABS(assists_per90 - calculated_assists_per90) > 0.01
    ) AS assists_per90_mismatches,

    COUNT(*) FILTER (
        WHERE goal_contributions_per90 IS NOT NULL
          AND ABS(
              goal_contributions_per90 -
              calculated_contributions_per90
          ) > 0.01
    ) AS contributions_per90_mismatches,

    COUNT(*) FILTER (
        WHERE goal_contributions IS DISTINCT FROM
              goals + assists
    ) AS contribution_total_mismatches,

    COUNT(*) FILTER (
        WHERE non_penalty_goals_per90 IS NOT NULL
          AND ABS(
              non_penalty_goals_per90 -
              calculated_non_penalty_goals_per90
          ) > 0.01
    ) AS non_penalty_goals_per90_mismatches,

    COUNT(*) FILTER (
        WHERE goal_contributions_minus_penalties_per90 IS NOT NULL
          AND ABS(
              goal_contributions_minus_penalties_per90 -
              calculated_non_penalty_contributions_per90
          ) > 0.01
    ) AS non_penalty_contributions_per90_mismatches

FROM calculated;
""")

display(player_per90_validation_df)

# %%

# PHASE 5.3.1 — PER-90 MISMATCH DIAGNOSTICS

player_per90_diagnostics_df = read_sql("""
WITH active AS (
    SELECT *
    FROM core.fact_player_season_stats
    WHERE appearances > 0
)

SELECT
    COUNT(*) AS active_records,

    COUNT(*) FILTER (
        WHERE ABS(nineties - minutes::numeric / 90) > 0.01
    ) AS nineties_mismatches,

    COUNT(*) FILTER (
        WHERE ABS(nineties - appearances) <= 0.01
    ) AS nineties_matches_appearances,

    COUNT(*) FILTER (
        WHERE ABS(nineties - starts) <= 0.01
    ) AS nineties_matches_starts,

    COUNT(*) FILTER (
        WHERE ABS(nineties - minutes::numeric / 90) <= 0.01
    ) AS nineties_matches_minutes,

    COUNT(*) FILTER (
        WHERE goal_contributions <> goals + assists
    ) AS contribution_mismatches,

    COUNT(*) FILTER (
        WHERE ABS(
            assists_per90 -
            assists::numeric * 90 / NULLIF(minutes, 0)
        ) > 0.01
    ) AS assists_per90_mismatches,

    COUNT(*) FILTER (
        WHERE ABS(
            goal_contributions_per90 -
            goal_contributions::numeric * 90 /
            NULLIF(minutes, 0)
        ) > 0.01
    ) AS contributions_per90_mismatches

FROM active;
""")

display(player_per90_diagnostics_df)

# %%

# PHASE 5.3.1 — MISMATCHED PLAYER RECORD DETAILS

player_per90_mismatch_details_df = read_sql("""
SELECT
    player_name,
    player_key_candidate,
    season,

    appearances,
    starts,
    minutes,

    nineties,
    ROUND(minutes::numeric / 90, 3)
        AS calculated_nineties,

    goals,
    assists,
    goal_contributions,
    goals + assists AS calculated_contributions,

    penalties_scored,

    goals_per90,
    ROUND(goals::numeric * 90 / NULLIF(minutes, 0), 3)
        AS calculated_goals_per90,

    assists_per90,
    ROUND(assists::numeric * 90 / NULLIF(minutes, 0), 3)
        AS calculated_assists_per90,

    goal_contributions_per90,
    ROUND(
        goal_contributions::numeric * 90 /
        NULLIF(minutes, 0), 3
    ) AS calculated_contributions_per90,

    source_name

FROM core.fact_player_season_stats

WHERE appearances > 0
  AND (
      ABS(nineties - minutes::numeric / 90) > 0.01

      OR ABS(
          assists_per90 -
          assists::numeric * 90 / NULLIF(minutes, 0)
      ) > 0.01

      OR ABS(
          goal_contributions_per90 -
          goal_contributions::numeric * 90 / NULLIF(minutes, 0)
      ) > 0.01

      OR goal_contributions <> goals + assists
  )

ORDER BY season, player_name

LIMIT 50;
""")

display(player_per90_mismatch_details_df)

# %%

# PHASE 5.3.1 — PRECISION-AWARE PER-90 VALIDATION

player_per90_corrected_df = read_sql("""
WITH active AS (
    SELECT *
    FROM core.fact_player_season_stats
    WHERE appearances > 0
)

SELECT
    COUNT(*) AS active_records,

    COUNT(*) FILTER (
        WHERE ROUND(nineties::numeric, 1)
              IS DISTINCT FROM
              ROUND(minutes::numeric / 90, 1)
    ) AS corrected_nineties_mismatches,

    COUNT(*) FILTER (
        WHERE ROUND(goals_per90::numeric, 2)
              IS DISTINCT FROM
              ROUND(goals::numeric * 90 / NULLIF(minutes, 0), 2)
    ) AS corrected_goals_per90_mismatches,

    COUNT(*) FILTER (
        WHERE ROUND(assists_per90::numeric, 2)
              IS DISTINCT FROM
              ROUND(assists::numeric * 90 / NULLIF(minutes, 0), 2)
    ) AS corrected_assists_per90_mismatches,

    COUNT(*) FILTER (
        WHERE ROUND(goal_contributions_per90::numeric, 2)
              IS DISTINCT FROM
              ROUND(
                  goal_contributions::numeric * 90 /
                  NULLIF(minutes, 0), 2
              )
    ) AS corrected_contributions_per90_mismatches,

    COUNT(*) FILTER (
        WHERE goal_contributions
              IS DISTINCT FROM goals + assists
    ) AS contribution_total_mismatches,

    COUNT(*) FILTER (
        WHERE ROUND(non_penalty_goals_per90::numeric, 2)
              IS DISTINCT FROM
              ROUND(
                  non_penalty_goals::numeric * 90 /
                  NULLIF(minutes, 0), 2
              )
    ) AS corrected_non_penalty_goals_mismatches,

    COUNT(*) FILTER (
        WHERE ROUND(
                  goal_contributions_minus_penalties_per90::numeric, 2
              )
              IS DISTINCT FROM
              ROUND(
                  (goal_contributions - penalties_scored)::numeric
                  * 90 / NULLIF(minutes, 0), 2
              )
    ) AS corrected_non_penalty_contributions_mismatches

FROM active;
""")

display(player_per90_corrected_df)

# %%

# PHASE 5.3.1 — REMAINING METRIC DISCREPANCIES

player_remaining_mismatches_df = read_sql("""
SELECT
    player_name,
    season,

    minutes,
    nineties,
    ROUND(minutes::numeric / 90, 1)
        AS expected_nineties,

    goals,
    assists,
    goal_contributions,
    goals + assists AS expected_contributions,

    assists_per90,
    ROUND(
        assists::numeric * 90 / NULLIF(minutes, 0), 2
    ) AS expected_assists_per90,

    goal_contributions_per90,
    ROUND(
        goal_contributions::numeric * 90 /
        NULLIF(minutes, 0), 2
    ) AS expected_contributions_per90,

    source_name,
    source_file

FROM core.fact_player_season_stats

WHERE appearances > 0

AND (
    ROUND(nineties::numeric, 1)
        IS DISTINCT FROM ROUND(minutes::numeric / 90, 1)

    OR ROUND(assists_per90::numeric, 2)
        IS DISTINCT FROM
        ROUND(assists::numeric * 90 / NULLIF(minutes, 0), 2)

    OR ROUND(goal_contributions_per90::numeric, 2)
        IS DISTINCT FROM
        ROUND(
            goal_contributions::numeric * 90 /
            NULLIF(minutes, 0), 2
        )

    OR goal_contributions IS DISTINCT FROM goals + assists
)

ORDER BY season, player_name;
""")

display(player_remaining_mismatches_df)

print(
    "Remaining discrepancy records:",
    len(player_remaining_mismatches_df)
)

# %%

# PHASE 5.3.1 — 2017-18 SOURCE DISCREPANCY INVESTIGATION

player_2017_18_audit_df = read_sql("""
SELECT
    player_name,
    player_key_candidate,
    season,

    appearances,
    starts,
    minutes,

    goals,
    assists,
    goal_contributions,
    goals + assists AS expected_contributions,

    penalties_scored,
    non_penalty_goals,

    assists_per90,
    ROUND(
        assists::numeric * 90 / NULLIF(minutes, 0), 2
    ) AS expected_assists_per90,

    goal_contributions_per90,
    ROUND(
        goal_contributions::numeric * 90 /
        NULLIF(minutes, 0), 2
    ) AS expected_contributions_per90,

    goal_contributions_minus_penalties_per90,
    ROUND(
        (goal_contributions - penalties_scored)::numeric
        * 90 / NULLIF(minutes, 0), 2
    ) AS expected_non_penalty_contributions_per90,

    source_name,
    source_file

FROM core.fact_player_season_stats

WHERE season = '2017-18'
  AND appearances > 0

ORDER BY player_name;
""")

display(player_2017_18_audit_df)

print("2017-18 active player records:",
      len(player_2017_18_audit_df))

# %%

# PHASE 5.3.1 — SUMMARY VIEW DEFINITION

player_view_definition_df = read_sql("""
SELECT
    pg_get_viewdef(
        'core.v_player_season_summary'::regclass,
        true
    ) AS view_definition;
""")

display(player_view_definition_df)

# %%

# PHASE 5.3.1 — COMPLETE SUMMARY VIEW DEFINITION

player_view_sql_df = read_sql("""
SELECT pg_get_viewdef(
    'core.v_player_season_summary'::regclass,
    true
) AS view_definition;
""")

print(player_view_sql_df.iloc[0]["view_definition"])

# %%

# PHASE 5.3.1 — FACT VS SUMMARY VIEW RECONCILIATION

player_fact_view_check_df = read_sql("""
SELECT
    p.player_key_candidate,
    p.player_name,
    p.season,

    p.goals AS fact_goals,
    v.goals AS view_goals,

    p.assists AS fact_assists,
    v.assists AS view_assists,

    p.goal_contributions AS fact_contributions,
    v.goal_contributions AS view_contributions,

    p.goals + p.assists AS calculated_contributions

FROM core.fact_player_season_stats p

JOIN core.v_player_season_summary v
    ON p.player_key_candidate = v.player_key_candidate
   AND p.season = v.season

WHERE p.season = '2017-18'
  AND (
      p.goal_contributions IS DISTINCT FROM p.goals + p.assists
      OR p.goal_contributions IS DISTINCT FROM v.goal_contributions
      OR p.goals IS DISTINCT FROM v.goals
      OR p.assists IS DISTINCT FROM v.assists
  )

ORDER BY p.player_name;
""")

display(player_fact_view_check_df)

# %%

# PHASE 5.3.1 — SOURCE PROVENANCE SCHEMA

player_source_schema_df = read_sql("""
SELECT
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_schema = 'core'
  AND table_name = 'fact_player_season_stats'
ORDER BY ordinal_position;
""")

display(player_source_schema_df)

# %%

# PHASE 5.3.1 — 2017-18 SOURCE PROVENANCE

player_source_provenance_df = read_sql("""
SELECT
    player_name,
    season,
    goals,
    assists,
    goal_contributions,
    assists_per90,
    goal_contributions_per90,
    source_name,
    source_file

FROM core.fact_player_season_stats

WHERE season = '2017-18'
  AND (
      goal_contributions IS DISTINCT FROM goals + assists
      OR ROUND(assists_per90::numeric, 2)
         IS DISTINCT FROM
         ROUND(assists::numeric * 90 / NULLIF(minutes, 0), 2)
      OR ROUND(goal_contributions_per90::numeric, 2)
         IS DISTINCT FROM
         ROUND(goal_contributions::numeric * 90 / NULLIF(minutes, 0), 2)
  )

ORDER BY player_name;
""")

display(player_source_provenance_df)

# %%

# PHASE 5.3.1 — ORIGINAL SOURCE ROW TRACE

player_source_row_trace_df = read_sql("""
SELECT
    player_name,
    player_key_candidate,
    season,

    source_name,
    source_file,
    source_row,

    appearances,
    starts,
    minutes,
    nineties,

    goals,
    assists,
    goal_contributions,

    penalties_scored,
    non_penalty_goals,

    assists_per90,
    ROUND(
        assists::numeric * 90 /
        NULLIF(minutes, 0), 2
    ) AS recalculated_assists_per90,

    goal_contributions_per90,
    ROUND(
        goal_contributions::numeric * 90 /
        NULLIF(minutes, 0), 2
    ) AS recalculated_contributions_per90

FROM core.fact_player_season_stats

WHERE season = '2017-18'
  AND (
      goal_contributions IS DISTINCT FROM goals + assists

      OR ROUND(assists_per90::numeric, 2)
         IS DISTINCT FROM
         ROUND(assists::numeric * 90 / NULLIF(minutes, 0), 2)

      OR ROUND(goal_contributions_per90::numeric, 2)
         IS DISTINCT FROM
         ROUND(
             goal_contributions::numeric * 90 /
             NULLIF(minutes, 0), 2
         )
  )

ORDER BY source_row, player_name;
""")

display(player_source_row_trace_df)

print("Records traced:", len(player_source_row_trace_df))
print(
    "Unique source rows:",
    player_source_row_trace_df["source_row"].nunique()
)

# %%

# PHASE 5.3.1 — COMPETITION STATISTICS SCHEMA

player_competition_schema_df = read_sql("""
SELECT
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_schema = 'core'
  AND table_name = 'fact_player_competition_stats'
ORDER BY ordinal_position;
""")

display(player_competition_schema_df)

# %%

# PHASE 5.3.1 — 2017-18 COMPETITION-LEVEL PLAYER AUDIT

player_competition_detail_df = read_sql("""
SELECT
    player_name,
    player_key_candidate,
    season,

    competition,
    competition_edition,
    competition_scope,
    competition_edition_basis,

    appearances,
    starts,
    minutes,

    goals,
    assists,
    goal_contributions,

    penalties_scored,
    non_penalty_goals,

    assists_per90,
    goal_contributions_per90,

    data_status,
    source_schema,
    source_name,
    source_file,
    source_files

FROM core.fact_player_competition_stats

WHERE season = '2017-18'

AND player_key_candidate IN (
    'casemiro',
    'sergio-ramos',
    'marcelo',
    'cristiano-ronaldo',
    'toni-kroos',
    'dani-carvajal',
    'luka-modric',
    'karim-benzema',
    'marco-asensio',
    'isco',
    'lucas-vazquez',
    'gareth-bale',
    'mateo-kovacic',
    'theo-hernandez'
)

ORDER BY player_name, competition, competition_edition;
""")

display(player_competition_detail_df)

print("Competition records:",
      len(player_competition_detail_df))

# %%

# PHASE 5.3.1 — FULL COMPETITION TABLE COVERAGE

competition_full_coverage_df = read_sql("""
SELECT
    season,
    competition,
    competition_edition,
    competition_scope,
    source_schema,
    data_status,

    COUNT(*) AS player_records,

    COUNT(DISTINCT player_key_candidate)
        AS unique_players,

    COUNT(*) FILTER (
        WHERE appearances = 0
    ) AS zero_appearance_records,

    SUM(appearances) AS total_appearances,
    SUM(minutes) AS total_minutes,
    SUM(goals) AS total_goals,
    SUM(assists) AS total_assists,
    SUM(goal_contributions) AS total_contributions

FROM core.fact_player_competition_stats

GROUP BY
    season,
    competition,
    competition_edition,
    competition_scope,
    source_schema,
    data_status

ORDER BY season, competition;
""")

display(competition_full_coverage_df)

# %%

# PHASE 5.3.1 — SEASON STATISTICS SOURCE SCOPE

player_season_scope_df = read_sql("""
SELECT
    season,
    season_role,
    competition_scope,
    source_name,
    source_file,

    COUNT(*) AS player_records,

    SUM(appearances) AS total_appearances,
    SUM(minutes) AS total_minutes,
    SUM(goals) AS total_goals,
    SUM(assists) AS total_assists,
    SUM(goal_contributions) AS total_contributions

FROM core.fact_player_season_stats

WHERE season = '2017-18'

GROUP BY
    season,
    season_role,
    competition_scope,
    source_name,
    source_file;
""")

display(player_season_scope_df)

# %%

# PHASE 5.3.1 — COPA DEL REY PLAYER PRESENCE CHECK

copa_player_presence_df = read_sql("""
WITH target_players(player_key_candidate) AS (
    VALUES
        ('casemiro'),
        ('sergio-ramos'),
        ('marcelo'),
        ('cristiano-ronaldo'),
        ('toni-kroos'),
        ('dani-carvajal'),
        ('luka-modric'),
        ('karim-benzema'),
        ('marco-asensio'),
        ('isco'),
        ('lucas-vazquez'),
        ('gareth-bale'),
        ('mateo-kovacic'),
        ('theo-hernandez')
)

SELECT
    d.display_name,
    t.player_key_candidate,

    c.competition,
    c.competition_edition,
    c.appearances,
    c.minutes,
    c.goals,
    c.assists,
    c.goal_contributions,
    c.data_status,

    CASE
        WHEN c.player_key_candidate IS NULL
            THEN 'NO COMPETITION RECORD'
        WHEN c.appearances = 0
            THEN 'ZERO APPEARANCES'
        ELSE 'ACTIVE COMPETITION RECORD'
    END AS presence_status

FROM target_players t

JOIN core.dim_player d
    ON t.player_key_candidate = d.player_key_candidate

LEFT JOIN core.fact_player_competition_stats c
    ON t.player_key_candidate = c.player_key_candidate
    AND c.season = '2017-18'
    AND c.competition = 'Copa del Rey'

ORDER BY d.display_name;
""")

display(copa_player_presence_df)

# %%

# PHASE 5.3.1 — 2017-18 COMPETITION COVERAGE

player_competition_coverage_df = read_sql("""
SELECT
    competition,
    competition_edition,
    competition_scope,
    competition_edition_basis,
    source_schema,
    data_status,

    COUNT(*) AS player_records,

    COUNT(DISTINCT player_key_candidate)
        AS unique_players,

    SUM(appearances) AS total_appearances,
    SUM(minutes) AS total_minutes,
    SUM(goals) AS total_goals,
    SUM(assists) AS total_assists,
    SUM(goal_contributions) AS total_contributions

FROM core.fact_player_competition_stats

WHERE season = '2017-18'

GROUP BY
    competition,
    competition_edition,
    competition_scope,
    competition_edition_basis,
    source_schema,
    data_status

ORDER BY competition, competition_edition;
""")

display(player_competition_coverage_df)

# %%

# PHASE 5.3.1 — ALL-SEASON GOAL CONTRIBUTION VALIDATION

player_contribution_all_seasons_df = read_sql("""
SELECT
    season,

    COUNT(*) AS active_player_records,

    COUNT(*) FILTER (
        WHERE goal_contributions
              IS DISTINCT FROM goals + assists
    ) AS contribution_mismatch_records,

    SUM(goals) AS total_goals,

    SUM(assists) AS total_assists,

    SUM(goals + assists) AS expected_contributions,

    SUM(goal_contributions) AS stored_contributions,

    SUM(goals + assists)
        - SUM(goal_contributions)
        AS contribution_difference

FROM core.fact_player_season_stats

WHERE appearances > 0

GROUP BY season

ORDER BY season;
""")

display(player_contribution_all_seasons_df)

# %%

# PHASE 5.3.1 — SEASON VS COPA DEL REY PLAYER RECONCILIATION

player_copa_reconciliation_df = read_sql("""
SELECT
    p.player_name,
    p.player_key_candidate,

    p.appearances AS season_appearances,
    c.appearances AS copa_appearances,

    p.minutes AS season_minutes,
    c.minutes AS copa_minutes,

    p.goals AS season_goals,
    c.goals AS copa_goals,

    p.assists AS season_assists,
    c.assists AS copa_assists,

    p.goal_contributions AS season_contributions,
    c.goal_contributions AS copa_contributions,

    CASE
        WHEN c.player_key_candidate IS NULL
            THEN 'NO COMPETITION ROW'
        WHEN c.appearances = 0
            THEN 'ZERO APPEARANCES'
        ELSE 'ACTIVE COMPETITION RECORD'
    END AS competition_status

FROM core.fact_player_season_stats p

LEFT JOIN core.fact_player_competition_stats c
    ON p.player_key_candidate = c.player_key_candidate
    AND p.season = c.season
    AND c.competition = 'Copa del Rey'

WHERE p.season = '2017-18'

ORDER BY p.player_name;
""")

display(player_copa_reconciliation_df)

# %%

# PHASE 5.3.1 — PER-90 DENOMINATOR INVESTIGATION

player_per90_definition_df = read_sql("""
WITH active AS (
    SELECT *
    FROM core.fact_player_season_stats
    WHERE appearances > 0
)

SELECT
    season,
    COUNT(*) AS active_records,

    COUNT(*) FILTER (
        WHERE ROUND(assists_per90, 2)
          IS NOT DISTINCT FROM
          ROUND(
              assists::numeric * 90 / NULLIF(minutes, 0),
              2
          )
    ) AS assists_match_minutes,

    COUNT(*) FILTER (
        WHERE ROUND(assists_per90, 2)
          IS NOT DISTINCT FROM
          ROUND(
              assists::numeric / NULLIF(nineties, 0),
              2
          )
    ) AS assists_match_nineties,

    COUNT(*) FILTER (
        WHERE ROUND(goal_contributions_per90, 2)
          IS NOT DISTINCT FROM
          ROUND(
              goal_contributions::numeric * 90 /
              NULLIF(minutes, 0),
              2
          )
    ) AS contributions_match_minutes,

    COUNT(*) FILTER (
        WHERE ROUND(goal_contributions_per90, 2)
          IS NOT DISTINCT FROM
          ROUND(
              goal_contributions::numeric /
              NULLIF(nineties, 0),
              2
          )
    ) AS contributions_match_nineties,

    COUNT(*) FILTER (
        WHERE ROUND(goal_contributions_per90, 2)
          IS NOT DISTINCT FROM
          ROUND(
              (goals + assists)::numeric /
              NULLIF(nineties, 0),
              2
          )
    ) AS contributions_match_goals_plus_assists

FROM active

GROUP BY season

ORDER BY season;
""")

display(player_per90_definition_df)

# %%

# PHASE 5.3.1 — 2017-18 PER-90 DISCREPANCY INVESTIGATION

player_per90_mismatch_detail_df = read_sql("""
WITH audited AS (
    SELECT
        player_name,
        player_key_candidate,
        season,

        appearances,
        minutes,
        nineties,

        goals,
        assists,
        goal_contributions,

        assists_per90,
        goal_contributions_per90,

        ROUND(
            assists::numeric * 90 /
            NULLIF(minutes, 0), 2
        ) AS expected_assists_per90,

        ROUND(
            assists::numeric /
            NULLIF(nineties, 0), 2
        ) AS nineties_assists_per90,

        ROUND(
            goal_contributions::numeric * 90 /
            NULLIF(minutes, 0), 2
        ) AS expected_contributions_per90,

        ROUND(
            (goals + assists)::numeric * 90 /
            NULLIF(minutes, 0), 2
        ) AS goals_plus_assists_per90,

        source_name,
        source_file,
        source_row

    FROM core.fact_player_season_stats

    WHERE season = '2017-18'
      AND appearances > 0
)

SELECT
    *,

    ROUND(assists_per90, 2)
        IS DISTINCT FROM expected_assists_per90
        AS assists_per90_mismatch,

    ROUND(goal_contributions_per90, 2)
        IS DISTINCT FROM expected_contributions_per90
        AS contributions_per90_mismatch,

    ROUND(goal_contributions_per90, 2)
        IS DISTINCT FROM goals_plus_assists_per90
        AS goals_plus_assists_per90_mismatch

FROM audited

WHERE
    ROUND(assists_per90, 2)
        IS DISTINCT FROM expected_assists_per90

    OR ROUND(goal_contributions_per90, 2)
        IS DISTINCT FROM expected_contributions_per90

    OR ROUND(goal_contributions_per90, 2)
        IS DISTINCT FROM goals_plus_assists_per90

ORDER BY player_name;
""")

display(player_per90_mismatch_detail_df)

print(
    "Remaining discrepancy records:",
    len(player_per90_mismatch_detail_df)
)

print(
    "Unique players:",
    player_per90_mismatch_detail_df[
        "player_key_candidate"
    ].nunique()
)

# %%

# PHASE 5.3.1 — ORIGINAL PLAYER SOURCE TABLE DISCOVERY

player_raw_tables_df = read_sql("""
SELECT
    c.table_schema,
    c.table_name,

    STRING_AGG(
        c.column_name,
        ', ' ORDER BY c.ordinal_position
    ) FILTER (
        WHERE c.column_name ~*
        '(player|season|source|row|goal|assist|minute|90)'
    ) AS relevant_columns

FROM information_schema.columns c

WHERE c.table_schema NOT IN (
    'information_schema',
    'pg_catalog'
)

AND (
    c.table_name ILIKE '%player%'
    OR c.table_name ILIKE '%sportsref%'
    OR c.table_name ILIKE '%fbref%'
    OR c.table_name ILIKE '%staging%'
    OR c.table_name ILIKE '%raw%'
    OR c.table_name ILIKE '%source%'
)

GROUP BY
    c.table_schema,
    c.table_name

ORDER BY
    c.table_schema,
    c.table_name;
""")

display(player_raw_tables_df)

print("Candidate source tables:",
      len(player_raw_tables_df))

# %%

# PHASE 5.3.1 — ORIGINAL SOURCE REFERENCE INVENTORY

player_source_reference_df = read_sql("""
SELECT
    source_name,
    source_file,
    COUNT(*) AS affected_records,
    COUNT(DISTINCT source_row) AS unique_source_rows,
    MIN(source_row) AS first_source_row,
    MAX(source_row) AS last_source_row

FROM core.fact_player_season_stats

WHERE season = '2017-18'

GROUP BY
    source_name,
    source_file

ORDER BY source_file;
""")

display(player_source_reference_df)

# %%

# PHASE 5.3.1 — RAW PLAYER SEASON TABLE SCHEMA

raw_player_season_schema_df = read_sql("""
SELECT
    ordinal_position,
    column_name,
    data_type,
    is_nullable

FROM information_schema.columns

WHERE table_schema = 'raw'
  AND table_name = 'real_madrid_player_season_stats'

ORDER BY ordinal_position;
""")

display(raw_player_season_schema_df)

print(
    "Raw table columns:",
    len(raw_player_season_schema_df)
)

# %%

# PHASE 5.3.1 — ORIGINAL RAW PLAYER SEASON RECORDS

raw_player_season_2017_df = read_sql("""
SELECT *

FROM raw.real_madrid_player_season_stats

WHERE season = '2017-18';
""")

display(raw_player_season_2017_df)

print(
    "Original raw records:",
    len(raw_player_season_2017_df)
)

# %%

# PHASE 5.3.1 — RAW TO FACT RECONCILIATION

# STEP A — RECORD-LEVEL RECONCILIATION

player_reconciliation_df = read_sql("""
SELECT
    (SELECT COUNT(*)
     FROM raw.real_madrid_player_season_stats
     WHERE season = '2017-18') AS raw_records,

    (SELECT COUNT(*)
     FROM core.fact_player_season_stats
     WHERE season = '2017-18') AS fact_records,

    (SELECT COUNT(*)
     FROM raw.real_madrid_player_season_stats r
     INNER JOIN core.fact_player_season_stats f
       ON r.player_key_candidate = f.player_key_candidate
      AND r.season = f.season
     WHERE r.season = '2017-18') AS matched_records,

    (SELECT COUNT(*)
     FROM raw.real_madrid_player_season_stats r
     LEFT JOIN core.fact_player_season_stats f
       ON r.player_key_candidate = f.player_key_candidate
      AND r.season = f.season
     WHERE r.season = '2017-18'
       AND f.player_key_candidate IS NULL)
       AS raw_without_fact,

    (SELECT COUNT(*)
     FROM core.fact_player_season_stats f
     LEFT JOIN raw.real_madrid_player_season_stats r
       ON r.player_key_candidate = f.player_key_candidate
      AND r.season = f.season
     WHERE f.season = '2017-18'
       AND r.player_key_candidate IS NULL)
       AS fact_without_raw
""")

display(player_reconciliation_df)


# STEP B — COMPARE ALL 29 COLUMNS

raw_fact_mismatches_df = read_sql("""
WITH raw_typed AS (
    SELECT
        player_id,
        player_key_candidate,
        player_name,
        nation,
        position,

        CASE WHEN BTRIM(age) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(age)::numeric END AS age,

        season,
        season_role,
        competition_scope,

        CASE WHEN BTRIM(appearances) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(appearances)::numeric END AS appearances,

        CASE WHEN BTRIM(starts) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(starts)::numeric END AS starts,

        CASE WHEN BTRIM(minutes) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(minutes)::numeric END AS minutes,

        CASE WHEN BTRIM(nineties) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(nineties)::numeric END AS nineties,

        CASE WHEN BTRIM(goals) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(goals)::numeric END AS goals,

        CASE WHEN BTRIM(assists) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(assists)::numeric END AS assists,

        CASE WHEN BTRIM(goal_contributions) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(goal_contributions)::numeric END AS goal_contributions,

        CASE WHEN BTRIM(non_penalty_goals) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(non_penalty_goals)::numeric END AS non_penalty_goals,

        CASE WHEN BTRIM(penalties_scored) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(penalties_scored)::numeric END AS penalties_scored,

        CASE WHEN BTRIM(penalties_attempted) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(penalties_attempted)::numeric END AS penalties_attempted,

        CASE WHEN BTRIM(yellow_cards) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(yellow_cards)::numeric END AS yellow_cards,

        CASE WHEN BTRIM(red_cards) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(red_cards)::numeric END AS red_cards,

        CASE WHEN BTRIM(goals_per90) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(goals_per90)::numeric END AS goals_per90,

        CASE WHEN BTRIM(assists_per90) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(assists_per90)::numeric END AS assists_per90,

        CASE WHEN BTRIM(goal_contributions_per90) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(goal_contributions_per90)::numeric END AS goal_contributions_per90,

        CASE WHEN BTRIM(non_penalty_goals_per90) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(non_penalty_goals_per90)::numeric END AS non_penalty_goals_per90,

        CASE WHEN BTRIM(goal_contributions_minus_penalties_per90) ~ '^-?[0-9]+(\\.[0-9]+)?$'
             THEN BTRIM(goal_contributions_minus_penalties_per90)::numeric END
             AS goal_contributions_minus_penalties_per90,

        source_name,
        source_file,

        CASE WHEN BTRIM(source_row) ~ '^-?[0-9]+$'
             THEN BTRIM(source_row)::numeric END AS source_row

    FROM raw.real_madrid_player_season_stats
    WHERE season = '2017-18'
)

SELECT
    COALESCE(r.player_key_candidate,
             f.player_key_candidate) AS player_key_candidate,

    COALESCE(r.player_name, f.player_name) AS player_name,

    v.field_name,
    v.raw_value,
    v.fact_value

FROM raw_typed r

FULL OUTER JOIN core.fact_player_season_stats f
    ON r.player_key_candidate = f.player_key_candidate
   AND r.season = f.season

CROSS JOIN LATERAL (
    VALUES
    ('player_id', r.player_id, f.player_id,
        r.player_id IS DISTINCT FROM f.player_id),
    ('player_name', r.player_name, f.player_name,
        r.player_name IS DISTINCT FROM f.player_name),
    ('nation', r.nation, f.nation,
        r.nation IS DISTINCT FROM f.nation),
    ('position', r.position, f.position,
        r.position IS DISTINCT FROM f.position),
    ('age', r.age::text, f.age::text,
        r.age IS DISTINCT FROM f.age),
    ('season_role', r.season_role, f.season_role,
        r.season_role IS DISTINCT FROM f.season_role),
    ('competition_scope', r.competition_scope, f.competition_scope,
        r.competition_scope IS DISTINCT FROM f.competition_scope),
    ('appearances', r.appearances::text, f.appearances::text,
        r.appearances IS DISTINCT FROM f.appearances),
    ('starts', r.starts::text, f.starts::text,
        r.starts IS DISTINCT FROM f.starts),
    ('minutes', r.minutes::text, f.minutes::text,
        r.minutes IS DISTINCT FROM f.minutes),
    ('nineties', r.nineties::text, f.nineties::text,
        r.nineties IS DISTINCT FROM f.nineties),
    ('goals', r.goals::text, f.goals::text,
        r.goals IS DISTINCT FROM f.goals),
    ('assists', r.assists::text, f.assists::text,
        r.assists IS DISTINCT FROM f.assists),
    ('goal_contributions', r.goal_contributions::text,
        f.goal_contributions::text,
        r.goal_contributions IS DISTINCT FROM f.goal_contributions),
    ('non_penalty_goals', r.non_penalty_goals::text,
        f.non_penalty_goals::text,
        r.non_penalty_goals IS DISTINCT FROM f.non_penalty_goals),
    ('penalties_scored', r.penalties_scored::text,
        f.penalties_scored::text,
        r.penalties_scored IS DISTINCT FROM f.penalties_scored),
    ('penalties_attempted', r.penalties_attempted::text,
        f.penalties_attempted::text,
        r.penalties_attempted IS DISTINCT FROM f.penalties_attempted),
    ('yellow_cards', r.yellow_cards::text, f.yellow_cards::text,
        r.yellow_cards IS DISTINCT FROM f.yellow_cards),
    ('red_cards', r.red_cards::text, f.red_cards::text,
        r.red_cards IS DISTINCT FROM f.red_cards),
    ('goals_per90', r.goals_per90::text, f.goals_per90::text,
        r.goals_per90 IS DISTINCT FROM f.goals_per90),
    ('assists_per90', r.assists_per90::text, f.assists_per90::text,
        r.assists_per90 IS DISTINCT FROM f.assists_per90),
    ('goal_contributions_per90',
        r.goal_contributions_per90::text,
        f.goal_contributions_per90::text,
        r.goal_contributions_per90 IS DISTINCT FROM f.goal_contributions_per90),
    ('non_penalty_goals_per90',
        r.non_penalty_goals_per90::text,
        f.non_penalty_goals_per90::text,
        r.non_penalty_goals_per90 IS DISTINCT FROM f.non_penalty_goals_per90),
    ('goal_contributions_minus_penalties_per90',
        r.goal_contributions_minus_penalties_per90::text,
        f.goal_contributions_minus_penalties_per90::text,
        r.goal_contributions_minus_penalties_per90
            IS DISTINCT FROM f.goal_contributions_minus_penalties_per90),
    ('source_name', r.source_name, f.source_name,
        r.source_name IS DISTINCT FROM f.source_name),
    ('source_file', r.source_file, f.source_file,
        r.source_file IS DISTINCT FROM f.source_file),
    ('source_row', r.source_row::text, f.source_row::text,
        r.source_row IS DISTINCT FROM f.source_row)
) AS v(field_name, raw_value, fact_value, is_mismatch)

WHERE r.player_key_candidate IS NOT NULL
  AND f.player_key_candidate IS NOT NULL
  AND v.is_mismatch

ORDER BY player_name, field_name;
""")

display(raw_fact_mismatches_df)

print(
    "Raw-to-fact field discrepancies:",
    len(raw_fact_mismatches_df)
)

# %%

# PHASE 5.3.2 — RAW DATA QUALITY VALIDATION

raw_quality_df = read_sql("""
WITH raw AS (
    SELECT *
    FROM raw.real_madrid_player_season_stats
    WHERE season = '2017-18'
),
numeric_values AS (
    SELECT
        v.field_name,
        v.field_value
    FROM raw
    CROSS JOIN LATERAL (
        VALUES
        ('age', age),
        ('appearances', appearances),
        ('starts', starts),
        ('minutes', minutes),
        ('nineties', nineties),
        ('goals', goals),
        ('assists', assists),
        ('goal_contributions', goal_contributions),
        ('non_penalty_goals', non_penalty_goals),
        ('penalties_scored', penalties_scored),
        ('penalties_attempted', penalties_attempted),
        ('yellow_cards', yellow_cards),
        ('red_cards', red_cards),
        ('goals_per90', goals_per90),
        ('assists_per90', assists_per90),
        ('goal_contributions_per90', goal_contributions_per90),
        ('non_penalty_goals_per90', non_penalty_goals_per90),
        ('goal_contributions_minus_penalties_per90',
         goal_contributions_minus_penalties_per90),
        ('source_row', source_row)
    ) AS v(field_name, field_value)
)
SELECT
    (SELECT COUNT(*) FROM raw) AS total_records,

    COUNT(*) FILTER (
        WHERE player_key_candidate IS NULL
           OR BTRIM(player_key_candidate) = ''
    ) AS missing_player_keys,

    COUNT(*) FILTER (
        WHERE player_name IS NULL
           OR BTRIM(player_name) = ''
    ) AS missing_player_names,

    COUNT(*) FILTER (
        WHERE season IS NULL
           OR BTRIM(season) = ''
    ) AS missing_seasons,

    (SELECT COUNT(*)
     FROM (
         SELECT player_key_candidate, season
         FROM raw
         GROUP BY player_key_candidate, season
         HAVING COUNT(*) > 1
     ) d) AS duplicate_player_season_groups,

    (SELECT COUNT(*)
     FROM (
         SELECT source_row
         FROM raw
         WHERE source_row IS NOT NULL
         GROUP BY source_row
         HAVING COUNT(*) > 1
     ) d) AS duplicate_source_row_groups,

    (SELECT COUNT(*)
     FROM numeric_values
     WHERE field_value IS NOT NULL
       AND BTRIM(field_value) <> ''
       AND BTRIM(field_value) !~
           '^-?[0-9]+(\\.[0-9]+)?$'
    ) AS invalid_numeric_values

FROM raw;
""")

display(raw_quality_df)

# %%

# PHASE 5.3.3 — FULL PLAYER-SEASON RAW VALIDATION

player_global_raw_validation_df = read_sql("""
WITH raw AS (
    SELECT *
    FROM raw.real_madrid_player_season_stats
),

fact AS (
    SELECT *
    FROM core.fact_player_season_stats
)

SELECT
    (SELECT COUNT(*) FROM raw)
        AS raw_records,

    (SELECT COUNT(*) FROM fact)
        AS fact_records,

    (SELECT COUNT(*)
     FROM raw r
     INNER JOIN fact f
       ON r.player_key_candidate = f.player_key_candidate
      AND r.season = f.season)
        AS matched_records,

    (SELECT COUNT(*)
     FROM raw r
     LEFT JOIN fact f
       ON r.player_key_candidate = f.player_key_candidate
      AND r.season = f.season
     WHERE f.player_key_candidate IS NULL)
        AS raw_without_fact,

    (SELECT COUNT(*)
     FROM fact f
     LEFT JOIN raw r
       ON r.player_key_candidate = f.player_key_candidate
      AND r.season = f.season
     WHERE r.player_key_candidate IS NULL)
        AS fact_without_raw,

    (SELECT COUNT(*)
     FROM (
         SELECT player_key_candidate, season
         FROM raw
         GROUP BY player_key_candidate, season
         HAVING COUNT(*) > 1
     ) d)
        AS duplicate_raw_player_season_groups,

    (SELECT COUNT(*)
     FROM (
         SELECT player_key_candidate, season
         FROM fact
         GROUP BY player_key_candidate, season
         HAVING COUNT(*) > 1
     ) d)
        AS duplicate_fact_player_season_groups,

    (SELECT COUNT(*)
     FROM raw
     WHERE player_key_candidate IS NULL
        OR BTRIM(player_key_candidate) = '')
        AS missing_player_keys,

    (SELECT COUNT(*)
     FROM raw
     WHERE player_name IS NULL
        OR BTRIM(player_name) = '')
        AS missing_player_names,

    (SELECT COUNT(*)
     FROM raw
     WHERE season IS NULL
        OR BTRIM(season) = '')
        AS missing_seasons

""")

display(player_global_raw_validation_df)

# %%

# PHASE 5.3.4 — GLOBAL RAW NUMERIC INTEGRITY

global_numeric_quality_df = read_sql("""
WITH raw AS (
    SELECT *
    FROM raw.real_madrid_player_season_stats
),

numeric_values AS (
    SELECT
        r.player_name,
        r.season,
        v.field_name,
        v.field_value

    FROM raw r

    CROSS JOIN LATERAL (
        VALUES
        ('age', r.age),
        ('appearances', r.appearances),
        ('starts', r.starts),
        ('minutes', r.minutes),
        ('nineties', r.nineties),
        ('goals', r.goals),
        ('assists', r.assists),
        ('goal_contributions', r.goal_contributions),
        ('non_penalty_goals', r.non_penalty_goals),
        ('penalties_scored', r.penalties_scored),
        ('penalties_attempted', r.penalties_attempted),
        ('yellow_cards', r.yellow_cards),
        ('red_cards', r.red_cards),
        ('goals_per90', r.goals_per90),
        ('assists_per90', r.assists_per90),
        ('goal_contributions_per90',
         r.goal_contributions_per90),
        ('non_penalty_goals_per90',
         r.non_penalty_goals_per90),
        ('goal_contributions_minus_penalties_per90',
         r.goal_contributions_minus_penalties_per90),
        ('source_row', r.source_row)
    ) AS v(field_name, field_value)
)

SELECT
    field_name,

    COUNT(*) AS total_values,

    COUNT(*) FILTER (
        WHERE field_value IS NULL
           OR BTRIM(field_value) = ''
    ) AS missing_values,

    COUNT(*) FILTER (
        WHERE field_value IS NOT NULL
          AND BTRIM(field_value) <> ''
          AND BTRIM(field_value) !~
              '^-?[0-9]+(\\.[0-9]+)?$'
    ) AS invalid_numeric_values,

    COUNT(*) FILTER (
        WHERE BTRIM(field_value) ~
              '^-?[0-9]+(\\.[0-9]+)?$'
          AND BTRIM(field_value)::numeric < 0
    ) AS negative_values

FROM numeric_values

GROUP BY field_name

ORDER BY field_name;
""")

display(global_numeric_quality_df)

print(
    "Numeric fields inspected:",
    len(global_numeric_quality_df)
)

print(
    "Total invalid numeric values:",
    global_numeric_quality_df[
        "invalid_numeric_values"
    ].sum()
)

# %%

# PHASE 5.3.5 — ZERO APPEARANCE / MISSING METRIC VALIDATION

missing_metric_validation_df = read_sql("""
WITH raw AS (
    SELECT
        player_name,
        season,
        CASE
            WHEN BTRIM(appearances) ~ '^[0-9]+$'
            THEN BTRIM(appearances)::integer
        END AS appearances,

        minutes,
        nineties,
        goals,
        assists,
        goal_contributions,
        non_penalty_goals,
        penalties_scored,
        penalties_attempted,
        yellow_cards,
        red_cards,
        goals_per90,
        assists_per90,
        goal_contributions_per90,
        non_penalty_goals_per90,
        goal_contributions_minus_penalties_per90

    FROM raw.real_madrid_player_season_stats
),

metrics AS (
    SELECT
        player_name,
        season,
        appearances,
        v.field_name,
        v.field_value

    FROM raw

    CROSS JOIN LATERAL (
        VALUES
        ('minutes', minutes),
        ('nineties', nineties),
        ('goals', goals),
        ('assists', assists),
        ('goal_contributions', goal_contributions),
        ('non_penalty_goals', non_penalty_goals),
        ('penalties_scored', penalties_scored),
        ('penalties_attempted', penalties_attempted),
        ('yellow_cards', yellow_cards),
        ('red_cards', red_cards),
        ('goals_per90', goals_per90),
        ('assists_per90', assists_per90),
        ('goal_contributions_per90',
            goal_contributions_per90),
        ('non_penalty_goals_per90',
            non_penalty_goals_per90),
        ('goal_contributions_minus_penalties_per90',
            goal_contributions_minus_penalties_per90)
    ) AS v(field_name, field_value)
)

SELECT
    field_name,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND NULLIF(BTRIM(field_value), '') IS NULL
    ) AS missing_zero_appearance,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND NULLIF(BTRIM(field_value), '') IS NULL
    ) AS missing_active_players,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND NULLIF(BTRIM(field_value), '') IS NOT NULL
    ) AS populated_zero_appearance,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND NULLIF(BTRIM(field_value), '') IS NOT NULL
    ) AS populated_active_players

FROM metrics

GROUP BY field_name

ORDER BY field_name;
""")

display(missing_metric_validation_df)

# %%

# PHASE 5.3.6 — GLOBAL PLAYER STAT LOGICAL VALIDATION

player_logical_validation_df = read_sql("""
WITH typed AS (
    SELECT
        player_name,
        season,

        NULLIF(BTRIM(appearances), '')::numeric AS appearances,
        NULLIF(BTRIM(starts), '')::numeric AS starts,
        NULLIF(BTRIM(minutes), '')::numeric AS minutes,
        NULLIF(BTRIM(nineties), '')::numeric AS nineties,

        NULLIF(BTRIM(goals), '')::numeric AS goals,
        NULLIF(BTRIM(assists), '')::numeric AS assists,

        NULLIF(BTRIM(goal_contributions), '')::numeric
            AS goal_contributions,

        NULLIF(BTRIM(non_penalty_goals), '')::numeric
            AS non_penalty_goals,

        NULLIF(BTRIM(penalties_scored), '')::numeric
            AS penalties_scored,

        NULLIF(BTRIM(goals_per90), '')::numeric
            AS goals_per90,

        NULLIF(BTRIM(assists_per90), '')::numeric
            AS assists_per90,

        NULLIF(BTRIM(goal_contributions_per90), '')::numeric
            AS goal_contributions_per90

    FROM raw.real_madrid_player_season_stats
),

audited AS (
    SELECT
        *,

        ROUND(minutes / 90, 1) AS expected_nineties,

        ROUND(goals * 90 / NULLIF(minutes, 0), 2)
            AS expected_goals_per90,

        ROUND(assists * 90 / NULLIF(minutes, 0), 2)
            AS expected_assists_per90,

        ROUND(
            goal_contributions * 90 / NULLIF(minutes, 0),
            2
        ) AS expected_contributions_per90

    FROM typed
)

SELECT
    season,

    COUNT(*) FILTER (
        WHERE appearances > 0
    ) AS active_records,

    COUNT(*) FILTER (
        WHERE appearances = 0
    ) AS zero_appearance_records,

    COUNT(*) FILTER (
        WHERE starts > appearances
    ) AS starts_exceed_appearances,

    COUNT(*) FILTER (
        WHERE appearances = 0
          AND starts <> 0
    ) AS zero_appearance_with_starts,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND nineties IS DISTINCT FROM expected_nineties
    ) AS nineties_mismatches,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND goals IS DISTINCT FROM
              non_penalty_goals + penalties_scored
    ) AS goal_composition_mismatches,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND goal_contributions IS DISTINCT FROM
              goals + assists
    ) AS contribution_mismatches,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND ROUND(goals_per90, 2)
              IS DISTINCT FROM expected_goals_per90
    ) AS goals_per90_mismatches,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND ROUND(assists_per90, 2)
              IS DISTINCT FROM expected_assists_per90
    ) AS assists_per90_mismatches,

    COUNT(*) FILTER (
        WHERE appearances > 0
          AND ROUND(goal_contributions_per90, 2)
              IS DISTINCT FROM expected_contributions_per90
    ) AS contributions_per90_mismatches

FROM audited

GROUP BY season

ORDER BY season;
""")

display(player_logical_validation_df)

# %%

# PHASE 5.3.7 — PLAYER STATISTICAL EXCEPTION REGISTER

player_exception_register_df = read_sql("""
WITH player_data AS (
    SELECT
        player_name,
        player_key_candidate,
        season,
        source_row,

        appearances::numeric AS appearances,
        minutes::numeric AS minutes,
        nineties::numeric AS nineties,

        goals::numeric AS goals,
        assists::numeric AS assists,
        goal_contributions::numeric AS goal_contributions,

        assists_per90::numeric AS assists_per90,
        goal_contributions_per90::numeric
            AS goal_contributions_per90,

        source_name,
        source_file

    FROM raw.real_madrid_player_season_stats

    WHERE season = '2017-18'
      AND appearances::numeric > 0
),

calculated AS (
    SELECT
        *,

        goals + assists AS expected_contributions,

        ROUND(
            assists * 90 / NULLIF(minutes, 0), 2
        ) AS expected_assists_per90,

        ROUND(
            goal_contributions * 90 /
            NULLIF(minutes, 0), 2
        ) AS expected_contributions_per90,

        ROUND(
            (goals + assists) * 90 /
            NULLIF(minutes, 0), 2
        ) AS expected_goals_plus_assists_per90

    FROM player_data
)

SELECT
    player_name,
    player_key_candidate,
    season,
    source_row,

    goals,
    assists,
    goal_contributions,
    expected_contributions,

    expected_contributions - goal_contributions
        AS contribution_difference,

    assists_per90,
    expected_assists_per90,

    goal_contributions_per90,
    expected_contributions_per90,
    expected_goals_plus_assists_per90,

    (
        goal_contributions
        IS DISTINCT FROM expected_contributions
    ) AS contribution_mismatch,

    (
        ROUND(assists_per90, 2)
        IS DISTINCT FROM expected_assists_per90
    ) AS assists_per90_mismatch,

    (
        ROUND(goal_contributions_per90, 2)
        IS DISTINCT FROM expected_contributions_per90
    ) AS contributions_per90_mismatch,

    source_name,
    source_file

FROM calculated

WHERE
    goal_contributions
        IS DISTINCT FROM expected_contributions

    OR ROUND(assists_per90, 2)
        IS DISTINCT FROM expected_assists_per90

    OR ROUND(goal_contributions_per90, 2)
        IS DISTINCT FROM expected_contributions_per90

ORDER BY player_name;
""")

display(player_exception_register_df)

print("Exception records:",
      len(player_exception_register_df))

print("Unique affected players:",
      player_exception_register_df[
          "player_key_candidate"
      ].nunique())

print("Contribution mismatches:",
      player_exception_register_df[
          "contribution_mismatch"
      ].sum())

print("Assists per 90 mismatches:",
      player_exception_register_df[
          "assists_per90_mismatch"
      ].sum())

print("Contributions per 90 mismatches:",
      player_exception_register_df[
          "contributions_per90_mismatch"
      ].sum())

# %%

# PHASE 5.3.8 — PER-90 METHODOLOGY VERIFICATION

per90_methodology_df = read_sql("""
WITH p AS (
    SELECT
        player_name,
        season,

        minutes::numeric AS minutes,
        nineties::numeric AS nineties,

        goals::numeric AS goals,
        assists::numeric AS assists,

        goal_contributions::numeric
            AS goal_contributions,

        assists_per90::numeric
            AS source_assists_per90,

        goal_contributions_per90::numeric
            AS source_contributions_per90

    FROM raw.real_madrid_player_season_stats

    WHERE season = '2017-18'
      AND appearances::numeric > 0
),

calculated AS (
    SELECT
        *,

        ROUND(
            assists * 90 / NULLIF(minutes, 0), 2
        ) AS assists_by_minutes,

        ROUND(
            assists / NULLIF(nineties, 0), 2
        ) AS assists_by_nineties,

        ROUND(
            goal_contributions * 90 /
            NULLIF(minutes, 0), 2
        ) AS contributions_by_minutes,

        ROUND(
            goal_contributions /
            NULLIF(nineties, 0), 2
        ) AS contributions_by_nineties,

        ROUND(
            (goals + assists) * 90 /
            NULLIF(minutes, 0), 2
        ) AS goals_assists_by_minutes,

        ROUND(
            (goals + assists) /
            NULLIF(nineties, 0), 2
        ) AS goals_assists_by_nineties

    FROM p
)

SELECT
    COUNT(*) AS active_records,

    COUNT(*) FILTER (
        WHERE source_assists_per90 = assists_by_minutes
    ) AS assists_match_minutes,

    COUNT(*) FILTER (
        WHERE source_assists_per90 = assists_by_nineties
    ) AS assists_match_nineties,

    COUNT(*) FILTER (
        WHERE source_contributions_per90 =
              contributions_by_minutes
    ) AS contributions_match_stored_minutes,

    COUNT(*) FILTER (
        WHERE source_contributions_per90 =
              contributions_by_nineties
    ) AS contributions_match_stored_nineties,

    COUNT(*) FILTER (
        WHERE source_contributions_per90 =
              goals_assists_by_minutes
    ) AS contributions_match_goals_assists_minutes,

    COUNT(*) FILTER (
        WHERE source_contributions_per90 =
              goals_assists_by_nineties
    ) AS contributions_match_goals_assists_nineties

FROM calculated;
""")

display(per90_methodology_df)

# %%

# PHASE 5.3.9 — PLAYER-LEVEL PER-90 DIAGNOSIS
# CORRECTED VERSION — EXPLICIT NUMERIC CASTS

per90_player_diagnosis_df = read_sql("""
WITH p AS (
    SELECT
        player_name,
        player_key_candidate,
        source_row,

        NULLIF(BTRIM(minutes), '')::numeric AS minutes,
        NULLIF(BTRIM(nineties), '')::numeric AS nineties,
        NULLIF(BTRIM(goals), '')::numeric AS goals,
        NULLIF(BTRIM(assists), '')::numeric AS assists,

        NULLIF(BTRIM(goal_contributions), '')::numeric
            AS goal_contributions,

        NULLIF(BTRIM(assists_per90), '')::numeric
            AS source_assists_per90,

        NULLIF(BTRIM(goal_contributions_per90), '')::numeric
            AS source_contributions_per90

    FROM raw.real_madrid_player_season_stats

    WHERE season = '2017-18'
      AND NULLIF(BTRIM(appearances), '')::numeric > 0
),

calc AS (
    SELECT
        *,

        ROUND(assists * 90 / NULLIF(minutes, 0), 2)
            AS assists_minutes,

        ROUND(assists / NULLIF(nineties, 0), 2)
            AS assists_nineties,

        ROUND(
            goal_contributions * 90 / NULLIF(minutes, 0), 2
        ) AS stored_contributions_minutes,

        ROUND(
            goal_contributions / NULLIF(nineties, 0), 2
        ) AS stored_contributions_nineties,

        ROUND(
            (goals + assists) * 90 / NULLIF(minutes, 0), 2
        ) AS goals_assists_minutes,

        ROUND(
            (goals + assists) / NULLIF(nineties, 0), 2
        ) AS goals_assists_nineties

    FROM p
)

SELECT
    player_name,
    player_key_candidate,
    source_row,

    minutes,
    nineties,
    goals,
    assists,
    goal_contributions,

    source_assists_per90,
    assists_minutes,
    assists_nineties,

    source_contributions_per90,
    stored_contributions_minutes,
    stored_contributions_nineties,

    goals_assists_minutes,
    goals_assists_nineties,

    source_assists_per90 = assists_minutes
        AS assists_match_minutes,

    source_assists_per90 = assists_nineties
        AS assists_match_nineties,

    source_contributions_per90 =
        stored_contributions_minutes
        AS contributions_match_stored,

    source_contributions_per90 =
        goals_assists_minutes
        AS contributions_match_goals_assists

FROM calc

ORDER BY player_name;
""")

display(per90_player_diagnosis_df)

print("Players inspected:",
      len(per90_player_diagnosis_df))

print(
    "Assists matching minutes:",
    per90_player_diagnosis_df[
        "assists_match_minutes"
    ].sum()
)

print(
    "Contributions matching stored values:",
    per90_player_diagnosis_df[
        "contributions_match_stored"
    ].sum()
)

print(
    "Contributions matching goals + assists:",
    per90_player_diagnosis_df[
        "contributions_match_goals_assists"
    ].sum()
)

# %%

# PHASE 5.3.10 — SOURCE-LEVEL EXCEPTION RECONCILIATION

source_exception_reconciliation_df = read_sql("""
WITH p AS (
    SELECT
        player_name,
        player_key_candidate,
        season,
        source_row,
        source_name,
        source_file,

        minutes::numeric AS minutes,
        nineties::numeric AS nineties,
        goals::numeric AS goals,
        assists::numeric AS assists,
        goal_contributions::numeric AS goal_contributions,

        assists_per90::numeric AS source_assists_per90,
        goal_contributions_per90::numeric
            AS source_contributions_per90

    FROM raw.real_madrid_player_season_stats

    WHERE season = '2017-18'
      AND appearances::numeric > 0
),

calc AS (
    SELECT
        *,

        goals + assists AS expected_contributions,

        ROUND(assists * 90 / NULLIF(minutes, 0), 2)
            AS expected_assists_per90,

        ROUND(
            goal_contributions * 90 / NULLIF(minutes, 0), 2
        ) AS expected_stored_contributions_per90,

        ROUND(
            (goals + assists) * 90 / NULLIF(minutes, 0), 2
        ) AS expected_goals_assists_per90

    FROM p
)

SELECT
    player_name,
    player_key_candidate,
    source_row,
    source_file,

    goals,
    assists,
    goal_contributions,
    expected_contributions,

    source_assists_per90,
    expected_assists_per90,

    source_contributions_per90,
    expected_stored_contributions_per90,
    expected_goals_assists_per90,

    (
        goal_contributions <> expected_contributions
    ) AS contribution_total_mismatch,

    (
        source_assists_per90 <> expected_assists_per90
    ) AS assists_per90_mismatch,

    (
        source_contributions_per90 <>
        expected_stored_contributions_per90
    ) AS stored_contribution_rate_mismatch,

    (
        source_contributions_per90 <>
        expected_goals_assists_per90
    ) AS goals_assists_rate_mismatch

FROM calc

WHERE
    goal_contributions <> expected_contributions

    OR source_assists_per90 <> expected_assists_per90

    OR source_contributions_per90 <>
       expected_stored_contributions_per90

    OR source_contributions_per90 <>
       expected_goals_assists_per90

ORDER BY player_name;
""")

display(source_exception_reconciliation_df)

print("Exception records:",
      len(source_exception_reconciliation_df))

print("Unique affected players:",
      source_exception_reconciliation_df[
          "player_key_candidate"
      ].nunique())

# %%

# PHASE 5.3 — PLAYER ANALYTICS
## FINAL VALIDATION & CLOSEOUT

Status: COMPLETED WITH DOCUMENTED SOURCE EXCEPTIONS

### Validation results

- Player-season records: 386
- Unique players: 136
- Unique player-season combinations: 386
- Raw-to-fact reconciliation: PASS (386/386)
- Duplicate player-season records: 0
- Invalid numeric values: 0
- Missing player identities: 0
- Zero-appearance records: 63
- Active player records: 323

### Documented source exceptions — 2017-18

- Contribution-total mismatches: 3
- Assists-per-90 discrepancies: 12
- Goal-contributions-per-90 discrepancies: 13

Affected contribution-total records:
- Cristiano Ronaldo
- Karim Benzema
- Marco Asensio

Raw-to-fact reconciliation found zero field discrepancies.

These differences are retained as source-data exceptions. Original source values have not been overwritten or silently corrected.

### Analytical limitations

1. Player match-level statistics are unavailable.
2. Player identities remain provisional name-based candidates.
3. Competition-level player coverage is incomplete.
4. Per-90 differences may reflect source definitions, denominators or rounding.

### Final decision

All required structural and reconciliation checks have been completed.

Remaining source exceptions are documented and preserved.

No further corrective investigation is required for Phase 5.3.

FINAL STATUS: PASS WITH DOCUMENTED CAVEATS.

Approved to proceed to Phase 5.4 — Transfer Intelligence.
