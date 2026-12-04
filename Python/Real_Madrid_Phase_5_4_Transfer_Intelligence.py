# Auto-exported from the corresponding Jupyter notebook.
# Source notebook: Notebooks/Real_Madrid_Phase_5_4_Transfer_Intelligence.ipynb
# Cell structure is preserved using Jupyter-style # %% markers.
# Notebook outputs are not executable source and are not included.

# %%

%pip install -q "psycopg[binary]"

# %%

from sqlalchemy import create_engine, text
import pandas as pd

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

def read_sql(sql):
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        conn.exec_driver_sql("SET statement_timeout = '90s'")
        return pd.read_sql_query(text(sql), conn)

print("Database engine available:", engine is not None)
print("read_sql available:", callable(read_sql))

# %%

connection_test_df = read_sql("""
SELECT
    current_database() AS database_name,
    version() AS postgres_version;
""")

display(connection_test_df)

# %%

# ============================================================
# PHASE 5.4.1 — TRANSFER DATABASE INVENTORY
# ============================================================

import pandas as pd

# 1. Inspect transfer-related database columns
transfer_schema_df = read_sql("""
SELECT
    table_schema,
    table_name,
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE table_schema IN ('core', 'raw')
  AND table_name ILIKE '%transfer%'
ORDER BY
    table_schema,
    table_name,
    ordinal_position;
""")

print("1. TRANSFER DATABASE SCHEMA")
display(transfer_schema_df)

# 2. Count records in the core transfer fact table
transfer_count_df = read_sql("""
SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT transfer_id) AS unique_transfer_ids,
    COUNT(*) - COUNT(DISTINCT transfer_id)
        AS duplicate_transfer_id_rows,
    COUNT(*) FILTER (
        WHERE player_key_candidate IS NULL
    ) AS missing_player_keys,
    COUNT(*) FILTER (
        WHERE player_id IS NULL
    ) AS missing_player_ids,
    COUNT(*) FILTER (
        WHERE season IS NULL
    ) AS missing_seasons
FROM core.fact_transfers;
""")

print("2. TRANSFER FACT TABLE SUMMARY")
display(transfer_count_df)

# 3. Record season coverage
transfer_season_df = read_sql("""
SELECT
    season,
    COUNT(*) AS transfer_records,
    COUNT(DISTINCT player_key_candidate)
        AS unique_players
FROM core.fact_transfers
GROUP BY season
ORDER BY season;
""")

print("3. TRANSFER SEASON COVERAGE")
display(transfer_season_df)

print("PHASE 5.4.1 INVENTORY COMPLETED")

# %%

# ============================================================
# PHASE 5.4.2 — TRANSFER DATA QUALITY & RECONCILIATION
# ============================================================

# 1. RAW-TO-FACT RECONCILIATION

transfer_reconciliation_df = read_sql("""
WITH raw AS (
    SELECT * FROM raw.real_madrid_transfers
),
fact AS (
    SELECT * FROM core.fact_transfers
),
raw_ids AS (
    SELECT transfer_id, COUNT(*) AS record_count
    FROM raw
    GROUP BY transfer_id
),
fact_ids AS (
    SELECT transfer_id, COUNT(*) AS record_count
    FROM fact
    GROUP BY transfer_id
),
joined AS (
    SELECT
        r.transfer_id,
        r.record_count AS raw_count,
        f.record_count AS fact_count
    FROM raw_ids r
    FULL OUTER JOIN fact_ids f
        ON r.transfer_id = f.transfer_id
)
SELECT
    (SELECT COUNT(*) FROM raw) AS raw_records,
    (SELECT COUNT(*) FROM fact) AS fact_records,
    COUNT(*) FILTER (
        WHERE raw_count IS NOT NULL
        AND fact_count IS NOT NULL
    ) AS matched_transfer_ids,
    COUNT(*) FILTER (
        WHERE raw_count IS NOT NULL
        AND fact_count IS NULL
    ) AS raw_without_fact,
    COUNT(*) FILTER (
        WHERE raw_count IS NULL
        AND fact_count IS NOT NULL
    ) AS fact_without_raw,
    COALESCE(SUM(GREATEST(raw_count - 1, 0)), 0)
        AS duplicate_raw_rows,
    COALESCE(SUM(GREATEST(fact_count - 1, 0)), 0)
        AS duplicate_fact_rows
FROM joined;
""")

