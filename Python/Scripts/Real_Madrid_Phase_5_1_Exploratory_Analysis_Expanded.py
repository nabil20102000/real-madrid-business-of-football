# Auto-exported from the corresponding Jupyter notebook.
# Source notebook: Notebooks/Real_Madrid_Phase_5_1_Exploratory_Analysis_Expanded.ipynb
# Cell structure is preserved using Jupyter-style # %% markers.
# Notebook outputs are not executable source and are not included.

# %% [markdown]
# # Real Madrid Business of Football — Phase 5.1
# ## Exploratory Data Analysis & Analytical Readiness
#
# **Database:** `real_madrid_analytics` — Neon PostgreSQL 18.7  
# **Mode:** Read-only. This notebook does not modify database objects or records.
#
# Tasks: connect securely, inventory schemas, recheck Phase 4 counts, profile match/team/player/transfer/financial coverage, profile missingness, and export outputs.
#
# **Interpretation controls:** player-match table is empty; 15 team-match rows are result-only; player IDs are provisional; transfer fees/dates are incomplete; financial values must retain period, metric, entity scope, data type, unit and comparability notes. This notebook is descriptive, not causal.

# %% [markdown]
# ## 1. Install dependencies

# %%
!pip -q install "sqlalchemy>=2.0,<3" "psycopg2-binary>=2.9"

# %% [markdown]
# ## 2. Connect to Neon securely (read-only)

# %%
from getpass import getpass
from sqlalchemy import create_engine, text

TARGET_DSN = getpass(
    "Paste the DIRECT Neon connection string (hidden input): "
).strip()

# Explicitly select psycopg2
if TARGET_DSN.startswith("postgres://"):
    TARGET_DSN = "postgresql+psycopg2://" + TARGET_DSN[len("postgres://"):]

elif TARGET_DSN.startswith("postgresql://"):
    TARGET_DSN = "postgresql+psycopg2://" + TARGET_DSN[len("postgresql://"):]

engine = create_engine(
    TARGET_DSN,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 20}
)

with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    conn.exec_driver_sql("SET statement_timeout = '60s'")

    identity = conn.execute(text("""
        SELECT
            current_database() AS database_name,
            current_user AS database_role,
            version() AS server_version,
            current_setting('transaction_read_only') AS read_only
    """)).mappings().one()

print("Connection: SUCCESS")
print("Database:", identity["database_name"])
print("Role:", identity["database_role"])
print("Server:", identity["server_version"].split(",")[0])
print("Read-only:", identity["read_only"])

assert identity["database_name"] == "real_madrid_analytics"
assert identity["read_only"] == "on"

print("\\nPHASE 5.1 CONNECTION VERIFIED!")

# %%

!pip -q install sqlalchemy psycopg2-binary

from getpass import getpass
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
import re

raw_dsn = getpass("Paste Neon URI (hidden): ").strip()

# Extract URI even if copied alongside a psql command
match = re.search(
    r'postgres(?:ql)?://[^\s\'"]+',
    raw_dsn
)

if not match:
    raise ValueError(
        "No PostgreSQL URI found. "
        "Copy Connection string from Neon, not PSQL command."
    )

dsn = match.group(0).rstrip(";")

# Explicitly use psycopg2
url = make_url(dsn)

if url.drivername == "postgres":
    url = url.set(drivername="postgresql+psycopg2")
elif url.drivername == "postgresql":
    url = url.set(drivername="postgresql+psycopg2")

engine = create_engine(
    url,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 20}
)

with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")

    result = conn.execute(text("""
        SELECT
            current_database(),
            current_user,
            version(),
            current_setting('transaction_read_only')
    """)).one()

print("DATABASE:", result[0])
print("ROLE:", result[1])
print("SERVER:", result[2].split(",")[0])
print("READ ONLY:", result[3])

assert result[0] == "real_madrid_analytics"
assert result[3] == "on"

print("\nPHASE 5.1 CONNECTION SUCCESSFUL!")

# %%
from sqlalchemy import text

with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")

    databases = conn.execute(text("""
        SELECT datname AS database_name
        FROM pg_database
        WHERE datallowconn = TRUE
          AND datistemplate = FALSE
        ORDER BY datname
    """)).fetchall()

print("AVAILABLE NEON DATABASES:")
for db in databases:
    print("-", db[0])

