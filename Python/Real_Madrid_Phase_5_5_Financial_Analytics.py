# Auto-exported from the corresponding Jupyter notebook.
# Source notebook: Notebooks/Real_Madrid_Phase_5_5_Financial_Analytics.ipynb
# Cell structure is preserved using Jupyter-style # %% markers.
# Notebook outputs are not executable source and are not included.

# %%

# PHASE 5.5.1 — DATABASE CONNECTION

!pip -q install sqlalchemy psycopg2-binary pandas

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from getpass import getpass

# Enter Neon connection string securely
DATABASE_URL = getpass("Enter Neon PostgreSQL connection string: ").strip()

# Use psycopg2 explicitly
db_url = make_url(DATABASE_URL)

if db_url.drivername in ("postgresql", "postgres"):
    db_url = db_url.set(drivername="postgresql+psycopg2")

connect_args = {}
if not db_url.query.get("sslmode"):
    connect_args["sslmode"] = "require"

engine = create_engine(
    db_url,
    pool_pre_ping=True,
    connect_args=connect_args
)

# Read-only SQL helper
def read_sql(sql):
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        conn.exec_driver_sql("SET statement_timeout = '90s'")
        return pd.read_sql_query(text(sql), conn)

# Verify database
database_check = read_sql("""
SELECT
    current_database() AS database_name,
    version() AS postgres_version;
""")

display(database_check)

print("read_sql available:", callable(read_sql))
print("Database engine available:", engine is not None)

# %%

# PHASE 5.5.1 — FINANCIAL TABLE INVENTORY

financial_inventory_df = read_sql("""
SELECT
    c.table_schema,
    c.table_name,
    t.table_type,
    COUNT(*) FILTER (
        WHERE c.column_name ~*
        '(revenue|turnover|income|ebitda|profit|equity|debt|cash|asset|liabilit|financial|fiscal|reporting|currency|unit|amount|metric|value|segment|scope)'
    ) AS relevant_column_count,
    STRING_AGG(
        c.column_name || ' (' || c.data_type || ')',
        ', ' ORDER BY c.ordinal_position
    ) FILTER (
        WHERE c.column_name ~*
        '(revenue|turnover|income|ebitda|profit|equity|debt|cash|asset|liabilit|financial|fiscal|reporting|currency|unit|amount|metric|value|segment|scope)'
    ) AS relevant_columns
FROM information_schema.columns c
JOIN information_schema.tables t
    ON c.table_schema = t.table_schema
    AND c.table_name = t.table_name
WHERE c.table_schema NOT IN ('information_schema', 'pg_catalog')
  AND (
      c.table_name ~*
      '(financial|finance|revenue|accounting)'
      OR c.column_name ~*
      '(revenue|turnover|income|ebitda|profit|equity|debt|cash|asset|liabilit|financial|fiscal|reporting|currency|unit|amount|metric|value|segment|scope)'
  )
GROUP BY
    c.table_schema,
    c.table_name,
    t.table_type
ORDER BY
    c.table_schema,
    c.table_name;
""")

display(financial_inventory_df)

print("Candidate financial database objects:",
      len(financial_inventory_df))

# %%

# PHASE 5.5.1 — FINANCIAL SCHEMA INSPECTION

financial_schema_df = read_sql("""
SELECT
    table_schema,
    table_name,
    ordinal_position,
    column_name,
    data_type,
    is_nullable
FROM information_schema.columns
WHERE (table_schema, table_name) IN (
    ('raw', 'real_madrid_financials'),
    ('core', 'fact_financials'),
    ('core', 'v_financial_metrics')
)
ORDER BY
    table_schema,
    table_name,
    ordinal_position;
""")

display(financial_schema_df)

print("Total financial columns:", len(financial_schema_df))

# %%

# PHASE 5.5.1 — FINANCIAL RECORD INVENTORY

