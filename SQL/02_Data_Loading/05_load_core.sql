-- Phase 4.16 | Controlled load from immutable raw staging to curated core/audit schemas.

BEGIN;

TRUNCATE TABLE core.fact_matches, core.fact_match_team_stats, core.fact_player_season_stats, core.fact_player_competition_stats, core.fact_player_match_stats, core.fact_transfers, core.fact_financials, core.fact_trophies, core.fact_laliga_standings, core.player_name_alias_crosswalk, core.dim_season, core.dim_competition, core.dim_competition_edition, core.dim_player, audit.player_identity_audit, audit.trophy_official_validation, audit.laliga_standings_official_validation, audit.source_register, audit.data_quality_log, audit.dataset_inventory, audit.data_dictionary, audit.data_model_grain_map, audit.phase_4_14_validation_checks, audit.phase_4_15_validation_checks RESTART IDENTITY;

INSERT INTO core.dim_season (season, season_role, is_baseline)
SELECT s.season,
       COALESCE(MAX(s.season_role), 'Main'),
       BOOL_OR(s.season_role = 'Baseline')
FROM (
    SELECT NULLIF(r."season", '') AS season, NULLIF(r."season_role", '') AS season_role
    FROM raw.real_madrid_all_matches AS r
    UNION ALL
    SELECT NULLIF(r."season", '') AS season, NULLIF(r."season_role", '') AS season_role
    FROM raw.real_madrid_player_season_stats AS r
    UNION ALL
    SELECT NULLIF(r."season", '') AS season, NULLIF(r."season_role", '') AS season_role
    FROM raw.real_madrid_player_competition_stats AS r
    UNION ALL
    SELECT NULLIF(r."season", '') AS season, NULL::TEXT AS season_role
    FROM raw.real_madrid_transfers AS r
    UNION ALL
    SELECT NULLIF(r."season", '') AS season, NULLIF(r."season_role", '') AS season_role
    FROM raw.real_madrid_trophies AS r
    UNION ALL
    SELECT NULLIF(r."season", '') AS season, NULLIF(r."season_role", '') AS season_role
    FROM raw.real_madrid_la_liga_standings AS r
) AS s
WHERE s.season IS NOT NULL
GROUP BY s.season;

INSERT INTO core.dim_competition (competition_name)
SELECT DISTINCT competition_name FROM (
SELECT NULLIF("competition", '') AS competition_name FROM raw.real_madrid_all_matches
UNION ALL
SELECT NULLIF("competition", '') AS competition_name FROM raw.real_madrid_player_competition_stats
UNION ALL
SELECT NULLIF("competition", '') AS competition_name FROM raw.real_madrid_trophies
) c WHERE competition_name IS NOT NULL;

INSERT INTO core.dim_competition_edition (competition_name, competition_edition)
SELECT DISTINCT competition_name, competition_edition FROM (
SELECT NULLIF("competition", '') AS competition_name, NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), '') AS competition_edition FROM raw.real_madrid_all_matches
UNION ALL
SELECT NULLIF("competition", '') AS competition_name, NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), '') AS competition_edition FROM raw.real_madrid_match_team_stats
UNION ALL
SELECT NULLIF("competition", '') AS competition_name, NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), '') AS competition_edition FROM raw.real_madrid_player_competition_stats
UNION ALL
SELECT NULLIF("competition", '') AS competition_name, NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), '') AS competition_edition FROM raw.real_madrid_trophies
) e WHERE competition_name IS NOT NULL AND competition_edition IS NOT NULL;

INSERT INTO core.dim_player (player_key_candidate, player_id, display_name, source_name_variants, source_presence, id_method, validation_status, is_provisional)
SELECT c."player_key_candidate", c."player_id",
       COALESCE(a."canonical_display_name", split_part(c."player_name_variants", '|', 1)),
       c."player_name_variants", c."source_presence", c."id_method", c."validation_status", TRUE
FROM raw.real_madrid_player_id_crosswalk c
LEFT JOIN raw.player_identity_audit a USING ("player_key_candidate");