# %%
!pip -q install --upgrade sqlalchemy psycopg2-binary

# %% [markdown]
# ## 3. Inventory tables and views

# %%
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    objects_df = pd.read_sql_query(text('''
        SELECT table_schema, table_name, table_type
        FROM information_schema.tables
        WHERE table_schema IN ('raw','core','audit')
        ORDER BY table_schema, table_type, table_name
    '''), conn)
object_summary = objects_df.groupby(["table_schema","table_type"]).size().reset_index(name="object_count")
display(objects_df)
display(object_summary)

# %% [markdown]
# ## 4. Recheck the Phase 4 curated row-count baseline

# %%
expected_counts = {
    "dim_player":157, "fact_financials":204, "fact_laliga_standings":11,
    "fact_match_team_stats":631, "fact_matches":631,
    "fact_player_competition_stats":343, "fact_player_match_stats":0,
    "fact_player_season_stats":386, "fact_transfers":214,
    "fact_trophies":23, "player_name_alias_crosswalk":159
}
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    records = []
    for table_name, expected in expected_counts.items():
        actual = conn.execute(text(f'SELECT COUNT(*) FROM core."{table_name}"')).scalar_one()
        records.append({"table_name":table_name,"actual_rows":int(actual),
                        "expected_rows":expected,
                        "status":"PASS" if int(actual)==expected else "REVIEW"})
rowcount_df = pd.DataFrame(records)
display(rowcount_df)
print("All Phase 4 baseline counts match:", bool((rowcount_df.status=="PASS").all()))

# %% [markdown]
# ## 5. Match and team-stat coverage

# %%
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    match_status_df = pd.read_sql_query(text('''
        SELECT COALESCE(match_status,'[NULL]') AS match_status, COUNT(*) AS matches
        FROM core.fact_matches
        GROUP BY COALESCE(match_status,'[NULL]') ORDER BY matches DESC
    '''), conn)
    match_season_df = pd.read_sql_query(text('''
        SELECT season, season_role, COUNT(*) AS match_records,
               COUNT(*) FILTER (WHERE match_date IS NOT NULL) AS dated_records,
               COUNT(DISTINCT competition) AS competitions,
               MIN(match_date) AS first_match_date, MAX(match_date) AS last_match_date,
               SUM(real_madrid_goals_for) AS goals_for_sum,
               SUM(real_madrid_goals_against) AS goals_against_sum
        FROM core.fact_matches
        GROUP BY season, season_role ORDER BY season_role, season
    '''), conn)
    team_coverage_df = pd.read_sql_query(text('''
        SELECT COALESCE(statistics_level,'[NULL]') AS statistics_level,
               COALESCE(match_log_available::TEXT,'[NULL]') AS match_log_available,
               COUNT(*) AS match_records
        FROM core.fact_match_team_stats
        GROUP BY COALESCE(statistics_level,'[NULL]'),
                 COALESCE(match_log_available::TEXT,'[NULL]')
        ORDER BY match_records DESC
    '''), conn)
print("Match statuses"); display(match_status_df)
print("Match coverage by season"); display(match_season_df)
print("Detailed team-stat coverage"); display(team_coverage_df)

# %% [markdown]
# ## 6. Player aggregate coverage

# %%
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    player_season_df = pd.read_sql_query(text('''
        SELECT season, season_role, COUNT(*) AS player_season_rows,
               COUNT(DISTINCT player_key_candidate) AS distinct_player_candidates,
               SUM(COALESCE(appearances,0)) AS appearances_sum,
               SUM(COALESCE(minutes,0)) AS minutes_sum,
               SUM(COALESCE(goals,0)) AS goals_sum,
               SUM(COALESCE(assists,0)) AS assists_sum,
               COUNT(*) FILTER (WHERE COALESCE(appearances,0)=0) AS zero_appearance_rows
        FROM core.fact_player_season_stats
        GROUP BY season, season_role ORDER BY season_role, season
    '''), conn)
    player_comp_df = pd.read_sql_query(text('''
        SELECT season, competition, competition_edition,
               COUNT(*) AS player_competition_rows,
               COUNT(DISTINCT player_key_candidate) AS distinct_player_candidates,
               SUM(COALESCE(appearances,0)) AS appearances_sum,
               SUM(COALESCE(minutes,0)) AS minutes_sum,
               SUM(COALESCE(goals,0)) AS goals_sum,
               SUM(COALESCE(assists,0)) AS assists_sum
        FROM core.fact_player_competition_stats
        GROUP BY season, competition, competition_edition
        ORDER BY season, competition, competition_edition
    '''), conn)