financial_counts_df = read_sql("""
SELECT 'raw.real_madrid_financials' AS table_name,
       COUNT(*) AS total_records
FROM raw.real_madrid_financials

UNION ALL

SELECT 'core.fact_financials',
       COUNT(*)
FROM core.fact_financials

UNION ALL

SELECT 'core.v_financial_metrics',
       COUNT(*)
FROM core.v_financial_metrics;
""")

display(financial_counts_df)

# %%

# PHASE 5.5.1 — SOURCE DATA PREVIEW

financial_source_preview_df = read_sql("""
SELECT *
FROM raw.real_madrid_financials
LIMIT 20;
""")

display(financial_source_preview_df)

# %%

# PHASE 5.5.2 — REPORTING PERIOD PROFILE

financial_period_profile_df = read_sql("""
SELECT
    reporting_period,
    COUNT(*) AS total_records,
    COUNT(DISTINCT metric_name) AS unique_metrics,
    COUNT(DISTINCT entity_scope) AS entity_scopes,
    STRING_AGG(DISTINCT entity_scope, ', ') AS reporting_bases,
    COUNT(DISTINCT currency) AS currencies,
    COUNT(DISTINCT original_unit) AS original_units,
    COUNT(*) FILTER (
        WHERE value_original IS NULL
    ) AS missing_original_values,
    COUNT(*) FILTER (
        WHERE value_eur_million IS NULL
    ) AS missing_eur_values
FROM core.fact_financials
GROUP BY reporting_period
ORDER BY reporting_period;
""")

display(financial_period_profile_df)

# %%

# PHASE 5.5.2 — FINANCIAL METRIC INVENTORY

financial_metric_profile_df = read_sql("""
SELECT
    metric_name,
    COUNT(*) AS total_records,
    COUNT(DISTINCT reporting_period) AS reporting_periods,
    MIN(reporting_period) AS first_period,
    MAX(reporting_period) AS last_period,
    STRING_AGG(DISTINCT original_unit, ', ') AS original_units,
    STRING_AGG(DISTINCT currency, ', ') AS currencies,
    STRING_AGG(DISTINCT entity_scope, ', ') AS entity_scopes,
    STRING_AGG(DISTINCT data_type, ', ') AS data_types,
    COUNT(*) FILTER (
        WHERE value_original IS NULL
    ) AS missing_values
FROM core.fact_financials
GROUP BY metric_name
ORDER BY metric_name;
""")

display(financial_metric_profile_df)

# %%

# PHASE 5.5.2 — FINANCIAL DATA CLASSIFICATION

financial_classification_df = read_sql("""
SELECT
    entity_scope,
    data_type,
    currency,
    original_unit,
    COUNT(*) AS total_records,
    COUNT(DISTINCT reporting_period) AS reporting_periods,
    COUNT(DISTINCT metric_name) AS unique_metrics
FROM core.fact_financials
GROUP BY
    entity_scope,
    data_type,
    currency,
    original_unit
ORDER BY
    entity_scope,
    data_type,
    original_unit;
""")

display(financial_classification_df)

# %%

# PHASE 5.5.2 — DUPLICATE RECORD DETECTION

financial_duplicates_df = read_sql("""
SELECT
    reporting_period,
    metric_name,
    segment,
    entity_scope,
    data_type,
    COUNT(*) AS duplicate_count
FROM core.fact_financials
GROUP BY
    reporting_period,
    metric_name,
    segment,
    entity_scope,
    data_type
HAVING COUNT(*) > 1
ORDER BY
    reporting_period,
    metric_name;
""")

display(financial_duplicates_df)

print(
    "Duplicate candidate groups:",
    len(financial_duplicates_df)
)

# %%

# PHASE 5.5.3 — RAW-TO-FACT FINANCIAL RECONCILIATION