# 2. RAW FIELD COMPLETENESS

transfer_completeness_df = read_sql("""
SELECT
    field_name,
    COUNT(*) AS total_records,
    COUNT(*) FILTER (
        WHERE NULLIF(BTRIM(field_value), '') IS NULL
    ) AS missing_values,
    COUNT(*) FILTER (
        WHERE NULLIF(BTRIM(field_value), '') IS NOT NULL
    ) AS populated_values
FROM raw.real_madrid_transfers r
CROSS JOIN LATERAL (
    VALUES
        ('player_name', r.player_name),
        ('season', r.season),
        ('transfer_date', r.transfer_date),
        ('direction', r.direction),
        ('from_club', r.from_club),
        ('to_club', r.to_club),
        ('transfer_type', r.transfer_type),
        ('transfer_fee', r.transfer_fee),
        ('fee_currency', r.fee_currency),
        ('fee_status', r.fee_status),
        ('loan_fee', r.loan_fee),
        ('purchase_option', r.purchase_option),
        ('market_value_eur', r.market_value_eur),
        ('source_name', r.source_name),
        ('source_file', r.source_file),
        ('source_url', r.source_url),
        ('reported_fee_text', r.reported_fee_text),
        ('counterparty_club_as_listed',
            r.counterparty_club_as_listed)
) AS fields(field_name, field_value)
GROUP BY field_name
ORDER BY field_name;
""")

# 3. TRANSFER CATEGORY DISTRIBUTIONS

transfer_categories_df = read_sql("""
SELECT 'direction' AS field_name,
       COALESCE(NULLIF(BTRIM(direction), ''), '[NULL/BLANK]')
           AS field_value,
       COUNT(*) AS records
FROM raw.real_madrid_transfers
GROUP BY 1, 2

UNION ALL

SELECT 'transfer_type',
       COALESCE(NULLIF(BTRIM(transfer_type), ''), '[NULL/BLANK]'),
       COUNT(*)
FROM raw.real_madrid_transfers
GROUP BY 1, 2

UNION ALL

SELECT 'fee_status',
       COALESCE(NULLIF(BTRIM(fee_status), ''), '[NULL/BLANK]'),
       COUNT(*)
FROM raw.real_madrid_transfers
GROUP BY 1, 2

UNION ALL

SELECT 'fee_currency',
       COALESCE(NULLIF(BTRIM(fee_currency), ''), '[NULL/BLANK]'),
       COUNT(*)
FROM raw.real_madrid_transfers
GROUP BY 1, 2

ORDER BY field_name, records DESC;
""")

# 4. TRANSFER FEE VALUE INSPECTION

transfer_fee_samples_df = read_sql("""
SELECT
    transfer_fee,
    fee_currency,
    fee_status,
    loan_fee,
    market_value_eur,
    reported_fee_text,
    COUNT(*) AS record_count
FROM raw.real_madrid_transfers
GROUP BY
    transfer_fee,
    fee_currency,
    fee_status,
    loan_fee,
    market_value_eur,
    reported_fee_text
ORDER BY record_count DESC
LIMIT 50;
""")

# DISPLAY RESULTS

print("1. RAW-TO-FACT RECONCILIATION")
display(transfer_reconciliation_df)

print("2. TRANSFER FIELD COMPLETENESS")
display(transfer_completeness_df)

print("3. TRANSFER CATEGORY DISTRIBUTIONS")
display(transfer_categories_df)

print("4. TRANSFER FEE VALUE INSPECTION")
display(transfer_fee_samples_df)