print("Player-season aggregates"); display(player_season_df)
print("Player-competition aggregates"); display(player_comp_df)

# %% [markdown]
# ## 7. Transfer coverage

# %%
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    transfer_summary_df = pd.read_sql_query(text('''
        SELECT COUNT(*) AS transfer_rows,
               COUNT(*) FILTER (WHERE transfer_date IS NOT NULL) AS rows_with_transfer_date,
               COUNT(*) FILTER (WHERE transfer_fee IS NOT NULL) AS rows_with_transfer_fee,
               COUNT(*) FILTER (WHERE loan_fee IS NOT NULL) AS rows_with_loan_fee,
               COUNT(*) FILTER (WHERE market_value_eur IS NOT NULL) AS rows_with_market_value,
               COUNT(*) FILTER (WHERE market_value_date IS NOT NULL) AS rows_with_market_value_date,
               COUNT(DISTINCT direction) AS distinct_directions,
               COUNT(DISTINCT transfer_type) AS distinct_transfer_types
        FROM core.fact_transfers
    '''), conn)
    transfer_direction_df = pd.read_sql_query(text('''
        SELECT COALESCE(direction,'[NULL]') AS direction,
               COALESCE(transfer_type,'[NULL]') AS transfer_type,
               COUNT(*) AS transfer_rows,
               COUNT(*) FILTER (WHERE transfer_fee IS NOT NULL) AS fee_observed_rows,
               COUNT(*) FILTER (WHERE loan_fee IS NOT NULL) AS loan_fee_observed_rows
        FROM core.fact_transfers
        GROUP BY COALESCE(direction,'[NULL]'), COALESCE(transfer_type,'[NULL]')
        ORDER BY transfer_rows DESC
    '''), conn)
display(transfer_summary_df)
display(transfer_direction_df)

# %% [markdown]
# ## 8. Financial coverage and comparability
#
# Do not add all financial rows together. Separate observations by reporting period, metric, entity scope, data type and original unit.

# %%
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    financial_period_df = pd.read_sql_query(text('''
        SELECT reporting_period, COUNT(*) AS financial_rows,
               COUNT(DISTINCT metric_name) AS distinct_metrics,
               COUNT(DISTINCT entity_scope) AS distinct_entity_scopes,
               COUNT(*) FILTER (WHERE value_eur_million IS NOT NULL) AS rows_with_eur_million,
               COUNT(*) FILTER (WHERE value_original IS NOT NULL) AS rows_with_original_value,
               COUNT(*) FILTER (WHERE comparability_note IS NOT NULL
                                  AND BTRIM(comparability_note)<>'') AS rows_with_comparability_notes
        FROM core.fact_financials
        GROUP BY reporting_period ORDER BY reporting_period
    '''), conn)
    financial_scope_df = pd.read_sql_query(text('''
        SELECT reporting_period, metric_name,
               COALESCE(entity_scope,'[NULL]') AS entity_scope,
               COALESCE(data_type,'[NULL]') AS data_type,
               COALESCE(original_unit,'[NULL]') AS original_unit,
               COUNT(*) AS observations,
               COUNT(value_eur_million) AS eur_million_observations
        FROM core.fact_financials
        GROUP BY reporting_period, metric_name, entity_scope, data_type, original_unit
        ORDER BY reporting_period, metric_name, entity_scope
    '''), conn)
print("Financial coverage by period"); display(financial_period_df)
print("Metric / scope / unit breakdown"); display(financial_scope_df)

# %% [markdown]
# ## 9. Column-level missingness profile