financial_reconciliation_cte = """
WITH raw AS (
    SELECT
        r.*,

        CASE
            WHEN BTRIM(value_original) ~
                '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'
            THEN BTRIM(value_original)::numeric
        END AS raw_value_original,

        CASE
            WHEN BTRIM(value_eur_million) ~
                '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'
            THEN BTRIM(value_eur_million)::numeric
        END AS raw_value_eur,

        CASE
            WHEN BTRIM(source_pdf_page) ~
                '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'
            THEN BTRIM(source_pdf_page)::numeric
        END AS raw_page_number,

        (
            (
                NULLIF(BTRIM(value_original), '') IS NOT NULL
                AND BTRIM(value_original) !~
                    '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'
            )
            OR
            (
                NULLIF(BTRIM(value_eur_million), '') IS NOT NULL
                AND BTRIM(value_eur_million) !~
                    '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'
            )
            OR
            (
                NULLIF(BTRIM(source_pdf_page), '') IS NOT NULL
                AND BTRIM(source_pdf_page) !~
                    '^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)$'
            )
        ) AS has_invalid_numeric

    FROM raw.real_madrid_financials r
),

fact AS (
    SELECT *
    FROM core.fact_financials
),

joined AS (
    SELECT
        COALESCE(r.reporting_period, f.reporting_period)
            AS reporting_period,

        COALESCE(r.metric_name, f.metric_name)
            AS metric_name,

        COALESCE(r.segment, f.segment)
            AS segment,

        COALESCE(r.entity_scope, f.entity_scope)
            AS entity_scope,

        COALESCE(r.data_type, f.data_type)
            AS data_type,

        CASE
            WHEN r.reporting_period IS NULL THEN 'FACT_ONLY'
            WHEN f.financial_row_id IS NULL THEN 'RAW_ONLY'
            ELSE 'MATCHED'
        END AS record_status,

        r.has_invalid_numeric,

        r.raw_value_original,
        f.value_original AS fact_value_original,

        r.original_unit AS raw_original_unit,
        f.original_unit AS fact_original_unit,

        r.raw_value_eur,
        f.value_eur_million AS fact_value_eur,

        r.currency AS raw_currency,
        f.currency AS fact_currency,

        r.source_document AS raw_source_document,
        f.source_document AS fact_source_document,

        r.raw_page_number,
        f.source_pdf_page::numeric AS fact_page_number,

        r.source_note AS raw_source_note,
        f.source_note AS fact_source_note,

        r.source_page_reference AS raw_page_reference,
        f.source_page_reference AS fact_page_reference,

        r.comparability_note AS raw_comparability_note,
        f.comparability_note AS fact_comparability_note

    FROM raw r

    FULL OUTER JOIN fact f
        ON r.reporting_period = f.reporting_period
        AND r.metric_name = f.metric_name
        AND r.segment IS NOT DISTINCT FROM f.segment
        AND r.entity_scope = f.entity_scope
        AND r.data_type = f.data_type
),

checks AS (
    SELECT
        *,
        ARRAY_REMOVE(ARRAY[

            CASE WHEN raw_value_original
                IS DISTINCT FROM fact_value_original
                THEN 'value_original' END,

            CASE WHEN raw_original_unit
                IS DISTINCT FROM fact_original_unit
                THEN 'original_unit' END,

            CASE WHEN raw_value_eur
                IS DISTINCT FROM fact_value_eur
                THEN 'value_eur_million' END,

            CASE WHEN raw_currency
                IS DISTINCT FROM fact_currency
                THEN 'currency' END,

            CASE WHEN raw_source_document
                IS DISTINCT FROM fact_source_document
                THEN 'source_document' END,

            CASE WHEN raw_page_number
                IS DISTINCT FROM fact_page_number
                THEN 'source_pdf_page' END,

            CASE WHEN raw_source_note
                IS DISTINCT FROM fact_source_note
                THEN 'source_note' END,

            CASE WHEN raw_page_reference
                IS DISTINCT FROM fact_page_reference
                THEN 'source_page_reference' END,

            CASE WHEN raw_comparability_note
                IS DISTINCT FROM fact_comparability_note
                THEN 'comparability_note' END

        ], NULL::text) AS discrepancy_fields

    FROM joined
)
"""