print("PHASE 5.4.2 DIAGNOSTICS COMPLETED")

# %%

# ============================================================
# PHASE 5.4.3 — TRANSFER FINANCIAL ANALYSIS
# ============================================================

# 1. SEASONAL TRANSFER FINANCIAL SUMMARY

transfer_financial_summary_df = read_sql("""
SELECT
    season,

    COUNT(*) AS total_transfers,

    COUNT(*) FILTER (
        WHERE direction = 'Incoming'
    ) AS incoming_transfers,

    COUNT(*) FILTER (
        WHERE direction = 'Outgoing'
    ) AS outgoing_transfers,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Permanent'
    ) AS permanent_transfers,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Loan'
    ) AS loan_transfers,

    COUNT(*) FILTER (
        WHERE fee_status = 'Free transfer'
    ) AS free_transfers,

    COUNT(*) FILTER (
        WHERE fee_status = 'Reported transfer fee'
    ) AS reported_fee_transfers,

    COUNT(*) FILTER (
        WHERE fee_status = 'Reported loan fee'
    ) AS reported_loan_fees,

    COALESCE(
        SUM(transfer_fee) FILTER (
            WHERE direction = 'Incoming'
              AND fee_status = 'Reported transfer fee'
        ), 0
    ) AS incoming_transfer_fees_eur,

    COALESCE(
        SUM(transfer_fee) FILTER (
            WHERE direction = 'Outgoing'
              AND fee_status = 'Reported transfer fee'
        ), 0
    ) AS outgoing_transfer_fees_eur,

    COALESCE(
        SUM(loan_fee) FILTER (
            WHERE direction = 'Incoming'
              AND fee_status = 'Reported loan fee'
        ), 0
    ) AS incoming_loan_fees_eur,

    COALESCE(
        SUM(loan_fee) FILTER (
            WHERE direction = 'Outgoing'
              AND fee_status = 'Reported loan fee'
        ), 0
    ) AS outgoing_loan_fees_eur

FROM core.fact_transfers
GROUP BY season
ORDER BY season;
""")

# 2. TOP INCOMING PERMANENT TRANSFERS

top_incoming_transfers_df = read_sql("""
SELECT
    season,
    player_name,
    from_club,
    to_club,
    transfer_fee,
    fee_currency,
    fee_status,
    source_name

FROM core.fact_transfers

WHERE direction = 'Incoming'
  AND fee_status = 'Reported transfer fee'

ORDER BY transfer_fee DESC
LIMIT 15;
""")

# 3. TOP OUTGOING PERMANENT TRANSFERS

top_outgoing_transfers_df = read_sql("""
SELECT
    season,
    player_name,
    from_club,
    to_club,
    transfer_fee,
    fee_currency,
    fee_status,
    source_name

FROM core.fact_transfers

WHERE direction = 'Outgoing'
  AND fee_status = 'Reported transfer fee'

ORDER BY transfer_fee DESC
LIMIT 15;
""")

# 4. TOP LOAN FEES

top_loan_fees_df = read_sql("""
SELECT
    season,
    player_name,
    direction,
    from_club,
    to_club,
    loan_fee,
    fee_currency,
    reported_fee_text

FROM core.fact_transfers

WHERE fee_status = 'Reported loan fee'

ORDER BY loan_fee DESC
LIMIT 15;
""")

# DISPLAY

print("1. SEASONAL TRANSFER FINANCIAL SUMMARY")
display(transfer_financial_summary_df)

print("2. TOP INCOMING TRANSFERS")
display(top_incoming_transfers_df)

print("3. TOP OUTGOING TRANSFERS")
display(top_outgoing_transfers_df)

print("4. TOP LOAN FEES")
display(top_loan_fees_df)

print("PHASE 5.4.3 COMPLETED")

# %%

# ============================================================
# PHASE 5.4.4 — TRANSFER STRATEGY & RECRUITMENT ANALYSIS
# ============================================================

