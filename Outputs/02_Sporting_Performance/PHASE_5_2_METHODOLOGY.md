# Phase 5.2 — Sporting Performance Analytics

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