financial_reconciliation_summary_df = read_sql(
    financial_reconciliation_cte + """
    SELECT
        (SELECT COUNT(*)
         FROM raw) AS raw_records,

        (SELECT COUNT(*)
         FROM fact) AS fact_records,

        COUNT(*) FILTER (
            WHERE record_status = 'MATCHED'
        ) AS matched_records,

        COUNT(*) FILTER (
            WHERE record_status = 'RAW_ONLY'
        ) AS raw_without_fact,

        COUNT(*) FILTER (
            WHERE record_status = 'FACT_ONLY'
        ) AS fact_without_raw,

        COUNT(*) FILTER (
            WHERE record_status = 'MATCHED'
            AND CARDINALITY(discrepancy_fields) > 0
        ) AS matched_records_with_discrepancies,

        (SELECT COUNT(*)
         FROM raw
         WHERE has_invalid_numeric
        ) AS invalid_raw_numeric_records

    FROM checks;
    """
)

display(financial_reconciliation_summary_df)

# %%

# PHASE 5.5.3 — FIELD-LEVEL DISCREPANCY REPORT

financial_reconciliation_details_df = read_sql(
    financial_reconciliation_cte + """
    SELECT
        reporting_period,
        metric_name,
        segment,
        entity_scope,
        data_type,
        record_status,
        discrepancy_fields
    FROM checks
    WHERE
        record_status <> 'MATCHED'
        OR CARDINALITY(discrepancy_fields) > 0
        OR has_invalid_numeric = TRUE
    ORDER BY
        reporting_period,
        metric_name;
    """
)

display(financial_reconciliation_details_df)

print(
    "Financial reconciliation exceptions:",
    len(financial_reconciliation_details_df)
)

# %%

# PHASE 5.5.4.1 — EUR CONVERSION VALIDATION

financial_conversion_df = read_sql("""
WITH calculated AS (
    SELECT
        reporting_period,
        metric_name,
        original_unit,
        value_original,
        value_eur_million,

        CASE
            WHEN original_unit = 'EUR_thousand'
                THEN value_original / 1000.0

            WHEN original_unit = 'EUR_million'
                THEN value_original

            ELSE NULL
        END AS expected_eur_million

    FROM core.fact_financials
)

SELECT
    *,
    value_eur_million - expected_eur_million
        AS conversion_difference,

    CASE
        WHEN expected_eur_million IS NULL
            THEN 'UNRECOGNIZED UNIT'

        WHEN ABS(
            value_eur_million - expected_eur_million
        ) <= 0.000001
            THEN 'PASS'

        ELSE 'CONVERSION MISMATCH'
    END AS validation_status

FROM calculated
ORDER BY reporting_period, metric_name;
""")

display(financial_conversion_df)

print(
    "Conversion exceptions:",
    len(financial_conversion_df[
        financial_conversion_df["validation_status"] != "PASS"
    ])
)

# %%

# PHASE 5.5.4.2 — NEGATIVE AND ZERO VALUE ANALYSIS

financial_sign_analysis_df = read_sql("""
SELECT
    metric_name,
    data_type,
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE value_eur_million < 0
    ) AS negative_records,

    COUNT(*) FILTER (
        WHERE value_eur_million = 0
    ) AS zero_records,

    COUNT(*) FILTER (
        WHERE value_eur_million > 0
    ) AS positive_records,

    MIN(value_eur_million) AS minimum_value,
    MAX(value_eur_million) AS maximum_value,
    AVG(value_eur_million) AS average_value

FROM core.fact_financials

GROUP BY
    metric_name,
    data_type

ORDER BY
    metric_name,
    data_type;
""")

display(financial_sign_analysis_df)

# %%

# PHASE 5.5.4.3 — REVENUE COMPONENT RECONCILIATION

