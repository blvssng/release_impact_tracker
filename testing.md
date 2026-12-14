# Testing

**85 tests, 95% line coverage** (`pytest --cov`), all running offline in about 10 seconds.

| Package | Tests | What they prove |
|---|---|---|
| `ingestion` | 13 | Retries and backoff on 429 and 5xx, Deezer quota errors returned with HTTP 200, pagination, URL building, incremental skipping, and a full live run against a **simulated API** that lands payloads the staging SQL can read. Example payloads are contract-checked against the staging views |
| `matching` | 15 | Name normalisation (accents, "&", "+", "The"), tribute acts lose to the real artist, weak matches are refused, wrong Wikipedia titles are replaced by a search |
| `classification` | 19 | Label groups (including "emi" inside a word not matching), cadence and opportunity segments, and a consistency test that the **SQL results agree with the Python helpers** |
| `database` | 20 | Uplift, half-life and incremental views against hand-calculated numbers; overlapping releases excluded; short or tiny baselines unusable; edition de-duplication; cadence counts; critical checks stop the run and warnings do not; idempotent loading; read-only connections |
| `artist_profile` | 3 | Median uplift, plain-language summary, profiles built from the warehouse |
| `dashboard_data` / `scripts` | 6 | Every dashboard section present, demo vs live label, HTML escaping of artist names, CSV exports |
| pipeline (end to end) | 5 | The demo run recovers **planted effects** (albums > EPs > singles), planted data problems are caught by the checks, reruns are idempotent, failed runs are logged |
| `app.py` | 4 | Headless Streamlit run (`AppTest`): renders, shows the demo warning, artist selection works, a missing warehouse is explained |

## How the SQL is validated
The demo generator plants known effects (album 2.2x, EP 1.6x, single 1.35x at peak, no label effect). The pipeline must recover them: median first-week uplift of about 1.7 (albums), 1.4 (EPs) and 1.2 (singles). If a SQL change breaks the maths, these tests fail.

## What is not tested
* **Live APIs.** The live path is tested against simulated responses shaped like the documented APIs. The first real run is the final check.
* **Visual rendering.** Charts are checked for structure and content, not pixel by pixel.

## Run them
```bash
pip install -r requirements-dev.txt
pytest                       # all tests
pytest tests/database -v     # one package
pytest --cov=ingestion --cov=matching --cov=classification --cov=database --cov=artist_profile --cov=scripts --cov=dashboard_data --cov=app --cov-report=term
```
