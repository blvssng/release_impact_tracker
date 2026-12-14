# Release Impact Tracker

**How do music releases move audience attention, and where is there room to grow?**

An end-to-end analytics project: a business brief, API ingestion into a database, a tested ELT pipeline, SQL analysis, and two dashboards (an interactive Streamlit app and a static page for GitHub Pages).

> An independent portfolio project built around a label analytics scenario. It is not affiliated with or endorsed by Universal Music Group, IslandEMI or any label.

**85 tests, 95% coverage.** See [docs/testing.md](docs/testing.md).

---

## 1. The brief

| Question from the team | Measure I defined |
|---|---|
| When a release drops, how much extra attention does it earn, and for how long? | **First-week uplift** = average daily views in days 0 to 6 ÷ average of the 28 days before. Also peak multiple, days to fade halfway, extra views over 28 days |
| Which release types and patterns earn more? | Median uplift by release type, label group and cadence, with sample sizes. Labels are also compared *within* each type |
| Where is attention ahead of the fan base? | Average daily views (90 days) against Deezer fans, in four segments |
| Who is gaining or losing momentum? | Last 28 days against the 28 days before, with an 8-week sparkline |

Full definitions: [docs/methodology.md](docs/methodology.md).

## 1.2. While modeled around a record label release scenario, the analytical framework and data pipeline apply directly to any team measuring how new launches shift audience attention and capture whitespace:

* **A&R & Label Strategy Teams:** Identify which release formats (singles, EPs, albums), genres, and release cadences generate sustained listener momentum versus short-lived spikes, highlighting roster and catalog growth opportunities.
* **Music Marketing & Campaign Teams:** Measure pre- and post-release attention lift across territories and channels to time promotional spend, playlist pitching, and re-engagement campaigns.
* **Audience Development & Editorial Teams:** Spot high-engagement listener segments, regional growth pockets, and under-served catalog niches where targeted programming can expand reach.
* **Retail, E-Commerce & Consumer Brands:** Adapt the same release-impact framework to product drops, seasonal campaigns, and SKU launches—tracking customer attention shifts, conversion velocity, and category whitespace.
* **Data Analytics & Analytics Engineering Teams:** Use the tested ELT architecture, dimensional SQL models, and dual-dashboard setup (Streamlit + static GitHub Pages) as a blueprint for turning raw API ingestion into stakeholder-ready decision tools.

## 2. Data

| Source | Key | Gives | Used for |
|---|---|---|---|
| [Deezer API](https://developers.deezer.com/api) | none | Fan counts, release lists, release details including **label**, type, date | Release metadata, audience size |
| [Wikimedia APIs](https://wikimedia.org/api/rest_v1/) | none | Daily pageviews, article search and summaries | Daily attention, matching artists to articles |

Label streaming data is not public, so attention is measured with public signals. That limits what can be claimed (section 7).

## 3. Repository layout

```
.github/            CI (tests) and a weekly live refresh
ingestion/          API clients, retries, live ingestion
matching/           artist and Wikipedia article matching
classification/     label groups and segments, defined once as data
database/           DuckDB connection, schema, loader, runner, and sql/ (staging, marts, checks, analysis)
artist_profile/     ArtistProfile objects with plain-language summaries
docs/               architecture, data dictionary, methodology, testing, and the static dashboard (index.html)
examples/           synthetic demo data generator, illustrative API payloads
scripts/            run_pipeline, export_reports, build_static_dashboard
tests/              mirrors the packages above
app.py              interactive Streamlit dashboard
dashboard_data.py   query layer shared by both dashboards
requirements.txt, requirements-db.txt, requirements-app.txt, requirements-dev.txt
```

```mermaid
flowchart LR
    A[Deezer + Wikimedia APIs] --> I[ingestion + matching]
    I --> R[(raw JSON)]
    R --> S[staging views] --> M[marts] --> Q{quality checks} --> P[report tables]
    C[classification] --> M
    P --> D[dashboard_data]
    D --> APP[Streamlit app]
    D --> H[static dashboard]
```

More detail: [docs/architecture.md](docs/architecture.md) and [docs/data_dictionary.md](docs/data_dictionary.md).

## 4. Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt        # pipeline + app + tests (or requirements.txt for the pipeline only)

# 1) Offline demo: synthetic data, no network
python -m scripts.run_pipeline --mode demo

# 2) Live: real data from the public APIs (a few minutes, rate limited)
export RIA_CONTACT="your-email-or-github-url"      # the APIs ask clients to identify themselves
python -m scripts.run_pipeline --mode live

streamlit run app.py                                # interactive dashboard
open docs/index.html                                # static dashboard
pytest                                              # 85 tests
```

In Google Colab: `!git clone <your repo>`, `%cd <repo>`, `!pip install -q -r requirements.txt`, then `!RIA_CONTACT=you@example.com python -m scripts.run_pipeline --mode live`.

**Demo mode** uses fictional artists and invented numbers with planted effects. Every dashboard prints the mode in a banner. Never quote demo numbers as findings.

## 5. Testing

| Layer | What is checked |
|---|---|
| Ingestion | Retries and backoff, Deezer quota errors, pagination, a full live run against a simulated API |
| Matching | Name normalisation, tribute acts, weak matches refused, wrong Wikipedia titles replaced |
| SQL models | Uplift, half-life and incremental views against hand-calculated numbers; overlap exclusion; de-duplication |
| Data quality | Critical checks stop the run; warnings are reported, not hidden |
| End to end | The demo pipeline **recovers planted effects**, is idempotent, and logs failures |
| App | Headless Streamlit run: renders, demo warning, artist selection, missing-warehouse message |

## 6. SQL techniques used

Window functions (`LAG`, `COUNT ... RANGE BETWEEN INTERVAL`), `QUALIFY` de-duplication, conditional aggregation with `FILTER`, CTE chains, JSON parsing and unnesting (`json_extract_string`, `json_each`), correlated `NOT EXISTS`, `quantile_cont` and `median`, regex joins, reference-table joins.

## 7. Limitations

* **Attention is not streams.** Pageviews show public curiosity, not plays or revenue.
* **Uplift is an association, not proof a campaign caused it.** News, tours and viral moments also move attention.
* **Fan counts are a snapshot.** Fan growth needs repeated runs; the weekly refresh builds that history.
* **Small samples.** Groups under 5 releases are flagged low n.
* **Convenience sample.** The artist list is in `ingestion/config.py` and is not a label roster. Label groups are my own approximation from label names.
* **Live extraction is tested against simulated responses shaped like the documented APIs.** The first real run is the final check; misses appear as warnings in the data quality panel.

## 8. Results

> **To complete after your first live run:** replace this block with 3 findings written as *finding → why it matters → recommended action*, using the numbers on your live dashboard.

## 9. Decisions and next steps

* DuckDB for zero-setup SQL; the layers map to BigQuery datasets with small syntax changes.
* Two dashboards from one data layer: Streamlit for exploration, a static page for free hosting. CSV exports in `outputs/` load into Power BI or Looker Studio.
* Next: a second audience signal (ListenBrainz or Last.fm), fan-count history from the weekly refresh, and a regression of uplift on type, cadence and baseline size once there is enough data.

## 10. Notes

* Data comes from the Deezer and Wikimedia public APIs; follow their terms and attribution requirements. The warehouse file is git-ignored; only aggregated outputs are committed.
* **AI assistance:** I built this with AI assistance (Claude) for code generation and iteration. I set the brief, chose the measures and reviewed the results.
