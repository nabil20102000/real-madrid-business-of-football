# Real Madrid — Player Performance Report

**Project:** Real Madrid — The Business of Football  
**Coverage:** 2015–16 baseline; 2016–17 to 2025–26 main seasons  
**Evidence:** Phase 5.3 Player Analytics notebook outputs and Phase 4.16 master dataset inventory.

## 1. Executive overview

The player analysis is built around season-level and competition-level aggregates. The database contains 386 player-season records, 343 player-competition records, 157 player dimension records and 159 player-name alias crosswalk records. The player-season table covers 11 seasons and 136 distinct players.

The project does not contain individual player-by-match performance records: `fact_player_match_stats` contains zero rows. Consequently, this report describes season and competition aggregates, not match-by-match player performance.

## 2. Dataset coverage

| Table | Records |
|---|---:|
| `dim_player` | 157 |
| `fact_player_season_stats` | 386 |
| `fact_player_competition_stats` | 343 |
| `fact_player_match_stats` | 0 |
| `player_name_alias_crosswalk` | 159 |
| `v_player_season_summary` | 386 |

The 386 player-season records cover 136 distinct players across 11 seasons. The alias crosswalk supports matching name variants across sources; the project-generated `RMPLR-*` identifiers are provisional name-derived keys and are not official external player identifiers.

## 3. Player-season quality profile

The Phase 5.3 quality check reports:
- 386 total player-season records.
- 136 unique players.
- 11 unique seasons.
- 386 unique player-season pairs.
- No missing player IDs, player names or positions.
- 63 records with zero appearances.
- The same 63 zero-appearance records have missing minutes, goals, assists and goal contributions.
- No negative metric records in the reported quality check.

The 63 zero-appearance rows should be treated as roster/season membership records with no recorded playing contribution, not as missing evidence of poor performance. Rate calculations should be based on active records with valid minutes.

## 4. Per-90 metrics and validation

The notebook validates nineties and per-90 calculations for active player-season records. It reports 323 active records and no missing nineties, goals-per-90, assists-per-90 or goal-contributions-per-90 values. The validation output also flags mismatches in selected calculated fields, including nineties, assists per 90, contributions per 90 and contribution totals. These flagged mismatches should be reviewed before publishing precise player-efficiency rankings.

The report therefore recommends treating the notebook's validated source fields as the basis for comparisons and not assuming every derived total is error-free simply because the record passed basic completeness checks.

## 5. Appropriate analytical questions

The available season and competition aggregates support analysis of:
- Appearances, starts and minutes by player and season.
- Goals, assists and goal contributions where supplied.
- Goals, assists and contributions per 90 minutes where minutes are valid.
- Position/role comparisons, with care around players listed in multiple positions.
- Season-to-season player output and contribution trends.
- Competition splits where coverage exists.

The supplied dashboard handoff describes the Player Analytics page as completed, with top scorers, assist providers, goal contributions, a player slicer, season trend, position comparison, efficiency scatter and goal-contribution-efficiency visual.

## 6. Interpretation safeguards

1. Do not call the dataset player-match data; it is player-season and player-competition aggregate data.
2. Do not treat zero-appearance rows as played-player performance.
3. Do not calculate per-90 values where minutes are zero or missing.
4. Player keys are provisional and may require alias/collision review.
5. Competition-level coverage is partial; absence of a competition record does not prove a player did not participate.
6. A position field may contain combined roles and should not be forced into a single role without a documented rule.
7. Rankings should state the season/competition scope and eligibility filter.

## 7. Conclusion

The project has a substantial player-season foundation: 386 records across 11 seasons and 136 players, plus 343 player-competition aggregates. It supports longitudinal player analysis, but not individual match-by-match tracking. The most important next quality-control priority is reviewing the notebook's flagged derived-metric mismatches and documenting the provisional player identity process.

**Primary evidence:** Phase 5.3 Player Analytics notebook, player-season quality and coverage outputs, player table counts and the Phase 5.7 dashboard handoff.
