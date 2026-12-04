# Real Madrid — Financial Performance Report

**Project:** Real Madrid — The Business of Football  
**Coverage:** Financial reporting periods 2015–16 to 2025–26  
**Evidence:** Phase 5.1 financial profiling outputs, Phase 5.5 Financial Analytics notebook, official management reports, 2025–26 budget and official announcement records.

## 1. Executive overview

The financial dataset contains 204 records covering multiple metrics, periods, reporting scopes and data types. The Phase 5.5 work focuses on revenue, operating income, EBITDA, profitability, expenses, equity, debt and cash-related measures, while auditing unit conversion and comparability.

The central interpretation issue is a reporting-perimeter change: financial statements are recorded as club standalone through 2020–21 and consolidated group from 2021–22. The 2025–26 data includes both a consolidated budget and an official results announcement whose entity perimeter is described as metric-specific. These observations must not be treated as one uninterrupted like-for-like series without qualification.

## 2. Financial dataset and scope

The master financial table contains 204 records. The Phase 5.5 quality output reports:
- 204 total records.
- No missing original values.
- No missing EUR-normalised values.
- No non-EUR records in the audited set.
- No unrecognised units.
- No missing classification records.
- 48 negative original values and 48 negative EUR values.
- One zero original value and one zero EUR value.

Negative values are not automatically invalid; expenses, losses and negative finance results may legitimately be negative depending on the metric's definition. They should be interpreted using the metric name and source presentation.

## 3. Reporting perimeter transition

| Reporting period | Entity scope recorded |
|---|---|
| 2015–16 to 2020–21 | Club standalone |
| 2021–22 to 2024–25 | Consolidated group |
| 2025–26 | Consolidated group budget; announcement includes metric-specific club/group perimeter |

This transition is a structural break in the reporting basis. A time-series chart spanning 2020–21 and 2021–22 should disclose the change and avoid implying that every metric is directly comparable across it.

## 4. Metric coverage

The Phase 5.5 comparability output identifies several metrics spanning ten reporting periods from 2015–16 to 2024–25, including:
- EBITDA
- Broadcasting revenue
- Marketing revenue
- Net profit after tax
- Operating income before disposals
- Operating profit
- Other operating income
- Personnel expenses
- Profit before tax
- Revenue total from reported components
- Stadium and membership revenue
- Depreciation and amortisation
- Income tax expense
- Net finance income/expense

The presence of ten reporting periods does not mean that every metric is identical in definition, scope or accounting presentation in every period. Each series should retain its source metric name and comparability note.

## 5. Budgets versus actuals and announcements

The project includes official management reports and financial statements for historical years, a 2025–26 budget, and a 2025–26 official results announcement. These source types are not interchangeable:
- Historical financial statements provide reported actuals for their stated entity and period.
- Budget records are planned/forecast values, not actual results.
- An official announcement summary is not automatically equivalent to a complete audited annual financial statement set.

The 2025–26 announcement includes metrics such as EBITDA and cash/debt-related measures, but its scope is explicitly metric-specific in the project data. The budget also contains sports-segment breakdowns. Do not merge those segment values into club-wide totals without preserving segment and perimeter definitions.

## 6. Revenue and expense interpretation

The project records revenue components including broadcasting, international/friendly activity, marketing and stadium/membership. Marketing revenue is not consistently split into sponsorship and merchandising as separate numerical series in the supplied source documents. Do not manufacture a split.

Personnel expenses, cost of sales, operating expenses, depreciation/amortisation, finance items and tax measures should be analysed as separate accounting concepts. EBITDA, operating profit, profit before tax and net profit after tax are not interchangeable indicators.

## 7. Recommended Power BI treatment

- Include reporting period, entity scope, data type, segment and unit context in the model.
- Use separate actual and budget series or clearly differentiated legend labels.
- Mark the 2020–21 / 2021–22 reporting-basis transition.
- Use only compatible metric definitions for year-over-year comparisons.
- Do not sum mixed periods, scopes or segments.
- Show source-document references and comparability notes in tooltips or supporting documentation.
- Treat 2025–26 announcement and budget records as separate categories.

## 8. Limitations

- Financial scope changes from standalone club to consolidated group.
- The 2025–26 announcement uses a metric-specific perimeter.
- The 2025–26 budget is not an actual result.
- Revenue categories are not uniformly disaggregated.
- Some source presentation/rounding differences are documented in the quality log.
- The complete audited annual statement set for 2025–26 was not part of the supplied source inventory at the time of this report.

## 9. Conclusion

The 204-record financial dataset supports structured analysis of historical financial performance and the 2025–26 budget/announcement, provided that scope, data type, metric definition and unit are preserved. The most important control is to disclose the transition from standalone club reporting to consolidated group reporting and to avoid combining actuals, budgets and announcements as though they were equivalent.

**Primary evidence:** Phase 5.1 financial scope/period profiling outputs, Phase 5.5 Financial Analytics notebook, official annual management reports, 2025–26 budget, official results announcement and Data Quality Log.
