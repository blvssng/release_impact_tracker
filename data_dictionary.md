# Data dictionary

## Landing and reference (`raw`, `ref`)
| Table | Grain | Columns |
|---|---|---|
| `raw.api_payload` | one row per (source, entity, key) | `source`, `entity`, `key`, `params`, `http_status`, `fetched_at`, `run_id`, `payload` (JSON) |
| `raw.seed_artist` | one row per seed artist | `name`, `wiki_title` |
| `raw.ingestion_log` | one row per run | `run_id`, `mode` (demo or live), `started_at`, `finished_at`, `api_calls`, `payload_rows`, `status` |
| `ref.label_group`, `ref.cadence_segment`, `ref.opportunity_segment` | one row per rule | loaded from `classification/` |

## Marts (`mart`)
| Table | Grain | Key columns |
|---|---|---|
| `dim_artist` | artist | `artist_id`, `artist_name`, `wiki_title`, `nb_fan` (snapshot), `nb_album` |
| `dim_release` | distinct release | `release_id`, `artist_id`, `title`, `release_date`, `record_type`, `label`, `label_group`, `nb_tracks`, `is_explicit`, `genre`, `release_day`, `days_since_prev_release`, `releases_prev_60d` |
| `fact_daily_attention` | artist x day | `artist_id`, `view_date`, `views` |
| `fact_release_window` | release | `baseline_days`, `baseline_avg`, `wk1_avg`, `uplift_ratio`, `peak_multiple`, `peak_day`, `half_life_day`, `incremental_views_28d`, `has_usable_window`, `is_clean_window` |

## Reports (`rpt`)
`summary`, `uplift_by_type`, `uplift_by_label`, `uplift_by_cadence`, `label_by_type`, `opportunity`, `weekly_momentum`, `weekly_series`, `timeline`, `release_markers`, `coverage`, `check_results`. Each is rebuilt on every run and exported to `outputs/*.csv`.
