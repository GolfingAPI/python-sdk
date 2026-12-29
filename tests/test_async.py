from __future__ import annotations

import pytest

from golfingapi import QuotaExceededError


@pytest.mark.asyncio
async def test_pages_and_filters(agolf, q):
    q.page([1], next_cursor="c_2")
    q.page([2], next_cursor=None)
    page = await agolf.players.list(country="USA")
    assert [m async for m in page.items()] == [1, 2]
    assert q.query() == {"country": "USA", "cursor": "c_2"}


@pytest.mark.asyncio
async def test_items_stop_at_max_without_fetching_more(agolf, q):
    q.page([1, 2, 3], next_cursor="c_2")
    page = await agolf.events.recent()
    assert [m async for m in page.items(max=2)] == [1, 2] and len(q.requests) == 1
    assert page.has_more


@pytest.mark.asyncio
async def test_waits_out_the_minute_but_not_the_quota(agolf, q, slept):
    q.error(429, "rate_limited", {"retry-after": "2"})
    q.page({"name": "Scottie Scheffler"})
    assert (await agolf.players.get("pl_a79ttqvn"))["name"] == "Scottie Scheffler"
    q.error(429, "quota_exceeded", {"retry-after": "2"})
    with pytest.raises(QuotaExceededError):
        await agolf.players.get("pl_a79ttqvn")
    assert slept == [2.0]
