"""DDL for the landing zone, reference tables and run log."""

DDL = """
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS ref;
CREATE TABLE IF NOT EXISTS raw.api_payload (
    source VARCHAR, entity VARCHAR, key VARCHAR, params VARCHAR,
    http_status INTEGER, fetched_at TIMESTAMP, run_id VARCHAR, payload JSON,
    PRIMARY KEY (source, entity, key));
CREATE TABLE IF NOT EXISTS raw.seed_artist (name VARCHAR PRIMARY KEY, wiki_title VARCHAR);
CREATE TABLE IF NOT EXISTS raw.ingestion_log (
    run_id VARCHAR, mode VARCHAR, started_at TIMESTAMP, finished_at TIMESTAMP,
    api_calls INTEGER, payload_rows INTEGER, status VARCHAR);
CREATE TABLE IF NOT EXISTS ref.label_group (pattern VARCHAR, group_name VARCHAR, priority INTEGER);
CREATE TABLE IF NOT EXISTS ref.cadence_segment (min_prior INTEGER, max_prior INTEGER, segment VARCHAR);
CREATE TABLE IF NOT EXISTS ref.opportunity_segment (high_attention BOOLEAN, small_fan_base BOOLEAN, segment VARCHAR);
"""
