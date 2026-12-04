# Real Madrid — Sporting Performance Report

**Project:** Real Madrid — The Business of Football  
**Coverage:** 2015–16 baseline; main seasons 2016–17 to 2025–26  
**Evidence:** Phase 5.2 Sporting Performance outputs, methodology and database validation outputs.

## 1. Executive overview

The Phase 5.2 analysis contains 630 eligible played matches. Across those matches Real Madrid recorded 420 wins, 106 draws and 104 losses, a 66.67% win rate. The team scored 1,399 goals and conceded 652, producing a +747 goal difference. The analysis also separates match results from penalty-shootout decisions and distinguishes detailed team match logs from result-only records.

## 2. Overall results

| Measure | Result |
|---|---:|
| Eligible played matches | 630 |
| Wins | 420 |
| Draws | 106 |
| Losses | 104 |
| Win percentage | 66.67% |
| Goals scored | 1,399 |
| Goals conceded | 652 |
| Goal difference | +747 |
| Goals scored per match | 2.221 |
| Goals conceded per match | 1.035 |
| Clean sheets | 225 |

The eligible-match population excludes the cancelled fixture from score-based match KPIs. The underlying match table contains 631 records: 630 played and one cancelled.

## 3. Venue performance

| Venue | Matches | Wins | Draws | Losses | Win % | Goals for | Goals against | Goal difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Home | 310 | 223 | 47 | 40 | 71.94% | 754 | 300 | +454 |
| Away | 316 | 194 | 58 | 64 | 61.39% | 636 | 349 | +287 |
| Neutral | 4 | 3 | 1 | 0 | 75.00% | 9 | 3 | +6 |

The home record is stronger than the away record in this dataset: a 10.55 percentage-point difference in win rate. Neutral-venue results are based on only four matches and should not be treated as a stable performance estimate.

## 4. Season-level pattern

| Season | Matches | Wins | Draws | Losses | Win % | Goals for | Goals against | Goal difference |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2015–16* | 52 | 38 | 9 | 5 | 73.08% | 141 | 41 | +100 |
| 2016–17 | 60 | 44 | 11 | 5 | 73.33% | 173 | 72 | +101 |
| 2017–18 | 62 | 39 | 14 | 9 | 62.90% | 148 | 69 | +79 |
| 2018–19 | 57 | 33 | 6 | 18 | 57.89% | 108 | 71 | +37 |
| 2019–20 | 51 | 32 | 12 | 7 | 62.75% | 99 | 43 | +56 |
| 2020–21 | 52 | 31 | 12 | 9 | 59.62% | 88 | 46 | +42 |
| 2021–22 | 56 | 39 | 8 | 9 | 69.64% | 119 | 50 | +69 |
| 2022–23 | 61 | 40 | 9 | 12 | 65.57% | 127 | 62 | +65 |

*2015–16 is designated the baseline season in the project. The table above shows eight rows from the Phase 5.2 output; later seasons are available in the complete season output CSV.*

The supplied season table shows 2016–17 with the highest win percentage among the rows displayed (73.33%) and the largest goal total (173). The 2018–19 row has the lowest win percentage in this displayed subset (57.89%) and 18 losses. These are descriptive results, not explanations of why performance changed.

## 5. Competition performance

The competition summary reports:
- La Liga: 418 matches, 283 wins, 78 draws, 57 losses; 67.70% win rate; 907 goals for and 384 against.
- UEFA Champions League: 133 matches, 84 wins, 19 draws, 30 losses; 63.16% win rate; 292 goals for and 160 against.
- Copa del Rey: 44 matches, 27 wins, 6 draws, 11 losses; 61.36% win rate; 116 goals for and 61 against.

Competition-edition rows for tournaments such as the FIFA Club World Cup and Super Cups are retained separately in the source output. They should not be combined with the main competition totals without a deliberate aggregation rule.

## 6. Team-stat availability and interpretation

The coverage output reports 616 detailed team match-log rows, 14 rows without a detailed log, and one match-result-only row. The Phase 5.2 methodology therefore distinguishes score-based match analysis from possession, attendance, formation and other detailed team statistics. Detailed team-stat visuals should filter to rows where `match_log_available = TRUE`.

The season-level possession observations show variation, but coverage is not uniform. For example, the 2020–21 season has no attendance observations in the supplied output. Do not interpret a missing attendance average as zero attendance.

## 7. La Liga standings and validation

The Phase 5.2 output includes an 11-season La Liga standings table and a reconciliation of the Real Madrid league line against match-derived results. The reconciliation output compares played, wins, draws, losses, goals for, goals against, points and final position by season. Official champion validation and full-fixture recalculation statuses are included in the standings output. Consult those status fields before quoting a particular season's validation as passed.

## 8. Penalty shootouts

The project records five penalty-shootout decisions in which Real Madrid was the shootout winner. Shootout outcomes are kept separate from the 90-minute/extra-time score outcome. A draw in the match score can therefore coexist with a Real Madrid win on penalties in a knockout tie.

## 9. Data limitations

- One cancelled match is present in the match record population and excluded from eligible played-match KPIs.
- Some fixtures have result data but no detailed team match log.
- Neutral-venue comparisons use only four matches.
- Some attendance and possession fields are unavailable.
- Penalty shootouts are not represented as ordinary score-based wins.
- Match and competition-edition labels must remain distinct.

## 10. Conclusion

The Phase 5.2 dataset records a 66.67% win rate over 630 eligible matches, with a positive goal difference of 747. Home results are stronger than away results in the available sample. Competition and season breakdowns provide additional context, but detailed team-stat analysis must respect availability flags and the limitations noted above.

**Primary outputs:** `overall_match_kpis.csv`, `season_performance.csv`, `competition_performance.csv`, `venue_performance.csv`, `team_stats_coverage.csv`, `laliga_standings.csv`, `laliga_match_standings_reconciliation.csv`, and `penalty_shootout_summary.csv`.
