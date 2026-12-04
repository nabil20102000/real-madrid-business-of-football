# Auto-exported from the corresponding Jupyter notebook.
# Source notebook: Notebooks/Real_Madrid_Phase_5_2_Sporting_Performance_Analytics_Expanded.ipynb
# Cell structure is preserved using Jupyter-style # %% markers.
# Notebook outputs are not executable source and are not included.

# %% [markdown]
# # Real Madrid — Phase 5.2 Sporting Performance Analytics
# ## Match outcomes, season trends, competitions, venue, team statistics and La Liga
#
# **Database:** `real_madrid_analytics` — Neon PostgreSQL 18.7  
# **Connection mode:** Read-only  
# **Source tables:** `core.fact_matches`, `core.fact_match_team_stats`, `core.fact_laliga_standings`
#
# ### Objectives
# 1. Establish match outcomes (wins, draws, losses).
# 2. Compare season-by-season goals scored, conceded and goal difference.
# 3. Compare performance by competition and competition edition.
# 4. Analyse home/away/neutral performance using the stored venue labels.
# 5. Profile possession and attendance only where detailed match logs are available.
# 6. Review penalty-shootout decisions separately from recorded score outcomes.
# 7. Compare match-derived La Liga records with the dedicated standings table.
# 8. Export reproducible CSV tables and charts.
#
# ### Interpretation rules
# - A match is eligible when `match_status` is `Played` (case-insensitive) and both Real Madrid score fields are present.
# - The 2015–16 `Baseline` season remains labelled and visible.
# - Score-based W/D/L uses `real_madrid_goals_for` and `real_madrid_goals_against`. Shootout decisions are reported separately.
# - No league-style points are calculated across all competitions.
# - Detailed team-stat analysis filters `match_log_available = TRUE` and reports actual non-null sample counts.
# - The deployed schema contains possession and attendance fields, but not shots, xG or other advanced event metrics.
# - This notebook is read-only: it does not create, update, truncate or delete database objects or records.

# %% [markdown]
# ## 1. Install dependencies

# %%
!pip -q install "sqlalchemy>=2.0,<3" "psycopg2-binary>=2.9" pandas matplotlib

# %% [markdown]
# ## 2. Connect to the correct Neon database (read-only)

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

# %% [markdown]
# ## 3. Helper function and schema verification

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

# %% [markdown]
# ## 4. Baseline counts, match status and key integrity

# %%
integrity_df = read_sql("""
    SELECT
        (SELECT COUNT(*) FROM core.fact_matches) AS fact_matches_rows,
        (SELECT COUNT(*) FROM core.fact_match_team_stats) AS team_stats_rows,
        (SELECT COUNT(DISTINCT match_id) FROM core.fact_matches) AS distinct_match_ids,
        (SELECT COUNT(DISTINCT match_id) FROM core.fact_match_team_stats) AS distinct_team_stats_match_ids,
        (SELECT COUNT(*) FROM core.fact_matches m
           FULL OUTER JOIN core.fact_match_team_stats t USING (match_id)
         WHERE m.match_id IS NULL OR t.match_id IS NULL) AS unmatched_match_ids
""")
display(integrity_df)

status_df = read_sql("""
    SELECT COALESCE(NULLIF(BTRIM(match_status), ''), '[NULL]') AS match_status,
           COUNT(*) AS match_records
    FROM core.fact_matches
    GROUP BY COALESCE(NULLIF(BTRIM(match_status), ''), '[NULL]')
    ORDER BY match_records DESC, match_status
""")
display(status_df)

score_reconciliation_df = read_sql("""
    SELECT
        COUNT(*) AS joined_match_rows,
        COUNT(*) FILTER (WHERE m.real_madrid_goals_for IS DISTINCT FROM t.goals_for) AS goals_for_mismatches,
        COUNT(*) FILTER (WHERE m.real_madrid_goals_against IS DISTINCT FROM t.goals_against) AS goals_against_mismatches,
        COUNT(*) FILTER (WHERE m.season IS DISTINCT FROM t.season) AS season_mismatches,
        COUNT(*) FILTER (WHERE m.competition IS DISTINCT FROM t.competition) AS competition_mismatches
    FROM core.fact_matches m
    JOIN core.fact_match_team_stats t USING (match_id)
""")
display(score_reconciliation_df)

