# Real Madrid — Transfer Analysis Report

**Project:** Real Madrid — The Business of Football  
**Coverage:** 2015–16 to 2025–26  
**Evidence:** Phase 5.4 Transfer Intelligence notebook, transfer table reconciliation and project data-quality records.

## 1. Executive overview

The transfer dataset contains 214 transactions across 11 seasons. The Phase 5.4 notebook reconciles all 214 raw transfer records to 214 fact-table records, with 214 matched transfer IDs, no raw records without a fact record, no fact records without a raw record and no duplicate candidate groups in the reported check.

The analysis separates arrivals and departures and distinguishes permanent transfers, loans, free transfers, internal promotions, loan returns and other transaction types. Financial interpretation is constrained by incomplete fee and market-value fields.

## 2. Dataset integrity

| Control | Result |
|---|---:|
| Raw transfer records | 214 |
| Fact transfer records | 214 |
| Matched transfer IDs | 214 |
| Raw records without fact | 0 |
| Fact records without raw | 0 |
| Duplicate raw rows | 0 |
| Duplicate fact rows | 0 |

The final validation output reports no missing player names, seasons, directions or transfer types, no negative fee records and no duplicate candidate groups.

## 3. Seasonal activity

The Phase 5.4 notebook reports the following total transfer activity:

| Season | Total | Incoming | Outgoing |
|---|---:|---:|---:|
| 2015–16 | 24 | 12 | 12 |
| 2016–17 | 17 | 5 | 12 |
| 2017–18 | 14 | 4 | 10 |
| 2018–19 | 27 | 13 | 14 |
| 2019–20 | 37 | 15 | 22 |
| 2020–21 | 22 | 4 | 18 |
| 2021–22 | 10 | 3 | 7 |
| 2022–23 | 20 | 7 | 13 |
| 2023–24 | 15 | 6 | 9 |
| 2024–25 | 15 | 7 | 8 |
| 2025–26 | 13 | 6 | 7 |

The highest recorded activity is 2019–20 with 37 transactions (15 incoming and 22 outgoing). The lowest is 2021–22 with 10 transactions. Counts reflect the supplied transfer-overview classification and should not be interpreted as equivalent to paid permanent signings.

## 4. Recruitment source clubs

The notebook's recruitment-source output identifies Real Madrid Castilla as the largest source with 27 player acquisitions. Other source clubs appearing near the top of the displayed output include Chelsea, Porto and Espanyol, each with four acquisitions. The Castilla count is consistent with the dataset's inclusion of internal promotions; it should not be described as external transfer spending.

## 5. Fees and market-value completeness

The project quality log identifies 91 of 214 transfer rows without a numeric fee in the first-pass dataset. The Phase 5.4 schema/completeness output also shows:
- `market_value_eur`: missing in all 214 rows in that field-level check.
- `loan_fee`: missing in 194 rows.
- `fee_currency`: missing in 111 rows.

The notebook's final validation distinguishes missing reported amounts from invalid data. A reported amount can be present as text even when a numeric fee is not available. Missing or undisclosed amounts must not be converted to zero. Market value must not be estimated from the transfer fee or from general knowledge.

## 6. Transfer-to-player integration

The later Phase 5.6 integration checks report 214 raw records, 214 fact records and 214 unique transfer IDs, with zero duplicate transfer-ID groups and zero raw/fact key mismatches. The cross-reference summary classifies 60 transfers as same-season ID matches, 95 as players existing in another season, and 59 as having no player-season record. This reflects the difference between transaction history and the season-stat population; it is not automatically a data error.

## 7. Interpretation safeguards

- Transfer date precision is limited by the source overview; do not invent exact dates.
- Fee categories must remain distinct: permanent, loan, free, internal promotion, loan return, released and other classifications.
- Missing fee is not zero.
- Market-value data is not populated in the checked table.
- Internal promotions from Castilla are not external purchases.
- Transfer activity counts do not equal net spend or squad cost.
- Provisional player identifiers and name aliases affect cross-table joins.

## 8. Conclusion

The transfer table is strongly reconciled at record/ID level, with 214 of 214 source records represented in the fact table. The dataset supports analysis of movement volume, direction, season patterns, transaction types and recruitment sources. It does not support a complete financial reconstruction of transfer spending because numeric fee, loan-fee and market-value coverage is incomplete.

**Primary evidence:** Phase 5.4 transfer reconciliation, field-completeness and seasonal summary outputs; Phase 5.6 transfer integration validation; Data Quality Log.
