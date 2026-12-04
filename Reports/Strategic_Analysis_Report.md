# Real Madrid — Strategic Analysis Report

**Project:** Real Madrid — The Business of Football  
**Evidence:** Phase 5.6 Strategic Synthesis notebook, Phase 5.2 sporting outputs, Phase 5.3 player data, Phase 5.4 transfer analysis, Phase 5.5 financial analysis and Phase 5.7 dashboard handoff.

## 1. Purpose and analytical framing

This report brings together the project's sporting, player, transfer and financial workstreams. It is a descriptive synthesis of the available evidence, not a causal evaluation of management decisions. The project data can identify patterns and relationships, but it cannot by itself prove that a particular transfer or financial decision caused a sporting outcome.

## 2. Sporting baseline

The Phase 5.2 eligible-match population contains 630 played matches, with 420 wins, 106 draws and 104 losses (66.67% wins), 1,399 goals scored and 652 conceded (+747 goal difference). Home win percentage is 71.94% across 310 matches, compared with 61.39% across 316 away matches. These figures establish a strong descriptive sporting baseline.

## 3. Player evidence

The player dataset contains 386 player-season records across 11 seasons and 136 distinct players, plus 343 player-competition records. There are 63 zero-appearance records and 323 active records in the reported per-90 validation population. The player-match fact has zero records, so the project cannot support individual player match-by-match impact analysis. Player identifiers are provisional name-derived keys.

The strongest defensible player conclusions should therefore be based on season aggregates, minutes, appearances, goals, assists and supported per-90 measures, with the notebook's flagged derived-metric mismatches reviewed before publishing rankings.

## 4. Transfer and squad movement evidence

The transfer dataset contains 214 transactions. Raw-to-fact reconciliation matched all 214 transfer IDs with no duplicate candidate groups in the notebook's validation. Activity peaked in 2019–20 at 37 transactions and was lowest in 2021–22 at 10. The recruitment-source output identifies Real Madrid Castilla as the largest source with 27 acquisitions.

This activity data is useful for describing squad movement and recruitment channels. It is not a complete spend dataset: the project quality log reports 91 transfer rows without numeric fees, and the Phase 5.4 field profile shows market value missing across all 214 records. Consequently, net spend, cost-per-performance and transfer return-on-investment claims are not supported comprehensively.

## 5. Financial context

The financial table contains 204 records and multiple accounting metrics. The project records standalone club reporting through 2020–21 and consolidated group reporting from 2021–22. The 2025–26 budget and official results announcement have different data types and, for the announcement, a metric-specific reporting perimeter.

Financial and sporting trends can be placed side by side as context, but a direct correlation across periods requires consistent definitions and reporting scope. Budgets must not be treated as realised results.

## 6. Cross-domain interpretation

### 6.1 Sporting success and financial capacity

The project can compare sporting indicators with selected financial measures over overlapping periods. The reporting-perimeter transition and variation in metric definitions must be disclosed. Any apparent relationship is descriptive and may reflect many unmeasured factors.

### 6.2 Recruitment and sporting output

Transfer arrivals, departures and player-season aggregates can be compared at season level where identity matching is reliable. However, the 59 transfer records classified as having no player-season record in the Phase 5.6 integration output, and the use of provisional player keys, mean that unmatched rows require interpretation rather than automatic exclusion. The 95 players existing in another season are not same-season joins.

### 6.3 Academy pathway

The 27 Castilla-sourced acquisitions in the transfer analysis indicate that internal promotions form a material category in the supplied transfer register. They should be analysed separately from external permanent signings and loans. The count is a transfer-source classification, not a measure of academy success or minutes contributed.

### 6.4 Squad depth and player utilisation

Player-season aggregates can describe appearances and minutes by player and season. The 63 zero-appearance records are retained in the source data and should be distinguished from active contributors. Without individual player-match data, the project cannot reliably evaluate game-by-game selection, tactical role changes or match-specific contribution.

## 7. Strategic questions the project can answer

- How did match outcomes and goal production vary by season, competition and venue?
- Which players contributed most in the available season-level statistics?
- How did incoming and outgoing transfer volumes change by season?
- What share of recorded acquisitions came through internal promotion?
- Which financial metrics are available over the historical reporting periods?
- Where do sporting, transfer and financial patterns overlap in time?

## 8. Questions not yet supported

- A causal estimate of transfer spending on wins or trophies.
- A complete transfer return-on-investment calculation.
- Match-by-match player impact or tactical contribution.
- Fully like-for-like financial trend comparisons across the reporting-scope transition.
- A complete decomposition of sponsorship versus merchandising revenue.
- A definitive player identity match across all external sources without further alias validation.

## 9. Recommended strategic priorities

1. Preserve the separation between external transfers, loans, internal promotions and other movement types.
2. Improve player identity resolution with authoritative external IDs and a reviewed alias map.
3. Add a comprehensive player-match source if match-level player impact is a future objective.
4. Retain reporting scope and data type as first-class financial dimensions.
5. Build cross-domain measures only after defining consistent populations, time periods and metric denominators.
6. Present association as association; do not imply causation without a suitable research design.

## 10. Conclusion

The project provides an integrated descriptive foundation across sporting results, player season output, transfer movement and club/group financial records. Its strongest conclusions are those that stay within the measured populations and clearly disclose limitations. The main barriers to deeper strategic attribution are incomplete transfer financial data, provisional player identities, absence of player-match records and the financial reporting-basis transition.

**Primary evidence:** Phase 5.2 outputs, Phase 5.3 Player Analytics notebook, Phase 5.4 Transfer Intelligence notebook, Phase 5.5 Financial Analytics notebook, Phase 5.6 Strategic Synthesis notebook and Phase 5.7 dashboard handoff.