# %% [markdown]
# ## 5. Build the eligible played-match analysis base

# %%
played_matches_df = read_sql("""
    SELECT
        match_id, season, season_role, match_date, competition,
        competition_edition, round, matchday, opponent, real_madrid_venue,
        real_madrid_goals_for AS goals_for,
        real_madrid_goals_against AS goals_against,
        (real_madrid_goals_for - real_madrid_goals_against) AS goal_difference,
        CASE
            WHEN real_madrid_goals_for > real_madrid_goals_against THEN 'Win'
            WHEN real_madrid_goals_for = real_madrid_goals_against THEN 'Draw'
            WHEN real_madrid_goals_for < real_madrid_goals_against THEN 'Loss'
        END AS score_outcome,
        penalty_shootout, penalty_winner, decision_note,
        extra_time_played, match_log_available, possession_pct, attendance,
        formation, opponent_formation, source_name, source_file, source_url
    FROM core.fact_matches
    WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
      AND real_madrid_goals_for IS NOT NULL
      AND real_madrid_goals_against IS NOT NULL
    ORDER BY match_date, season, competition
""")
print("Eligible played matches with both scores:", len(played_matches_df))
display(played_matches_df.head(10))

# %% [markdown]
# ## 6. Overall match outcome KPIs

# %%
overall_kpis_df = read_sql("""
    WITH eligible AS (
        SELECT real_madrid_goals_for AS gf,
               real_madrid_goals_against AS ga,
               CASE WHEN real_madrid_goals_for > real_madrid_goals_against THEN 'Win'
                    WHEN real_madrid_goals_for = real_madrid_goals_against THEN 'Draw'
                    ELSE 'Loss' END AS outcome
        FROM core.fact_matches
        WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
          AND real_madrid_goals_for IS NOT NULL
          AND real_madrid_goals_against IS NOT NULL
    )
    SELECT COUNT(*) AS eligible_played_matches,
           COUNT(*) FILTER (WHERE outcome = 'Win') AS wins,
           COUNT(*) FILTER (WHERE outcome = 'Draw') AS draws,
           COUNT(*) FILTER (WHERE outcome = 'Loss') AS losses,
           ROUND(100.0 * COUNT(*) FILTER (WHERE outcome = 'Win') / NULLIF(COUNT(*),0), 2) AS win_pct,
           SUM(gf) AS goals_for,
           SUM(ga) AS goals_against,
           SUM(gf-ga) AS goal_difference,
           ROUND(AVG(gf::NUMERIC), 3) AS goals_for_per_match,
           ROUND(AVG(ga::NUMERIC), 3) AS goals_against_per_match,
           COUNT(*) FILTER (WHERE ga = 0) AS clean_sheets
    FROM eligible
""")
display(overall_kpis_df)

# %% [markdown]
# ## 7. Season-by-season performance

# %%
season_performance_df = read_sql("""
    WITH eligible AS (
        SELECT season, season_role,
               real_madrid_goals_for AS gf,
               real_madrid_goals_against AS ga
        FROM core.fact_matches
        WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
          AND real_madrid_goals_for IS NOT NULL
          AND real_madrid_goals_against IS NOT NULL
    ),
    outcomes AS (
        SELECT *,
            CASE WHEN gf > ga THEN 'Win'
                 WHEN gf = ga THEN 'Draw'
                 ELSE 'Loss' END AS outcome
        FROM eligible
    )
    SELECT season, season_role, COUNT(*) AS played_matches,
           COUNT(*) FILTER (WHERE outcome = 'Win') AS wins,
           COUNT(*) FILTER (WHERE outcome = 'Draw') AS draws,
           COUNT(*) FILTER (WHERE outcome = 'Loss') AS losses,
           ROUND(100.0 * COUNT(*) FILTER (WHERE outcome = 'Win') / NULLIF(COUNT(*),0), 2) AS win_pct,
           SUM(gf) AS goals_for, SUM(ga) AS goals_against,
           SUM(gf-ga) AS goal_difference,
           ROUND(AVG(gf::NUMERIC), 3) AS goals_for_per_match,
           ROUND(AVG(ga::NUMERIC), 3) AS goals_against_per_match,
           COUNT(*) FILTER (WHERE ga = 0) AS clean_sheets
    FROM outcomes
    GROUP BY season, season_role
    ORDER BY season_role, season
""")
display(season_performance_df)