financial_revenue_reconciliation_df = read_sql("""
WITH revenue AS (
    SELECT
        reporting_period,
        segment,
        entity_scope,
        data_type,

        MAX(value_eur_million) FILTER (
            WHERE metric_name = 'broadcasting_revenue'
        ) AS broadcasting_revenue,

        MAX(value_eur_million) FILTER (
            WHERE metric_name = 'international_friendly_revenue'
        ) AS international_friendly_revenue,

        MAX(value_eur_million) FILTER (
            WHERE metric_name = 'marketing_revenue'
        ) AS marketing_revenue,

        MAX(value_eur_million) FILTER (
            WHERE metric_name = 'stadium_membership_revenue'
        ) AS stadium_membership_revenue,

        MAX(value_eur_million) FILTER (
            WHERE metric_name = 'revenue_total_reported_components'
        ) AS reported_revenue_total,

        COUNT(*) FILTER (
            WHERE metric_name IN (
                'broadcasting_revenue',
                'international_friendly_revenue',
                'marketing_revenue',
                'stadium_membership_revenue'
            )
        ) AS available_components

    FROM core.fact_financials

    WHERE metric_name IN (
        'broadcasting_revenue',
        'international_friendly_revenue',
        'marketing_revenue',
        'stadium_membership_revenue',
        'revenue_total_reported_components'
    )

    GROUP BY
        reporting_period,
        segment,
        entity_scope,
        data_type
),

calculated AS (
    SELECT
        *,
        COALESCE(broadcasting_revenue, 0)
        + COALESCE(international_friendly_revenue, 0)
        + COALESCE(marketing_revenue, 0)
        + COALESCE(stadium_membership_revenue, 0)
            AS calculated_revenue_total

    FROM revenue
)

SELECT
    *,
    calculated_revenue_total - reported_revenue_total
        AS revenue_difference,

    CASE
        WHEN reported_revenue_total IS NULL
            THEN 'NO REPORTED TOTAL'

        WHEN available_components <> 4
            THEN 'INCOMPLETE COMPONENTS'

        WHEN ABS(
            calculated_revenue_total - reported_revenue_total
        ) <= 0.001
            THEN 'RECONCILED'

        ELSE 'REQUIRES INVESTIGATION'
    END AS reconciliation_status

FROM calculated

ORDER BY reporting_period, data_type;
""")

display(financial_revenue_reconciliation_df)

# %%

# PHASE 5.5.4.4 — FINANCIAL INTEGRITY SUMMARY

financial_integrity_summary_df = read_sql("""
SELECT
    COUNT(*) AS total_records,

    COUNT(*) FILTER (
        WHERE value_original IS NULL
    ) AS missing_original_values,

    COUNT(*) FILTER (
        WHERE value_eur_million IS NULL
    ) AS missing_eur_values,

    COUNT(*) FILTER (
        WHERE currency <> 'EUR'
    ) AS non_eur_records,

    COUNT(*) FILTER (
        WHERE original_unit NOT IN (
            'EUR_thousand',
            'EUR_million'
        )
    ) AS unrecognized_units,

    COUNT(*) FILTER (
        WHERE value_original < 0
    ) AS negative_original_values,

    COUNT(*) FILTER (
        WHERE value_eur_million < 0
    ) AS negative_eur_values,

    COUNT(*) FILTER (
        WHERE value_original = 0
    ) AS zero_original_values,

    COUNT(*) FILTER (
        WHERE value_eur_million = 0
    ) AS zero_eur_values,

    COUNT(*) FILTER (
        WHERE reporting_period IS NULL
        OR metric_name IS NULL
        OR entity_scope IS NULL
        OR data_type IS NULL
    ) AS missing_classification_records

FROM core.fact_financials;
""")

display(financial_integrity_summary_df)

# %%

# PHASE 5.5.5.1 — REPORTING FRAMEWORK AUDIT

financial_reporting_framework_df = read_sql("""
SELECT
    reporting_period,
    entity_scope,
    data_type,

    COUNT(*) AS total_records,

    COUNT(DISTINCT metric_name)
        AS unique_metrics,

    COUNT(DISTINCT segment)
        AS unique_segments,

    COUNT(*) FILTER (
        WHERE segment IS NOT NULL
    ) AS segmented_records,

    COUNT(*) FILTER (
        WHERE comparability_note IS NOT NULL
    ) AS records_with_comparability_notes

FROM core.fact_financials

GROUP BY
    reporting_period,
    entity_scope,
    data_type

ORDER BY
    reporting_period,
    entity_scope,
    data_type;
""")