# 1. TOP RECRUITMENT SOURCE CLUBS

recruitment_sources_df = read_sql("""
SELECT
    from_club AS recruitment_source,
    COUNT(*) AS players_acquired,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Permanent'
    ) AS permanent_acquisitions,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Loan'
    ) AS loan_acquisitions,

    COUNT(*) FILTER (
        WHERE fee_status = 'Reported transfer fee'
    ) AS reported_fee_records,

    COALESCE(SUM(transfer_fee) FILTER (
        WHERE fee_status = 'Reported transfer fee'
    ), 0) AS reported_spending_eur,

    COALESCE(SUM(loan_fee) FILTER (
        WHERE fee_status = 'Reported loan fee'
    ), 0) AS reported_loan_fees_eur

FROM core.fact_transfers
WHERE direction = 'Incoming'
GROUP BY from_club
ORDER BY players_acquired DESC, reported_spending_eur DESC
LIMIT 20;
""")

# 2. TOP DESTINATION CLUBS

destination_clubs_df = read_sql("""
SELECT
    to_club AS destination_club,
    COUNT(*) AS players_sent,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Permanent'
    ) AS permanent_departures,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Loan'
    ) AS loan_departures,

    COUNT(*) FILTER (
        WHERE fee_status = 'Reported transfer fee'
    ) AS reported_fee_records,

    COALESCE(SUM(transfer_fee) FILTER (
        WHERE fee_status = 'Reported transfer fee'
    ), 0) AS reported_income_eur,

    COALESCE(SUM(loan_fee) FILTER (
        WHERE fee_status = 'Reported loan fee'
    ), 0) AS reported_loan_income_eur

FROM core.fact_transfers
WHERE direction = 'Outgoing'
GROUP BY to_club
ORDER BY players_sent DESC, reported_income_eur DESC
LIMIT 20;
""")

# 3. TRANSFER STRATEGY DISTRIBUTION

transfer_strategy_df = read_sql("""
SELECT
    direction,
    transfer_type,
    fee_status,

    COUNT(*) AS transfer_records,

    COUNT(*) FILTER (
        WHERE transfer_fee IS NOT NULL
    ) AS populated_transfer_fees,

    COALESCE(SUM(transfer_fee), 0)
        AS reported_transfer_fees_eur,

    COALESCE(SUM(loan_fee), 0)
        AS reported_loan_fees_eur

FROM core.fact_transfers
GROUP BY
    direction,
    transfer_type,
    fee_status

ORDER BY
    direction,
    transfer_records DESC;
""")

# 4. REPEATED LOAN MOVEMENTS BY PLAYER

repeated_loan_players_df = read_sql("""
SELECT
    player_name,

    COUNT(*) FILTER (
        WHERE direction = 'Incoming'
    ) AS incoming_records,

    COUNT(*) FILTER (
        WHERE direction = 'Outgoing'
    ) AS outgoing_records,

    COUNT(*) FILTER (
        WHERE direction = 'Incoming'
          AND transfer_type = 'Loan'
    ) AS incoming_loans,

    COUNT(*) FILTER (
        WHERE direction = 'Outgoing'
          AND transfer_type = 'Loan'
    ) AS outgoing_loans,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Loan'
    ) AS total_loan_records,

    COALESCE(SUM(loan_fee), 0)
        AS total_reported_loan_fees_eur,

    STRING_AGG(
        DISTINCT season,
        ', ' ORDER BY season
    ) AS seasons_involved

FROM core.fact_transfers
GROUP BY player_name

HAVING COUNT(*) FILTER (
    WHERE transfer_type = 'Loan'
) > 1

ORDER BY
    total_loan_records DESC,
    total_reported_loan_fees_eur DESC;
""")

# DISPLAY RESULTS

print("1. RECRUITMENT SOURCE CLUBS")
display(recruitment_sources_df)

print("2. DESTINATION CLUBS")
display(destination_clubs_df)