# %%
tables_to_profile = [
    ("core","fact_matches"), ("core","fact_match_team_stats"),
    ("core","fact_player_season_stats"), ("core","fact_player_competition_stats"),
    ("core","fact_transfers"), ("core","fact_financials"),
    ("core","fact_trophies"), ("core","fact_laliga_standings")
]
missingness_records = []
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")
    prep = engine.dialect.identifier_preparer
    for schema_name, table_name in tables_to_profile:
        cols = conn.execute(text('''
            SELECT column_name FROM information_schema.columns
            WHERE table_schema=:s AND table_name=:t ORDER BY ordinal_position
        '''), {"s":schema_name,"t":table_name}).scalars().all()
        qs, qt = prep.quote(schema_name), prep.quote(table_name)
        total = conn.execute(text(f"SELECT COUNT(*) FROM {qs}.{qt}")).scalar_one()
        for col in cols:
            qc = prep.quote(col)
            nnull = conn.execute(text(f"SELECT COUNT(*) FILTER (WHERE {qc} IS NULL) FROM {qs}.{qt}")).scalar_one()
            missingness_records.append({
                "schema_name":schema_name,"table_name":table_name,"column_name":col,
                "total_rows":int(total),"null_rows":int(nnull),
                "null_pct":round(100*nnull/total,2) if total else None
            })
missingness_df = pd.DataFrame(missingness_records)
display(missingness_df.sort_values(["table_name","null_pct"],ascending=[True,False])
        .groupby("table_name",as_index=False).head(12))
print("Total columns profiled:",len(missingness_df))

# %% [markdown]
# ## 10. Initial analytical readiness interpretation
#
# **Supported:** match results and season trends; detailed team performance where logs exist; player-season aggregates; limited player-competition aggregates; transfer activity with fee/date caveats; financial analysis segmented by reporting period, metric, scope and unit.
#
# **Not supported without more data:** player-match performance; detailed team comparisons for result-only rows; complete player-competition coverage across all competitions; precise player transfer ROI where fees/dates/valuations are absent; one undifferentiated financial total across differing scopes.
#
# This is a descriptive readiness assessment, not a causal analysis.

# %% [markdown]
# ## 11. Export Phase 5.1 profiling outputs

# %%
OUTPUT_DIR = Path("/content/phase_5_1_outputs")
OUTPUT_DIR.mkdir(parents=True,exist_ok=True)
exports = {
    "database_objects.csv":objects_df,
    "database_object_summary.csv":object_summary,
    "phase4_rowcount_recheck.csv":rowcount_df,
    "match_status_coverage.csv":match_status_df,
    "match_season_coverage.csv":match_season_df,
    "team_stats_coverage.csv":team_coverage_df,
    "player_season_coverage.csv":player_season_df,
    "player_competition_coverage.csv":player_comp_df,
    "transfer_summary.csv":transfer_summary_df,
    "transfer_direction_coverage.csv":transfer_direction_df,
    "financial_period_coverage.csv":financial_period_df,
    "financial_metric_scope_coverage.csv":financial_scope_df,
    "column_missingness_profile.csv":missingness_df,
}
for filename,df in exports.items():
    df.to_csv(OUTPUT_DIR/filename,index=False)
manifest = {
    "phase":"5.1",
    "purpose":"Read-only exploratory data analysis and analytical readiness",
    "database":identity["database_name"],
    "server":identity["server_version"].split(",")[0],
    "read_only":identity["read_only"],
    "files":list(exports.keys())
}
(OUTPUT_DIR/"phase_5_1_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
zip_path = Path("/content/Real_Madrid_Phase_5_1_Profiling_Outputs.zip")
with zipfile.ZipFile(zip_path,"w",zipfile.ZIP_DEFLATED) as zf:
    for path in OUTPUT_DIR.iterdir():
        zf.write(path,arcname=path.name)
print("Exports:",len(exports))
print("ZIP:",zip_path)
print("Size:",f"{zip_path.stat().st_size:,} bytes")

# %%
from sqlalchemy import text

# Recreate the identity variable required by the export section
with engine.connect() as conn:
    conn.exec_driver_sql("SET TRANSACTION READ ONLY")

    identity = conn.execute(text("""
        SELECT
            current_database() AS database_name,
            current_user AS database_role,
            version() AS server_version,
            current_setting('transaction_read_only') AS read_only
    """)).mappings().one()

identity = dict(identity)

print("Database:", identity["database_name"])
print("Server:", identity["server_version"].split(",")[0])
print("Read-only:", identity["read_only"])

assert identity["database_name"] == "real_madrid_analytics"
assert identity["read_only"] == "on"

print("IDENTITY VARIABLE RESTORED SUCCESSFULLY")

# %% [markdown]
# ## 12. Download the Phase 5.1 profiling outputs

# %%
from google.colab import files
files.download("/content/Real_Madrid_Phase_5_1_Profiling_Outputs.zip")
