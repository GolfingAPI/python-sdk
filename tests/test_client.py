from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import golfingapi
from golfingapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    GolfingAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(golf, q):
    q.page({})
    golf.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.golfingapi.com/v1/usage"
    assert "key_test" not in repr(golf)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("GOLFING_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(GolfingAPIError, match="free key"):
            golfingapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("GOLFING_API_KEY", " key_env ")
    assert golfingapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(golf, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    golf.events.schedule(date(2026, 12, 1), late, per_page=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "per_page": "10"}
    q.page([])
    golf.database.changes(datetime(2026, 12, 24, 16, 0, tzinfo=timezone(timedelta(hours=7))), kind="results")
    assert (q.path(), q.query()) == ("/v1/changes", {"since": "2026-12-24T09:00:00Z", "kind": "results"})
    q.page([])
    golf.records.wins("us-main", from_season=2010, to_season=2020)
    assert (q.path(), q.query()) == ("/v1/records/wins", {"tour": "us-main", "from": "2010", "to": "2020"})
    q.page([])
    golf.players.results("pl_1", with_="travel")
    assert q.query() == {"with": "travel"}
    q.page([])
    golf.rankings.on(date(2025, 6, 1))
    assert (q.path(), q.query()) == ("/v1/rankings/2025-06-01", {})


def test_ids_are_escaped_and_required(golf, q):
    q.page({})
    golf.players.get("a/b c?")
    assert q.path() == "/v1/players/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="player is required"):
        golf.players.get("")


def test_an_answer_behaves_like_its_data(golf, q):
    q.json(200, {"data": {"name": "Scottie Scheffler", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = golf.players.get("pl_a79ttqvn")
    assert p["name"] == "Scottie Scheffler" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == golfingapi.RateLimit(10, 9, 12, 49) == golf.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(golf, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = golf.events.get("mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == golfingapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(golf, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(golf.players.list(country="USA").items()) == [1, 2, 3]
    assert q.query() == {"country": "USA", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(golf, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(golf.players.list("scheffler", page=3).items()) == [1, 2]
    assert q.query() == {"q": "scheffler", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(golf, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(golf.players.results("pl_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/players/pl_1/results", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(golf, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(golf.events.recent().items(max=3)) == [1, 2, 3]
    assert list(golfingapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(golf, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(golf.events.upcoming().items()) == [1, 2]
    assert q.query() == {"page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(golf, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(golf.events.recent().items()) == [1] and len(q.requests) == 1


def test_rows_beside_other_details_are_found(golf, q):
    q.page({"events_together": 2, "player_ahead": 1, "events": [1, 2]})
    h = golf.players.head_to_head("pl_1", "pl_2")
    assert h["events_together"] == 2 and list(h.items()) == [1, 2]
    assert q.path() == "/v1/players/pl_1/versus/pl_2"


def test_a_count_named_matches_is_not_taken_for_rows(golf, q):
    q.page({"id": "pl_1", "events": 210})
    assert list(golf.players.get("pl_1").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(golf, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(golf.events.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(golf, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan_needed="archive")
    with pytest.raises(cls) as e:
        golf.events.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "archive"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(golf, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        golf.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        golf.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(golf, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    golf.events.recent()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(golf, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        golf.events.recent()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(golf, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert golf.events.recent().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        golf.events.recent()


def test_any_path_can_be_asked_for_directly(golf, q):
    q.page({})
    golf.get("v1/players/{player}/results", {"player": "pl_1", "season": 2026})
    assert (q.path(), q.query()) == ("/v1/players/pl_1/results", {"season": "2026"})