# %% [markdown]
# ## 8. Competition and competition-edition performance

# %%
competition_performance_df = read_sql("""
    WITH eligible AS (
        SELECT competition, competition_edition,
               real_madrid_goals_for AS gf,
               real_madrid_goals_against AS ga
        FROM core.fact_matches
        WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
          AND real_madrid_goals_for IS NOT NULL
          AND real_madrid_goals_against IS NOT NULL
    ),
    outcomes AS (
        SELECT *,
            CASE WHEN gf > ga THEN 'Win'
                 WHEN gf = ga THEN 'Draw'
                 ELSE 'Loss' END AS outcome
        FROM eligible
    )
    SELECT competition,
           COALESCE(competition_edition, '[NULL]') AS competition_edition,
           COUNT(*) AS played_matches,
           COUNT(*) FILTER (WHERE outcome = 'Win') AS wins,
           COUNT(*) FILTER (WHERE outcome = 'Draw') AS draws,
           COUNT(*) FILTER (WHERE outcome = 'Loss') AS losses,
           ROUND(100.0 * COUNT(*) FILTER (WHERE outcome = 'Win') / NULLIF(COUNT(*),0), 2) AS win_pct,
           SUM(gf) AS goals_for, SUM(ga) AS goals_against,
           SUM(gf-ga) AS goal_difference,
           ROUND(AVG(gf::NUMERIC), 3) AS goals_for_per_match
    FROM outcomes
    GROUP BY competition, competition_edition
    ORDER BY played_matches DESC, competition, competition_edition
""")
display(competition_performance_df)

# %% [markdown]
# ## 9. Venue performance using stored venue labels

# %%
venue_performance_df = read_sql("""
    WITH eligible AS (
        SELECT COALESCE(NULLIF(BTRIM(real_madrid_venue), ''), '[NULL]') AS venue,
               real_madrid_goals_for AS gf,
               real_madrid_goals_against AS ga
        FROM core.fact_matches
        WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
          AND real_madrid_goals_for IS NOT NULL
          AND real_madrid_goals_against IS NOT NULL
    ),
    outcomes AS (
        SELECT *,
            CASE WHEN gf > ga THEN 'Win'
                 WHEN gf = ga THEN 'Draw'
                 ELSE 'Loss' END AS outcome
        FROM eligible
    )
    SELECT venue, COUNT(*) AS played_matches,
           COUNT(*) FILTER (WHERE outcome='Win') AS wins,
           COUNT(*) FILTER (WHERE outcome='Draw') AS draws,
           COUNT(*) FILTER (WHERE outcome='Loss') AS losses,
           ROUND(100.0 * COUNT(*) FILTER (WHERE outcome='Win') / NULLIF(COUNT(*),0), 2) AS win_pct,
           SUM(gf) AS goals_for, SUM(ga) AS goals_against,
           SUM(gf-ga) AS goal_difference,
           ROUND(AVG(gf::NUMERIC),3) AS goals_for_per_match
    FROM outcomes
    GROUP BY venue
    ORDER BY played_matches DESC
""")
display(venue_performance_df)

# %% [markdown]
# ## 10. Season and competition detail

# %%
season_competition_df = read_sql("""
    WITH eligible AS (
        SELECT season, season_role, competition,
               real_madrid_goals_for AS gf,
               real_madrid_goals_against AS ga
        FROM core.fact_matches
        WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
          AND real_madrid_goals_for IS NOT NULL
          AND real_madrid_goals_against IS NOT NULL
    )
    SELECT season, season_role, competition, COUNT(*) AS played_matches,
           COUNT(*) FILTER (WHERE gf > ga) AS wins,
           COUNT(*) FILTER (WHERE gf = ga) AS draws,
           COUNT(*) FILTER (WHERE gf < ga) AS losses,
           SUM(gf) AS goals_for, SUM(ga) AS goals_against,
           SUM(gf-ga) AS goal_difference
    FROM eligible
    GROUP BY season, season_role, competition
    ORDER BY season_role, season, played_matches DESC, competition
""")
display(season_competition_df)

