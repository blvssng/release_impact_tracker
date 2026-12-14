import dashboard_data as dd


def test_load_dashboard_data_has_every_section(demo_con):
    data = dd.load_dashboard_data(demo_con)
    for key in ["run", "summary", "uplift_by_type", "uplift_by_label", "uplift_by_cadence", "label_by_type", "opportunity",
                "momentum", "weekly_series", "coverage", "checks", "artists", "timeline", "markers", "mode_label"]:
        assert key in data
    assert data["run"]["mode"] == "demo" and data["run"]["status"] == "success"
    assert data["mode_label"] == "DEMO (synthetic data)"


def test_series_and_markers_are_filtered_by_artist(demo_con):
    data = dd.load_dashboard_data(demo_con)
    artist = data["artists"][0]["artist_id"]
    assert all(m["artist_id"] == artist for m in dd.markers_for(data, artist))
    assert len(dd.series_for(data, artist)) <= 365


def test_mode_labels_never_present_unknown_data_as_real():
    assert dd.mode_label("live").startswith("LIVE") and dd.mode_label("demo").startswith("DEMO")
    assert dd.mode_label("???") == "UNKNOWN DATA SOURCE"
