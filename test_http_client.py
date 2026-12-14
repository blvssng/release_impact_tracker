import pytest

from ingestion.http_client import ApiError
from tests.helpers import FakeResponse, Seq, fake_client


def test_retries_rate_limit_then_succeeds():
    c, sleeps = fake_client([("x", Seq(FakeResponse(429, None, {"Retry-After": "3"}), FakeResponse(200, {"ok": True})))])
    assert c.get_json("https://x/y") == (200, {"ok": True})
    assert 3.0 in sleeps


def test_retries_deezer_quota_error_returned_with_http_200():
    c, sleeps = fake_client([("x", Seq(FakeResponse(200, {"error": {"code": 4}}), FakeResponse(200, {"id": 1})))])
    assert c.get_json("https://x/y")[1] == {"id": 1}
    assert sleeps


def test_other_deezer_errors_are_treated_as_not_found():
    c, _ = fake_client([("x", FakeResponse(200, {"error": {"code": 800, "message": "no data"}}))])
    assert c.get_json("https://x/y") == (404, None)


def test_404_is_a_normal_outcome():
    c, _ = fake_client([("missing", FakeResponse(404, None))])
    assert c.get_json("https://missing/z") == (404, None)


def test_gives_up_after_max_retries():
    c, _ = fake_client([("down", FakeResponse(503, None))])
    with pytest.raises(ApiError):
        c.get_json("https://down/z")


def test_unexpected_status_raises():
    c, _ = fake_client([("odd", FakeResponse(418, None))])
    with pytest.raises(ApiError):
        c.get_json("https://odd/z")


def test_client_identifies_itself_with_a_user_agent():
    c, _ = fake_client([])
    assert "release-impact-analytics" in c.session.headers["User-Agent"]