# %%

season_competition_df = read_sql("""
SELECT
    season,
    season_role,
    competition,
    COALESCE(competition_edition::TEXT, '[NULL]')
        AS competition_edition,
    COUNT(*) AS played_matches,

    COUNT(*) FILTER (
        WHERE real_madrid_goals_for > real_madrid_goals_against
    ) AS wins,

    COUNT(*) FILTER (
        WHERE real_madrid_goals_for = real_madrid_goals_against
    ) AS draws,

    COUNT(*) FILTER (
        WHERE real_madrid_goals_for < real_madrid_goals_against
    ) AS losses,

    SUM(real_madrid_goals_for) AS goals_for,
    SUM(real_madrid_goals_against) AS goals_against,

    SUM(real_madrid_goals_for - real_madrid_goals_against)
        AS goal_difference

FROM core.fact_matches

WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
  AND real_madrid_goals_for IS NOT NULL
  AND real_madrid_goals_against IS NOT NULL

GROUP BY
    season,
    season_role,
    competition,
    competition_edition

ORDER BY
    season_role,
    season,
    played_matches DESC,
    competition;
""")

display(season_competition_df)

# %% [markdown]
# ## 11. Monthly scoring trend

# %%
monthly_trend_df = read_sql("""
    SELECT DATE_TRUNC('month', match_date)::DATE AS month,
           COUNT(*) AS played_matches,
           SUM(real_madrid_goals_for) AS goals_for,
           SUM(real_madrid_goals_against) AS goals_against,
           SUM(real_madrid_goals_for-real_madrid_goals_against) AS goal_difference
    FROM core.fact_matches
    WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
      AND match_date IS NOT NULL
      AND real_madrid_goals_for IS NOT NULL
      AND real_madrid_goals_against IS NOT NULL
    GROUP BY DATE_TRUNC('month', match_date)
    ORDER BY month
""")
display(monthly_trend_df.head(15))

# %%

section11_validation_df = read_sql("""
SELECT
    COUNT(*) AS eligible_score_matches,

    COUNT(*) FILTER (
        WHERE match_date IS NOT NULL
    ) AS dated_matches,

    COUNT(*) FILTER (
        WHERE match_date IS NULL
    ) AS missing_date_matches,

    COUNT(DISTINCT match_id) AS unique_match_ids,

    COUNT(*) - COUNT(DISTINCT match_id)
        AS duplicate_match_rows

FROM core.fact_matches

WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
  AND real_madrid_goals_for IS NOT NULL
  AND real_madrid_goals_against IS NOT NULL;
""")

display(section11_validation_df)

# %%

# SECTION 11 — Monthly aggregation validation

# Check monthly record count and totals
monthly_matches = int(monthly_trend_df["played_matches"].sum())
eligible_matches = int(
    section11_validation_df.loc[0, "eligible_score_matches"]
)

# Check monthly goal difference
goal_difference_check = (
    monthly_trend_df["goal_difference"]
    == monthly_trend_df["goals_for"]
       - monthly_trend_df["goals_against"]
).all()

# Check unique months
unique_months = monthly_trend_df["month"].nunique()
duplicate_months = monthly_trend_df["month"].duplicated().sum()

# Display reconciliation
print("SECTION 11 — MONTHLY VALIDATION")
print("--------------------------------")
print("Monthly records:", len(monthly_trend_df))
print("Unique months:", unique_months)
print("Matches in monthly aggregation:", monthly_matches)
print("Eligible database matches:", eligible_matches)
print("Duplicate months:", duplicate_months)
print("Goal difference consistent:", goal_difference_check)

print("\nRECONCILIATION")
print("--------------------------------")

if monthly_matches == eligible_matches:
    print("PASS: Monthly matches reconcile with database.")
