# Examples

* `demo_data.py`: generates the **synthetic** demo warehouse (fictional artists, planted effects). Used by `python -m scripts.run_pipeline --mode demo` and by the tests.
* `api_responses/`: small **illustrative** payloads showing the shape of each API response the pipeline reads. They are hand-written examples, not recorded data, and the tests use them as contract checks against the staging SQL.