INSERT INTO core.fact_matches ("match_id", "season", "season_role", "match_date", "competition", "competition_edition", "round", "matchday", "home_team", "away_team", "opponent", "real_madrid_venue", "real_madrid_goals_for", "real_madrid_goals_against", "home_goals", "away_goals", "home_goals_90", "away_goals_90", "home_goals_after_extra_time", "away_goals_after_extra_time", "home_penalties", "away_penalties", "result_code_source", "penalty_goals_for", "penalty_goals_against", "extra_time_played", "penalty_shootout", "decision_note", "match_status", "stadium", "attendance", "possession_pct", "captain", "formation", "opponent_formation", "referee", "source_name", "source_file", "source_row", "source_notes", "source_url", "regulation_score_available", "penalty_winner", "match_time", "day", "match_report_label", "match_log_available", "opponent_raw_phase_4_12", "source_reference_url", "source_reference_scope", "source_url_scope", "opponent_normalization_note")
SELECT NULLIF("match_id", ''), NULLIF("season", ''), NULLIF("season_role", ''), NULLIF(BTRIM("match_date"), '')::DATE, NULLIF("competition", ''), NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), ''), NULLIF("round", ''), NULLIF(BTRIM("matchday"), '')::NUMERIC::BIGINT, NULLIF("home_team", ''), NULLIF("away_team", ''), NULLIF("opponent", ''), NULLIF("real_madrid_venue", ''), NULLIF(BTRIM("real_madrid_goals_for"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("real_madrid_goals_against"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("home_goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("away_goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("home_goals_90"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("away_goals_90"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("home_goals_after_extra_time"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("away_goals_after_extra_time"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("home_penalties"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("away_penalties"), '')::NUMERIC::BIGINT, NULLIF("result_code_source", ''), NULLIF(BTRIM("penalty_goals_for"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("penalty_goals_against"), '')::NUMERIC::BIGINT, CASE WHEN lower(BTRIM("extra_time_played")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("extra_time_played")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, CASE WHEN lower(BTRIM("penalty_shootout")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("penalty_shootout")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, NULLIF("decision_note", ''), NULLIF("match_status", ''), NULLIF("stadium", ''), NULLIF(BTRIM("attendance"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("possession_pct"), '')::NUMERIC(8,3), NULLIF("captain", ''), NULLIF("formation", ''), NULLIF("opponent_formation", ''), NULLIF("referee", ''), NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF(BTRIM("source_row"), '')::NUMERIC::BIGINT, NULLIF("source_notes", ''), NULLIF("source_url", ''), CASE WHEN lower(BTRIM("regulation_score_available")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("regulation_score_available")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, NULLIF("penalty_winner", ''), NULLIF("match_time", ''), NULLIF("day", ''), NULLIF("match_report_label", ''), CASE WHEN lower(BTRIM("match_log_available")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("match_log_available")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, NULLIF("opponent_raw_phase_4_12", ''), NULLIF("source_reference_url", ''), NULLIF("source_reference_scope", ''), NULLIF("source_url_scope", ''), NULLIF("opponent_normalization_note", '') FROM raw.real_madrid_all_matches;

INSERT INTO core.fact_match_team_stats ("match_id", "season", "season_role", "match_date", "competition", "competition_edition", "round", "matchday", "opponent", "real_madrid_venue", "goals_for", "goals_against", "match_status", "possession_pct", "attendance", "captain", "formation", "opponent_formation", "referee", "stadium", "source_name", "source_file", "source_url", "match_time", "day", "match_report_label", "match_log_notes", "match_log_available", "statistics_level", "coverage_note")
SELECT NULLIF("match_id", ''), NULLIF("season", ''), NULLIF("season_role", ''), NULLIF(BTRIM("match_date"), '')::DATE, NULLIF("competition", ''), NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), ''), NULLIF("round", ''), NULLIF(BTRIM("matchday"), '')::NUMERIC::BIGINT, NULLIF("opponent", ''), NULLIF("real_madrid_venue", ''), NULLIF(BTRIM("goals_for"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_against"), '')::NUMERIC::BIGINT, NULLIF("match_status", ''), NULLIF(BTRIM("possession_pct"), '')::NUMERIC(8,3), NULLIF(BTRIM("attendance"), '')::NUMERIC::BIGINT, NULLIF("captain", ''), NULLIF("formation", ''), NULLIF("opponent_formation", ''), NULLIF("referee", ''), NULLIF("stadium", ''), NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF("source_url", ''), NULLIF("match_time", ''), NULLIF("day", ''), NULLIF("match_report_label", ''), NULLIF("match_log_notes", ''), CASE WHEN lower(BTRIM("match_log_available")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("match_log_available")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, NULLIF("statistics_level", ''), NULLIF("coverage_note", '') FROM raw.real_madrid_match_team_stats;

INSERT INTO core.fact_player_season_stats ("player_id", "player_key_candidate", "player_name", "nation", "position", "age", "season", "season_role", "competition_scope", "appearances", "starts", "minutes", "nineties", "goals", "assists", "goal_contributions", "non_penalty_goals", "penalties_scored", "penalties_attempted", "yellow_cards", "red_cards", "goals_per90", "assists_per90", "goal_contributions_per90", "non_penalty_goals_per90", "goal_contributions_minus_penalties_per90", "source_name", "source_file", "source_row")
SELECT NULLIF("player_id", ''), NULLIF("player_key_candidate", ''), NULLIF("player_name", ''), NULLIF("nation", ''), NULLIF("position", ''), NULLIF(BTRIM("age"), '')::NUMERIC::BIGINT, NULLIF("season", ''), NULLIF("season_role", ''), NULLIF("competition_scope", ''), NULLIF(BTRIM("appearances"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("starts"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("minutes"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("nineties"), '')::NUMERIC(20,6), NULLIF(BTRIM("goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("assists"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goal_contributions"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("non_penalty_goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("penalties_scored"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("penalties_attempted"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("yellow_cards"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("red_cards"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("assists_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("goal_contributions_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("non_penalty_goals_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("goal_contributions_minus_penalties_per90"), '')::NUMERIC(20,6), NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF(BTRIM("source_row"), '')::NUMERIC::BIGINT FROM raw.real_madrid_player_season_stats;

INSERT INTO core.fact_player_competition_stats ("player_id", "player_key_candidate", "player_name", "nation", "position", "age", "season", "season_role", "competition", "competition_edition", "source_name", "source_file", "source_files", "competition_scope", "competition_edition_basis", "appearances", "starts", "minutes", "nineties", "goals", "assists", "goal_contributions", "non_penalty_goals", "penalties_scored", "penalties_attempted", "yellow_cards", "red_cards", "goals_per90", "assists_per90", "goal_contributions_per90", "non_penalty_goals_per90", "goal_contributions_minus_penalties_per90", "own_goals_by_real_madrid_player", "goalkeeper_goals_against", "goalkeeper_saves", "goalkeeper_save_pct", "goalkeeper_wins", "goalkeeper_draws", "goalkeeper_losses", "goalkeeper_clean_sheets", "goalkeeper_penalties_faced", "goalkeeper_penalties_saved", "goalkeeper_penalties_missed", "source_schema", "data_status", "player_competition_key")
SELECT NULLIF("player_id", ''), NULLIF("player_key_candidate", ''), NULLIF("player_name", ''), NULLIF("nation", ''), NULLIF("position", ''), NULLIF(BTRIM("age"), '')::NUMERIC::BIGINT, NULLIF("season", ''), NULLIF("season_role", ''), NULLIF("competition", ''), NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), ''), NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF("source_files", ''), NULLIF("competition_scope", ''), NULLIF("competition_edition_basis", ''), NULLIF(BTRIM("appearances"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("starts"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("minutes"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("nineties"), '')::NUMERIC(20,6), NULLIF(BTRIM("goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("assists"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goal_contributions"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("non_penalty_goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("penalties_scored"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("penalties_attempted"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("yellow_cards"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("red_cards"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("assists_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("goal_contributions_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("non_penalty_goals_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("goal_contributions_minus_penalties_per90"), '')::NUMERIC(20,6), NULLIF(BTRIM("own_goals_by_real_madrid_player"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_goals_against"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_saves"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_save_pct"), '')::NUMERIC(8,3), NULLIF(BTRIM("goalkeeper_wins"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_draws"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_losses"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_clean_sheets"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_penalties_faced"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_penalties_saved"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goalkeeper_penalties_missed"), '')::NUMERIC::BIGINT, NULLIF("source_schema", ''), NULLIF("data_status", ''), NULLIF("player_competition_key", '') FROM raw.real_madrid_player_competition_stats;

INSERT INTO core.fact_player_match_stats ("match_id", "match_date", "season", "competition", "player_id", "player_name", "team", "opponent", "started", "minutes", "position", "goals", "assists", "shots", "shots_on_target", "xg", "xa", "key_passes", "tackles", "interceptions", "blocks", "successful_dribbles", "saves", "clean_sheet", "yellow_cards", "red_cards", "source_name", "source_file", "source_url", "source_page", "notes")
SELECT NULLIF("match_id", ''), NULLIF(BTRIM("match_date"), '')::DATE, NULLIF("season", ''), NULLIF("competition", ''), NULLIF("player_id", ''), NULLIF("player_name", ''), NULLIF("team", ''), NULLIF("opponent", ''), CASE WHEN lower(BTRIM("started")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("started")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, NULLIF(BTRIM("minutes"), '')::NUMERIC(20,6), NULLIF("position", ''), NULLIF(BTRIM("goals"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("assists"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("shots"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("shots_on_target"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("xg"), '')::NUMERIC(20,6), NULLIF(BTRIM("xa"), '')::NUMERIC(20,6), NULLIF(BTRIM("key_passes"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("tackles"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("interceptions"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("blocks"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("successful_dribbles"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("saves"), '')::NUMERIC::BIGINT, CASE WHEN lower(BTRIM("clean_sheet")) IN ('true','t','1','yes','y') THEN TRUE WHEN lower(BTRIM("clean_sheet")) IN ('false','f','0','no','n') THEN FALSE ELSE NULL END, NULLIF(BTRIM("yellow_cards"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("red_cards"), '')::NUMERIC::BIGINT, NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF("source_url", ''), NULLIF(BTRIM("source_page"), '')::NUMERIC::BIGINT, NULLIF("notes", '') FROM raw.real_madrid_player_match_stats;

INSERT INTO core.fact_transfers ("transfer_id", "player_id", "player_key_candidate", "player_name", "season", "transfer_date", "direction", "from_club", "to_club", "transfer_type", "transfer_fee", "fee_currency", "fee_status", "loan_fee", "purchase_option", "market_value_eur", "market_value_date", "source_name", "source_file", "source_url", "source_access_date", "notes", "reported_fee_text", "counterparty_club_as_listed", "original_season_label")
SELECT NULLIF("transfer_id", ''), NULLIF("player_id", ''), NULLIF("player_key_candidate", ''), NULLIF("player_name", ''), NULLIF("season", ''), NULLIF(BTRIM("transfer_date"), '')::DATE, NULLIF("direction", ''), NULLIF("from_club", ''), NULLIF("to_club", ''), NULLIF("transfer_type", ''), NULLIF(BTRIM("transfer_fee"), '')::NUMERIC::BIGINT, NULLIF("fee_currency", ''), NULLIF("fee_status", ''), NULLIF(BTRIM("loan_fee"), '')::NUMERIC::BIGINT, NULLIF("purchase_option", ''), NULLIF("market_value_eur", ''), NULLIF(BTRIM("market_value_date"), '')::DATE, NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF("source_url", ''), NULLIF(BTRIM("source_access_date"), '')::DATE, NULLIF("notes", ''), NULLIF("reported_fee_text", ''), NULLIF("counterparty_club_as_listed", ''), NULLIF("original_season_label", '') FROM raw.real_madrid_transfers;

INSERT INTO core.fact_financials ("reporting_period", "metric_name", "segment", "value_original", "original_unit", "value_eur_million", "currency", "data_type", "entity_scope", "source_document", "source_pdf_page", "source_note", "source_page_reference", "comparability_note")
SELECT NULLIF("reporting_period", ''), NULLIF("metric_name", ''), NULLIF("segment", ''), NULLIF(BTRIM("value_original"), '')::NUMERIC(20,6), NULLIF("original_unit", ''), NULLIF(BTRIM("value_eur_million"), '')::NUMERIC(20,6), NULLIF("currency", ''), NULLIF("data_type", ''), NULLIF("entity_scope", ''), NULLIF("source_document", ''), NULLIF(BTRIM("source_pdf_page"), '')::NUMERIC::BIGINT, NULLIF("source_note", ''), NULLIF("source_page_reference", ''), NULLIF("comparability_note", '') FROM raw.real_madrid_financials;

INSERT INTO core.fact_trophies ("trophy_id", "season", "season_role", "competition", "competition_edition", "award_date", "title_status", "evidence_type", "evidence_reference", "source_name", "source_file", "notes", "official_reference_url", "official_validation_status", "official_validation_note")
SELECT NULLIF("trophy_id", ''), NULLIF("season", ''), NULLIF("season_role", ''), NULLIF("competition", ''), NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), ''), NULLIF(BTRIM("award_date"), '')::DATE, NULLIF("title_status", ''), NULLIF("evidence_type", ''), NULLIF("evidence_reference", ''), NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF("notes", ''), NULLIF("official_reference_url", ''), NULLIF("official_validation_status", ''), NULLIF("official_validation_note", '') FROM raw.real_madrid_trophies;

INSERT INTO core.fact_laliga_standings ("season", "season_role", "team", "final_position", "played", "wins", "draws", "losses", "goals_for", "goals_against", "goal_difference", "points", "league_champion", "source_name", "source_file", "notes", "official_champion_reference_url", "official_champion_validation_status", "full_fixture_recalculation_status", "validation_note")
SELECT NULLIF("season", ''), NULLIF("season_role", ''), NULLIF("team", ''), NULLIF(BTRIM("final_position"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("played"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("wins"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("draws"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("losses"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_for"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_against"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goal_difference"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("points"), '')::NUMERIC::BIGINT, NULLIF("league_champion", ''), NULLIF("source_name", ''), NULLIF("source_file", ''), NULLIF("notes", ''), NULLIF("official_champion_reference_url", ''), NULLIF("official_champion_validation_status", ''), NULLIF("full_fixture_recalculation_status", ''), NULLIF("validation_note", '') FROM raw.real_madrid_la_liga_standings;

INSERT INTO core.player_name_alias_crosswalk ("player_id", "player_key_candidate", "canonical_display_name", "source_name_alias", "normalized_alias_key", "source_presence", "alias_handling_note")
SELECT NULLIF("player_id", ''), NULLIF("player_key_candidate", ''), NULLIF("canonical_display_name", ''), NULLIF("source_name_alias", ''), NULLIF("normalized_alias_key", ''), NULLIF("source_presence", ''), NULLIF("alias_handling_note", '') FROM raw.player_name_alias_crosswalk;

INSERT INTO audit.player_identity_audit ("player_id", "player_key_candidate", "canonical_display_name", "source_name_aliases", "alias_count", "source_presence", "single_token_name_flag", "external_id_status", "identity_status")
SELECT NULLIF("player_id", ''), NULLIF("player_key_candidate", ''), NULLIF("canonical_display_name", ''), NULLIF("source_name_aliases", ''), NULLIF(BTRIM("alias_count"), '')::NUMERIC::BIGINT, NULLIF("source_presence", ''), NULLIF("single_token_name_flag", ''), NULLIF("external_id_status", ''), NULLIF("identity_status", '') FROM raw.player_identity_audit;

INSERT INTO audit.trophy_official_validation ("trophy_id", "season", "competition", "competition_edition", "official_winner", "official_reference_url", "reference_scope", "validation_status", "validation_note")
SELECT NULLIF("trophy_id", ''), NULLIF("season", ''), NULLIF("competition", ''), NULLIF(regexp_replace(BTRIM("competition_edition"), '\.0$', ''), ''), NULLIF("official_winner", ''), NULLIF("official_reference_url", ''), NULLIF("reference_scope", ''), NULLIF("validation_status", ''), NULLIF("validation_note", '') FROM raw.trophy_official_validation;

INSERT INTO audit.laliga_standings_official_validation ("season", "season_role", "real_madrid_position", "points", "wins", "draws", "losses", "goals_for", "goals_against", "goal_difference", "source_fixture_rows", "source_team_count", "missing_final_scores", "dataset_champion", "official_champion", "official_champion_reference_url", "full_fixture_recalculation_status", "official_champion_check_status", "real_madrid_points_tie_status", "validation_note")
SELECT NULLIF("season", ''), NULLIF("season_role", ''), NULLIF(BTRIM("real_madrid_position"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("points"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("wins"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("draws"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("losses"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_for"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goals_against"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("goal_difference"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("source_fixture_rows"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("source_team_count"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("missing_final_scores"), '')::NUMERIC::BIGINT, NULLIF("dataset_champion", ''), NULLIF("official_champion", ''), NULLIF("official_champion_reference_url", ''), NULLIF("full_fixture_recalculation_status", ''), NULLIF("official_champion_check_status", ''), NULLIF("real_madrid_points_tie_status", ''), NULLIF("validation_note", '') FROM raw.la_liga_standings_official_validation;

INSERT INTO audit.source_register ("source_id", "source_name", "dataset_coverage", "period_coverage", "provided_archive_or_file", "source_files", "provenance_note", "remaining_source_action", "source_url", "source_url_scope", "retrieval_checked_on", "license_or_reuse_note", "phase_4_13_update", "phase_4_15_update")
SELECT NULLIF("source_id", ''), NULLIF("source_name", ''), NULLIF("dataset_coverage", ''), NULLIF("period_coverage", ''), NULLIF("provided_archive_or_file", ''), NULLIF("source_files", ''), NULLIF("provenance_note", ''), NULLIF("remaining_source_action", ''), NULLIF("source_url", ''), NULLIF("source_url_scope", ''), NULLIF(BTRIM("retrieval_checked_on"), '')::DATE, NULLIF("license_or_reuse_note", ''), NULLIF("phase_4_13_update", ''), NULLIF("phase_4_15_update", '') FROM raw.source_register;

INSERT INTO audit.data_quality_log ("finding_id", "dataset_or_area", "severity", "finding", "recommended_action", "status")
SELECT NULLIF("finding_id", ''), NULLIF("dataset_or_area", ''), NULLIF("severity", ''), NULLIF("finding", ''), NULLIF("recommended_action", ''), NULLIF("status", '') FROM raw.data_quality_log;

INSERT INTO audit.dataset_inventory ("dataset_file", "records", "coverage", "status", "limitations")
SELECT NULLIF("dataset_file", ''), NULLIF(BTRIM("records"), '')::NUMERIC::BIGINT, NULLIF("coverage", ''), NULLIF("status", ''), NULLIF("limitations", '') FROM raw.dataset_inventory;

INSERT INTO audit.data_dictionary ("table_name", "field_name", "data_type", "non_null_count", "null_count", "distinct_non_null_values", "sample_values", "definition_or_handling")
SELECT NULLIF("table_name", ''), NULLIF("field_name", ''), NULLIF("data_type", ''), NULLIF(BTRIM("non_null_count"), '')::NUMERIC::BIGINT, NULLIF(BTRIM("null_count"), '')::NUMERIC::BIGINT, NULLIF("distinct_non_null_values", ''), NULLIF("sample_values", ''), NULLIF("definition_or_handling", '') FROM raw.data_dictionary;

INSERT INTO audit.data_model_grain_map ("proposed_table", "source_csv", "grain", "candidate_key", "integration_notes")
SELECT NULLIF("proposed_table", ''), NULLIF("source_csv", ''), NULLIF("grain", ''), NULLIF("candidate_key", ''), NULLIF("integration_notes", '') FROM raw.data_model_grain_map;

INSERT INTO audit.phase_4_14_validation_checks ("check", "observed", "expected", "status", "notes")
SELECT NULLIF("check", ''), NULLIF("observed", ''), NULLIF("expected", ''), NULLIF("status", ''), NULLIF("notes", '') FROM raw.phase_4_14_validation_checks;

INSERT INTO audit.phase_4_15_validation_checks ("check", "observed", "expected", "status", "notes")
SELECT NULLIF("check", ''), NULLIF("observed", ''), NULLIF("expected", ''), NULLIF("status", ''), NULLIF("notes", '') FROM raw.phase_4_15_validation_checks;

COMMIT;

INSERT INTO audit.load_run (source_release, completed_at, status, row_counts, notes)
VALUES (
 'Phase 4.15 / Phase 4.16 deployment package', now(), 'succeeded',
 jsonb_build_object(
   'fact_matches', (SELECT count(*) FROM core.fact_matches),
   'fact_match_team_stats', (SELECT count(*) FROM core.fact_match_team_stats),
   'fact_player_season_stats', (SELECT count(*) FROM core.fact_player_season_stats),
   'fact_player_competition_stats', (SELECT count(*) FROM core.fact_player_competition_stats),
   'fact_transfers', (SELECT count(*) FROM core.fact_transfers),
   'fact_financials', (SELECT count(*) FROM core.fact_financials),
   'fact_trophies', (SELECT count(*) FROM core.fact_trophies),
   'fact_laliga_standings', (SELECT count(*) FROM core.fact_laliga_standings)
 ),
 'Loaded from Phase 4.15 source CSVs; raw staging tables retained unchanged.'
);