else:
    print("FAIL: Monthly match totals do not reconcile.")

assert monthly_matches == eligible_matches
assert duplicate_months == 0
assert goal_difference_check

print("\nSECTION 11 MONTHLY VALIDATION PASSED")

# %% [markdown]
# ## 12. Detailed team-stat coverage, possession and attendance

# %%
team_stats_coverage_df = read_sql("""
    SELECT COALESCE(statistics_level, '[NULL]') AS statistics_level,
           COALESCE(match_log_available::TEXT, '[NULL]') AS match_log_available,
           COUNT(*) AS row_count
    FROM core.fact_match_team_stats
    GROUP BY statistics_level, match_log_available
    ORDER BY row_count DESC
""")

team_stats_season_df = read_sql("""
    SELECT season, season_role,
           COUNT(*) AS detailed_log_rows,
           COUNT(possession_pct) AS possession_observations,
           ROUND(AVG(possession_pct), 2) AS average_possession_pct,
           COUNT(attendance) AS attendance_observations,
           ROUND(AVG(attendance), 0) AS average_attendance
    FROM core.fact_match_team_stats
    WHERE match_log_available IS TRUE
    GROUP BY season, season_role
    ORDER BY season_role, season
""")

team_stats_competition_df = read_sql("""
    SELECT competition,
           COUNT(*) AS detailed_log_rows,
           COUNT(possession_pct) AS possession_observations,
           ROUND(AVG(possession_pct), 2) AS average_possession_pct,
           COUNT(attendance) AS attendance_observations,
           ROUND(AVG(attendance), 0) AS average_attendance
    FROM core.fact_match_team_stats
    WHERE match_log_available IS TRUE
    GROUP BY competition
    ORDER BY detailed_log_rows DESC, competition
""")

print("Team-stat coverage classes"); display(team_stats_coverage_df)
print("Detailed team stats by season"); display(team_stats_season_df)
print("Detailed team stats by competition"); display(team_stats_competition_df)

# %% [markdown]
# ## 13. Possession bands — descriptive only

# %%
possession_bands_df = read_sql("""
    WITH eligible AS (
        SELECT possession_pct, goals_for, goals_against,
               CASE
                   WHEN possession_pct < 40 THEN '<40%'
                   WHEN possession_pct < 50 THEN '40–49.9%'
                   WHEN possession_pct < 60 THEN '50–59.9%'
                   ELSE '60%+'
               END AS possession_band
        FROM core.fact_match_team_stats
        WHERE match_log_available IS TRUE
          AND possession_pct IS NOT NULL
          AND goals_for IS NOT NULL
          AND goals_against IS NOT NULL
    ),
    scored AS (
        SELECT *,
            CASE WHEN goals_for > goals_against THEN 'Win'
                 WHEN goals_for = goals_against THEN 'Draw'
                 ELSE 'Loss' END AS outcome
        FROM eligible
    )
    SELECT possession_band, COUNT(*) AS matches,
           COUNT(*) FILTER (WHERE outcome='Win') AS wins,
           COUNT(*) FILTER (WHERE outcome='Draw') AS draws,
           COUNT(*) FILTER (WHERE outcome='Loss') AS losses,
           ROUND(100.0 * COUNT(*) FILTER (WHERE outcome='Win') / NULLIF(COUNT(*),0), 2) AS win_pct,
           ROUND(AVG(possession_pct),2) AS average_possession_pct,
           ROUND(AVG((goals_for-goals_against)::NUMERIC),2) AS average_goal_difference
    FROM scored
    GROUP BY possession_band
    ORDER BY CASE possession_band
        WHEN '<40%' THEN 1 WHEN '40–49.9%' THEN 2
        WHEN '50–59.9%' THEN 3 ELSE 4 END
""")
display(possession_bands_df)

# %%

