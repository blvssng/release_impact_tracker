# Architecture

```mermaid
flowchart LR
    A[Deezer API] --> I[ingestion/<br/>http client, retries, pagination]
    B[Wikimedia APIs] --> I
    M[matching/<br/>artist and article resolution] --> I
    I --> R[(raw.api_payload<br/>JSON as received)]
    C[classification/<br/>label groups, segments] --> REF[(ref.* tables)]
    R --> S[stg views]
    S --> MT[mart tables]
    REF --> MT
    MT --> Q{quality checks}
    Q --> P[rpt tables]
    P --> D[dashboard_data.py]
    D --> APP[app.py<br/>Streamlit]
    D --> H[docs/index.html<br/>static dashboard]
    P --> CSV[outputs/*.csv]
```

## Packages

| Package | Responsibility |
|---|---|
| `ingestion/` | Talks to the APIs. `http_client.py` (identifies itself, rate limits, retries), `deezer.py`, `wikipedia.py`, `run_ingestion.py` (orchestrates a live pull), `config.py` |
| `matching/` | Decides which Deezer artist and which Wikipedia article a name refers to. Refuses weak matches |
| `classification/` | Rule definitions as data: label groups, cadence segments, opportunity segments. Loaded into `ref.*` so SQL and Python share one definition |
| `database/` | DuckDB connection, DDL, idempotent loader, SQL runner, and all SQL under `database/sql` (staging, marts, checks, analysis) |
| `artist_profile/` | One object per artist (`ArtistProfile`) with a plain-language summary |
| `dashboard_data.py` | The query layer both dashboards read from. Plain Python, no pandas |
| `app.py` | Interactive Streamlit dashboard |
| `scripts/` | `run_pipeline.py` (entry point), `export_reports.py` (CSV), `build_static_dashboard.py` (HTML) |
| `examples/` | Synthetic demo data generator and illustrative API payloads |
| `tests/` | Mirrors the packages above |

## Design decisions

* **ELT.** Raw JSON lands untouched; parsing and modelling are SQL, so each step is inspectable.
* **Idempotent.** Payloads are upserted by (source, entity, key). Running twice never duplicates rows.
* **Definitions as data.** Label groups and segments live in `classification/` and are loaded into the warehouse, so the SQL cannot drift from the Python helpers (a test compares them).
* **Quality gates.** Seven SQL checks run every time. Critical failures stop the run; warnings are shown on the dashboard.
* **Demo vs live is explicit.** The run log stores the mode, and every dashboard prints it. Demo and live data never share a warehouse.
* **Portable SQL.** DuckDB keeps setup to zero. The layers map to BigQuery datasets with small syntax changes.