display(financial_reporting_framework_df)

# %%

# PHASE 5.5.5.2 — ACTUAL METRIC COMPARABILITY

financial_metric_comparability_df = read_sql("""
SELECT
    metric_name,

    COUNT(DISTINCT reporting_period)
        AS reporting_periods,

    MIN(reporting_period)
        AS first_reporting_period,

    MAX(reporting_period)
        AS last_reporting_period,

    COUNT(DISTINCT entity_scope)
        AS reporting_scope_count,

    STRING_AGG(
        DISTINCT entity_scope,
        ' | '
    ) AS reporting_scopes,

    COUNT(*) AS total_records,

    COUNT(DISTINCT segment)
        AS segment_count

FROM core.fact_financials

WHERE data_type = 'Actual'

GROUP BY metric_name

ORDER BY
    reporting_scope_count DESC,
    metric_name;
""")

display(financial_metric_comparability_df)

# %%

# PHASE 5.5.5.3 — REPORTING BASIS TRANSITION

financial_basis_transition_df = read_sql("""
SELECT
    reporting_period,
    metric_name,
    segment,
    entity_scope,
    data_type,
    value_eur_million,
    comparability_note,
    source_document

FROM core.fact_financials

WHERE reporting_period IN (
    '2020-21',
    '2021-22',
    '2025-26'
)

ORDER BY
    metric_name,
    reporting_period,
    data_type,
    segment;
""")

display(financial_basis_transition_df)

# %%

# PHASE 5.5.5.4 — 2025-26 ANNOUNCEMENT VS BUDGET

financial_announcement_budget_df = read_sql("""
WITH announcement AS (
    SELECT
        metric_name,
        COUNT(*) AS announcement_records,
        STRING_AGG(DISTINCT entity_scope, ' | ') AS announcement_scope,
        STRING_AGG(
            DISTINCT value_eur_million::text,
            ' | '
        ) AS announcement_values
    FROM core.fact_financials
    WHERE reporting_period = '2025-26'
      AND data_type = 'Actual announcement'
    GROUP BY metric_name
),

budget AS (
    SELECT
        metric_name,
        COUNT(*) AS budget_records,
        STRING_AGG(DISTINCT entity_scope, ' | ') AS budget_scope,
        STRING_AGG(
            DISTINCT value_eur_million::text,
            ' | '
        ) AS budget_values
    FROM core.fact_financials
    WHERE reporting_period = '2025-26'
      AND data_type = 'Budget'
    GROUP BY metric_name
)

SELECT
    COALESCE(a.metric_name, b.metric_name) AS metric_name,
    a.announcement_records,
    a.announcement_scope,
    a.announcement_values,
    b.budget_records,
    b.budget_scope,
    b.budget_values,

    CASE
        WHEN a.metric_name IS NULL THEN 'BUDGET ONLY'
        WHEN b.metric_name IS NULL THEN 'ANNOUNCEMENT ONLY'
        ELSE 'BOTH AVAILABLE - REVIEW SCOPE'
    END AS comparison_status

FROM announcement a
FULL OUTER JOIN budget b
    ON a.metric_name = b.metric_name

ORDER BY metric_name;
""")

display(financial_announcement_budget_df)

# %%

# PHASE 5.5.5.5 — BUDGET SEGMENTATION AUDIT

financial_budget_segmentation_df = read_sql("""
SELECT
    metric_name,
    segment,
    entity_scope,
    value_original,
    original_unit,
    value_eur_million,
    comparability_note,
    source_document

FROM core.fact_financials

WHERE reporting_period = '2025-26'
  AND data_type = 'Budget'

ORDER BY
    metric_name,
    segment;
""")

display(financial_budget_segmentation_df)