section12_id_check_df = read_sql("""
SELECT
    (SELECT COUNT(*)
     FROM core.fact_matches) AS match_table_rows,

    (SELECT COUNT(DISTINCT match_id)
     FROM core.fact_matches) AS unique_match_ids,

    (SELECT COUNT(*)
     FROM core.fact_match_team_stats) AS team_stats_rows,

    (SELECT COUNT(DISTINCT match_id)
     FROM core.fact_match_team_stats) AS unique_stats_match_ids,

    (SELECT COUNT(*)
     FROM core.fact_match_team_stats s
     LEFT JOIN core.fact_matches m
        ON s.match_id = m.match_id
     WHERE m.match_id IS NULL) AS stats_without_match,

    (SELECT COUNT(*)
     FROM core.fact_matches m
     LEFT JOIN core.fact_match_team_stats s
        ON m.match_id = s.match_id
     WHERE s.match_id IS NULL) AS matches_without_stats
""")

display(section12_id_check_df)

# %% [markdown]
# ## 14. Penalty shootout decisions (separate from score outcomes)

# %%
shootout_summary_df = read_sql("""
    SELECT COALESCE(NULLIF(BTRIM(penalty_winner), ''), '[NOT RECORDED]') AS penalty_winner,
           COUNT(*) AS shootout_records
    FROM core.fact_matches
    WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
      AND penalty_shootout IS TRUE
    GROUP BY COALESCE(NULLIF(BTRIM(penalty_winner), ''), '[NOT RECORDED]')
    ORDER BY shootout_records DESC
""")

shootout_detail_df = read_sql("""
    SELECT season, match_date, competition, competition_edition,
           opponent, real_madrid_goals_for, real_madrid_goals_against,
           home_penalties, away_penalties, penalty_winner, decision_note
    FROM core.fact_matches
    WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
      AND penalty_shootout IS TRUE
    ORDER BY match_date
""")
print("Shootout summary"); display(shootout_summary_df)
print("Shootout match detail"); display(shootout_detail_df)

# %%

section14_validation_df = read_sql("""
SELECT
    COUNT(*) AS shootout_records,

    COUNT(DISTINCT match_id) AS unique_match_ids,

    COUNT(*) FILTER (
        WHERE penalty_winner IS NULL
           OR BTRIM(penalty_winner) = ''
    ) AS missing_penalty_winners,

    COUNT(*) FILTER (
        WHERE home_penalties IS NULL
          AND away_penalties IS NULL
    ) AS both_penalty_scores_missing,

    COUNT(*) FILTER (
        WHERE (home_penalties IS NULL)
           <> (away_penalties IS NULL)
    ) AS partially_missing_penalty_scores,

    COUNT(*) FILTER (
        WHERE home_penalties IS NOT NULL
          AND away_penalties IS NOT NULL
    ) AS complete_penalty_scores,

    COUNT(*) FILTER (
        WHERE home_penalties IS NOT NULL
          AND away_penalties IS NOT NULL
          AND home_penalties = away_penalties
    ) AS tied_penalty_scores,

    COUNT(*) FILTER (
        WHERE competition_edition IS NULL
    ) AS missing_competition_editions,

    COUNT(*) FILTER (
        WHERE real_madrid_goals_for =
              real_madrid_goals_against
    ) AS score_draws,

    COUNT(*) FILTER (
        WHERE real_madrid_goals_for <
              real_madrid_goals_against
    ) AS score_losses

FROM core.fact_matches

WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
  AND penalty_shootout IS TRUE;
""")

display(section14_validation_df)

# %% [markdown]
# ## 15. La Liga standings

# %%
laliga_standings_df = read_sql("""
    SELECT season, season_role, final_position, played, wins, draws, losses,
           goals_for, goals_against, goal_difference, points, league_champion,
           official_champion_validation_status, full_fixture_recalculation_status,
           validation_note
    FROM core.fact_laliga_standings
    ORDER BY season_role, season
""")
display(laliga_standings_df)

# %% [markdown]
# ## 16. Compare match-derived La Liga record with standings table