print("3. TRANSFER STRATEGY DISTRIBUTION")
display(transfer_strategy_df)

print("4. REPEATED LOAN MOVEMENTS")
display(repeated_loan_players_df)

print("PHASE 5.4.4 COMPLETED")

# %%

# ============================================================
# PHASE 5.4.5 — FINAL TRANSFER DATA VALIDATION
# ============================================================

# 1. FINAL QUALITY SUMMARY

transfer_final_quality_df = read_sql("""
WITH duplicate_groups AS (
    SELECT
        season,
        player_name,
        from_club,
        to_club,
        direction,
        transfer_type,
        transfer_fee,
        loan_fee,
        fee_status
    FROM core.fact_transfers
    GROUP BY
        season,
        player_name,
        from_club,
        to_club,
        direction,
        transfer_type,
        transfer_fee,
        loan_fee,
        fee_status
    HAVING COUNT(*) > 1
)

SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE season IS NULL OR TRIM(season) = ''
    ) AS missing_seasons,

    COUNT(*) FILTER (
        WHERE player_name IS NULL OR TRIM(player_name) = ''
    ) AS missing_player_names,

    COUNT(*) FILTER (
        WHERE direction NOT IN ('Incoming', 'Outgoing')
           OR direction IS NULL
    ) AS invalid_directions,

    COUNT(*) FILTER (
        WHERE transfer_type IS NULL
    ) AS missing_transfer_types,

    COUNT(*) FILTER (
        WHERE transfer_fee < 0 OR loan_fee < 0
    ) AS negative_fee_records,

    COUNT(*) FILTER (
        WHERE fee_status = 'Reported transfer fee'
          AND transfer_fee IS NULL
    ) AS missing_reported_transfer_amounts,

    COUNT(*) FILTER (
        WHERE fee_status = 'Reported loan fee'
          AND loan_fee IS NULL
    ) AS missing_reported_loan_amounts,

    (SELECT COUNT(*) FROM duplicate_groups)
        AS duplicate_candidate_groups

FROM core.fact_transfers;
""")

# 2. FINAL SEASONAL RECONCILIATION

transfer_final_season_df = read_sql("""
SELECT
    season,

    COUNT(*) AS total_transfers,

    COUNT(*) FILTER (
        WHERE direction = 'Incoming'
    ) AS incoming_transfers,

    COUNT(*) FILTER (
        WHERE direction = 'Outgoing'
    ) AS outgoing_transfers,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Permanent'
          AND direction = 'Incoming'
    ) AS incoming_permanent,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Permanent'
          AND direction = 'Outgoing'
    ) AS outgoing_permanent,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Loan'
          AND direction = 'Incoming'
    ) AS incoming_loans,

    COUNT(*) FILTER (
        WHERE transfer_type = 'Loan'
          AND direction = 'Outgoing'
    ) AS outgoing_loans,

    COALESCE(SUM(transfer_fee) FILTER (
        WHERE direction = 'Incoming'
          AND fee_status = 'Reported transfer fee'
    ), 0) AS incoming_fees_eur,

    COALESCE(SUM(transfer_fee) FILTER (
        WHERE direction = 'Outgoing'
          AND fee_status = 'Reported transfer fee'
    ), 0) AS outgoing_fees_eur,

    COALESCE(SUM(loan_fee) FILTER (
        WHERE direction = 'Incoming'
    ), 0) AS incoming_loan_fees_eur,

    COALESCE(SUM(loan_fee) FILTER (
        WHERE direction = 'Outgoing'
    ), 0) AS outgoing_loan_fees_eur

FROM core.fact_transfers
GROUP BY season
ORDER BY season;
""")

# 3. DISPLAY

print("FINAL TRANSFER DATA QUALITY")
display(transfer_final_quality_df)

print("FINAL SEASONAL RECONCILIATION")
display(transfer_final_season_df)

print("PHASE 5.4.5 VALIDATION EXECUTED")