# %%
laliga_reconciliation_df = read_sql("""
    WITH match_derived AS (
        SELECT season,
               COUNT(*) AS match_rows_with_scores,
               COUNT(*) FILTER (WHERE real_madrid_goals_for > real_madrid_goals_against) AS wins_from_matches,
               COUNT(*) FILTER (WHERE real_madrid_goals_for = real_madrid_goals_against) AS draws_from_matches,
               COUNT(*) FILTER (WHERE real_madrid_goals_for < real_madrid_goals_against) AS losses_from_matches,
               SUM(real_madrid_goals_for) AS goals_for_from_matches,
               SUM(real_madrid_goals_against) AS goals_against_from_matches
        FROM core.fact_matches
        WHERE LOWER(BTRIM(COALESCE(match_status, ''))) = 'played'
          AND LOWER(BTRIM(COALESCE(competition, ''))) LIKE '%la liga%'
          AND real_madrid_goals_for IS NOT NULL
          AND real_madrid_goals_against IS NOT NULL
        GROUP BY season
    )
    SELECT s.season,
           s.played AS standings_played,
           m.match_rows_with_scores AS match_table_played,
           s.wins AS standings_wins, m.wins_from_matches,
           s.draws AS standings_draws, m.draws_from_matches,
           s.losses AS standings_losses, m.losses_from_matches,
           s.goals_for AS standings_goals_for, m.goals_for_from_matches,
           s.goals_against AS standings_goals_against, m.goals_against_from_matches,
           s.points AS standings_points, s.final_position
    FROM core.fact_laliga_standings s
    LEFT JOIN match_derived m USING (season)
    ORDER BY s.season_role, s.season
""")
display(laliga_reconciliation_df)
print("If match-derived columns are NULL, inspect the actual competition labels before treating that as a discrepancy.")

# %% [markdown]
# ## 17. Visualisations

# %%
from pathlib import Path
CHART_DIR = Path("/content/phase_5_2_outputs/charts")
CHART_DIR.mkdir(parents=True, exist_ok=True)

# Season W/D/L
if not season_performance_df.empty:
    p = season_performance_df.sort_values(["season_role", "season"]).set_index("season")
    ax = p[["wins", "draws", "losses"]].plot(kind="bar", stacked=True, figsize=(12,6))
    ax.set_title("Real Madrid — Match Outcomes by Season")
    ax.set_xlabel("Season (Baseline role retained)")
    ax.set_ylabel("Played matches")
    ax.legend(title="Outcome")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "01_season_outcomes.png", dpi=160, bbox_inches="tight")
    plt.show()
    plt.close()

# Goals for/against
if not season_performance_df.empty:
    p = season_performance_df.sort_values(["season_role", "season"]).set_index("season")
    ax = p[["goals_for", "goals_against"]].plot(kind="line", marker="o", figsize=(12,5))
    ax.set_title("Real Madrid — Goals Scored and Conceded by Season")
    ax.set_xlabel("Season")
    ax.set_ylabel("Goals")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "02_season_goals.png", dpi=160, bbox_inches="tight")
    plt.show()
    plt.close()

# Venue win percentage
if not venue_performance_df.empty:
    ax = venue_performance_df.set_index("venue")["win_pct"].plot(kind="bar", figsize=(8,5))
    ax.set_title("Win Percentage by Recorded Venue")
    ax.set_xlabel("Stored venue label")
    ax.set_ylabel("Win percentage")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(CHART_DIR / "03_venue_win_pct.png", dpi=160, bbox_inches="tight")
    plt.show()
    plt.close()

# Competition goal difference, with edition included in label
if not competition_performance_df.empty:
    p = competition_performance_df.copy()
    p["competition_label"] = p["competition"].fillna("[NULL]") + " — " + p["competition_edition"].fillna("[NULL]")
    p = p.sort_values("goal_difference")
    ax = p.set_index("competition_label")["goal_difference"].plot(kind="barh", figsize=(10,7))
    ax.set_title("Goal Difference by Competition and Edition")
    ax.set_xlabel("Goal difference")
    ax.set_ylabel("Competition edition")
    plt.tight_layout()
    plt.savefig(CHART_DIR / "04_competition_goal_difference.png", dpi=160, bbox_inches="tight")
    plt.show()
    plt.close()

# %% [markdown]
# ## 18. Export Phase 5.2 outputs

# %%
OUTPUT_DIR = Path("/content/phase_5_2_outputs")
CHART_DIR = OUTPUT_DIR / "charts"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHART_DIR.mkdir(parents=True, exist_ok=True)

exports = {
    "schema_check.csv": schema_check_df,
    "database_integrity.csv": integrity_df,
    "match_status_distribution.csv": status_df,
    "score_reconciliation.csv": score_reconciliation_df,
    "eligible_played_matches.csv": played_matches_df,
    "overall_match_kpis.csv": overall_kpis_df,
    "season_performance.csv": season_performance_df,
    "competition_performance.csv": competition_performance_df,
    "venue_performance.csv": venue_performance_df,
    "season_competition_performance.csv": season_competition_df,
    "monthly_scoring_trend.csv": monthly_trend_df,
    "team_stats_coverage.csv": team_stats_coverage_df,
    "team_stats_by_season.csv": team_stats_season_df,
    "team_stats_by_competition.csv": team_stats_competition_df,
    "possession_bands.csv": possession_bands_df,
    "penalty_shootout_summary.csv": shootout_summary_df,
    "penalty_shootout_details.csv": shootout_detail_df,
    "laliga_standings.csv": laliga_standings_df,
    "laliga_match_standings_reconciliation.csv": laliga_reconciliation_df,
}
for filename, df in exports.items():
    df.to_csv(OUTPUT_DIR / filename, index=False)

methodology = """# Phase 5.2 — Sporting Performance Analytics

## Scope
Read-only analysis of `core.fact_matches`, `core.fact_match_team_stats`, and `core.fact_laliga_standings`.

## Outcome methodology
A match is eligible when `match_status` equals `Played` (case-insensitive) and both Real Madrid goals-for/goals-against values are present. Win/draw/loss is based on those stored score fields. Penalty-shootout decisions are reported separately.

## Season treatment
`season_role` is retained. The 2015–16 baseline season is not silently combined with main seasons.

## Team statistics
Possession and attendance analyses use only `match_log_available = TRUE` rows. Each output reports the observed sample count. No shots, xG or player-match data is inferred.

## Competition and venue
Competition editions are kept separate. Venue categories are taken from stored `real_madrid_venue` values rather than assumed labels.

## League analysis
La Liga standings are analysed separately from all-competition match outcomes. The reconciliation output filters competition labels containing `La Liga`; inspect label coverage before interpreting missing derived values as discrepancies.

## Limitations
Results are descriptive, not causal. Score outcomes are not equivalent to shootout winners. The dataset contains 15 result-only team-match rows, no player-match fact rows, and limited advanced event statistics.
"""
(OUTPUT_DIR / "PHASE_5_2_METHODOLOGY.md").write_text(methodology, encoding="utf-8")

manifest = {
    "phase": "5.2",
    "title": "Sporting Performance Analytics",
    "database": identity["database_name"],
    "server": identity["server_version"].split(",")[0],
    "read_only": identity["read_only"],
    "source_tables": ["core.fact_matches", "core.fact_match_team_stats", "core.fact_laliga_standings"],
    "exported_csv_files": list(exports.keys()),
    "interpretation_controls": [
        "Played status and both scores required for W/D/L",
        "Baseline season role retained",
        "Penalty shootouts reported separately",
        "Detailed team stats filtered to match_log_available = TRUE",
        "Competition editions retained separately",
        "La Liga standings analysed separately"
    ]
}
(OUTPUT_DIR / "phase_5_2_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

zip_path = Path("/content/Real_Madrid_Phase_5_2_Sporting_Performance_Outputs.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for path in OUTPUT_DIR.rglob("*"):
        if path.is_file():
            zf.write(path, arcname=path.relative_to(OUTPUT_DIR))

print("Phase 5.2 CSV exports:", len(exports))
print("Charts saved:", len(list(CHART_DIR.glob("*.png"))))
print("ZIP:", zip_path)
print("Size:", f"{zip_path.stat().st_size:,} bytes")

# %% [markdown]
# ## 19. Download the Phase 5.2 outputs

# %%
from google.colab import files
files.download("/content/Real_Madrid_Phase_5_2_Sporting_Performance_Outputs.zip")
