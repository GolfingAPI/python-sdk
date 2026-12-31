# Golfing API: Python client

The official Python client for the [Golfing API](https://golfingapi.com): golf results since 1860, leaderboards, hole by hole scorecards, shot by shot data, strokes gained, golfer careers, the majors, world rankings and courses, across 45 tours for men, women and seniors.

[Website](https://golfingapi.com) · [Documentation](https://golfingapi.com/documentation/) · [Get a free key](https://golfingapi.com/account/) · [Plans](https://golfingapi.com/pricing/) · [Support](https://golfingapi.com/support/)

```python
from golfingapi import Client

golf = Client("your key")

for event in golf.events.recent().items():
    winners = ", ".join(w["name"] for w in event["winner"])
    print(event["end_date"] or event["start_date"], event["tour_name"], event["name"], winners)
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [an event's result](#an-events-result) · [a golfer's results](#a-golfers-results) · [scorecards](#scorecards) · [every shot](#every-shot-of-an-event) · [strokes gained](#strokes-gained) · [the majors](#the-majors) · [head to head](#head-to-head) · [world ranking](#the-world-ranking) · [live leaderboard](#a-live-leaderboard) · [records](#records) · [keep a copy current](#keep-a-copy-current) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Events** | More than 19,000 on 45 tours, the oldest from 1860 |
| **Results** | Every round, total, money and points |
| **Scorecards** | More than a million rounds, hole by hole |
| **Shots** | More than 5 million holes, stroke by stroke: from, to, distance and what was left |
| **Strokes gained** | Off the tee, on approach, around the green and putting, by round, event and season |
| **Golfers** | Careers, form, majors, rankings, profiles and head to head |
| **Majors** | Every champion of the Masters, PGA Championship, US Open and The Open |
| **Courses** | Where they are, how they play, their hardest holes and who suits them |
| **Now** | Live leaderboards, tee times, fields and events ahead |

How deep an event goes differs. `depth` on each one says whether it has rounds, scorecards or shots.

## Install

```bash
pip install git+https://github.com/GolfingAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://golfingapi.com/account/).
2. Set it as `GOLFING_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from golfingapi import Client

with Client() as golf:
    for event in golf.events.upcoming().items():
        print(event["start_date"], event["name"], event["tour_name"], event["venue"]["course"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
player = golf.players.get("pl_a79ttqvn")
player["name"]                              # "Scottie Scheffler"
player.data                                 # the plain dict
player.meta                                 # paging, and notes on the answer
player.rate_limit.quota_remaining           # calls left, when the API says
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Practice** in [the table below](#every-endpoint), at 1,000 calls a day and 60 a minute, for the seasons from 2024: events, results, golfers, courses, the majors and the world ranking.

A call your plan does not reach raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### An event's result

```python
found = golf.database.search("masters 2026")
for x in found:
    print(x["kind"], x["id"], x["name"])

for row in golf.events.results("ev_jer8246w").items(max=10):
    print(row["pos"], row["player"]["name"], row["rounds"], row["total"], row["to_par"])

golf.events.results("ev_jer8246w", 2)                           # the standings after two rounds
```

### A golfer's results

```python
player = golf.players.list("scheffler")[0]
for row in golf.players.results(player["id"], 2026).items():
    print(row["event"]["start_date"], row["event"]["name"], row["pos"], row["to_par"])

golf.players.career(player["id"])                               # wins, top tens, cuts and money
```

### Scorecards

```python
cards = golf.scorecards.player("ev_7x5aj887", "pl_8p40z0fr")
for card in cards["rounds"]:
    print("round", card["round"], card["strokes"], [h["strokes"] for h in card["holes"]])

golf.scorecards.difficulty("ev_7x5aj887")                       # the holes, hardest first
```

### Every shot of an event

```python
approaches = golf.shots.event("ev_7x5aj887", shot_type="approach", hole_par=4, include="strokes_gained")
for s in approaches.items(max=50):
    print(s["player"]["name"], s["hole"], s["start_yds"], "yards from", s["from"], "to", s["remaining_ft"], "feet", s["strokes_gained"])

golf.shots.event("ev_7x5aj887", sort="strokes_gained")          # the best shots first
```

### Strokes gained

```python
for row in golf.shots.strokes_gained("ev_7x5aj887").items(max=10):
    g = row["per_round"]
    print(row["player"]["name"], g["off_tee"], g["approach"], g["around_green"], g["putting"], g["total"])
```

### The majors

```python
for row in golf.majors.champions("masters").items():
    print(row["year"], [w["name"] for w in row["champion"]], row["winning_total"], "playoff" if row["playoff"] else "")

golf.majors.get("the-open", 2026)
```

### Head to head

```python
h = golf.players.head_to_head("pl_a79ttqvn", "pl_qtzbxzpp")
print(h["player_ahead"], "to", h["other_ahead"], "in", h["events_together"], "events")
for x in h.items(max=5):
    print(x["event"]["start_date"], x["event"]["name"], x["player_pos"], x["other_pos"])
```

### The world ranking

```python
for row in golf.rankings.latest().items(max=10):
    print(row["rank"], row["player"]["name"], row["points_average"], row["move"])

golf.rankings.on("2025-06-01")                                  # as it stood that day
```

`golf.rankings.ratings("women")` is the API's own rating, in strokes a round.

### A live leaderboard

```python
live = golf.events.live("ev_7x5aj887")
print(live["state"], live["round"]["number"], live["round"]["status"])
for row in live.items(max=10):
    print(row["pos"], row["player"]["name"], row["to_par"], "through", row["holes_completed"])
```

### Records

```python
for row in golf.records.rounds("us-main").items(max=10):
    print(row["strokes"], row["player"]["name"], row["event"]["name"], row["event"]["season"])

for row in golf.records.wins(from_season=2010, field="men").items(max=10):
    print(row["rank"], row["player"]["name"], row["wins"])
```

### Keep a copy current

```python
from datetime import datetime, timedelta, timezone

since = datetime.now(timezone.utc) - timedelta(hours=6)
for change in golf.database.changes(since).items():
    print(change["at"], change["kind"], change["what"], change["event"]["name"])
```

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(golf.events.results("ev_jer8246w").items()))
df[["pos", "player.name", "total", "money.amount"]].head(10)
```

## Every endpoint

The 94 endpoints here each link to their own page in the documentation, with every parameter. The last column is the smallest plan that opens a call: Practice is free, and Tour and Championship each include the ones before. The plan also sets the seasons it reads: from 2024, from 1990 and from 1860.

### Events

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `events.list()` | [`GET /v1/events`](https://golfingapi.com/documentation/events/) | Events by tour, season, dates or status | Practice |
| `events.get()` | [`GET /v1/events/{event}`](https://golfingapi.com/documentation/events-event/) | One event: dates, venue, purse, field size and cut | Practice |
| `events.recent()` | [`GET /v1/events/recent`](https://golfingapi.com/documentation/events-recent/) | Events finished in the last days, newest first, with their winners | Practice |
| `events.upcoming()` | [`GET /v1/events/upcoming`](https://golfingapi.com/documentation/events-upcoming/) | Events starting soon | Practice |
| `events.schedule()` | [`GET /v1/schedule`](https://golfingapi.com/documentation/schedule/) | Events starting between two dates, up to 92 days apart, on every tour | Practice |
| `events.results()` | [`GET /v1/events/{event}/results`](https://golfingapi.com/documentation/events-event-results/) | The final result with every round, money and points, or the standings after a `round` | Practice |
| `events.leaderboard()` | [`GET /v1/events/{event}/leaderboard/{round}`](https://golfingapi.com/documentation/events-event-leaderboard-round/) | The standings after a round | Tour |
| `events.live()` | [`GET /v1/events/{event}/live`](https://golfingapi.com/documentation/events-event-live/) | An event being played: the leaderboard, and how many holes each golfer has finished | Tour |
| `events.field()` | [`GET /v1/events/{event}/field`](https://golfingapi.com/documentation/events-event-field/) | Who is in an event, each with an entry status | Practice |
| `events.cut()` | [`GET /v1/events/{event}/cut`](https://golfingapi.com/documentation/events-event-cut/) | The cut line, who made it and who missed | Tour |
| `events.tee_times()` | [`GET /v1/events/{event}/tee-times`](https://golfingapi.com/documentation/events-event-tee-times/) | The groups of each round, with tee times | Tour |
| `events.playoff()` | [`GET /v1/events/{event}/playoff`](https://golfingapi.com/documentation/events-event-playoff/) | The playoff holes and scores, where there was one | Tour |
| `events.preview()` | [`GET /v1/events/{event}/preview`](https://golfingapi.com/documentation/events-event-preview/) | The whole field with rating, form, world ranking and record at the course | Championship |
| `events.weather()` | [`GET /v1/events/{event}/weather`](https://golfingapi.com/documentation/events-event-weather/) | The weather at the course, hour by hour and round by round | Tour |
| `events.waves()` | [`GET /v1/events/{event}/waves`](https://golfingapi.com/documentation/events-event-waves/) | Morning scoring against afternoon scoring in each round | Championship |
| `events.why_empty()` | [`GET /v1/events/{event}/why-empty`](https://golfingapi.com/documentation/events-event-why-empty/) | Why an event has no results | Practice |
| `events.editions()` | [`GET /v1/tournaments/{tournament}/editions`](https://golfingapi.com/documentation/tournaments-tournament-editions/) | The past winners of a tournament, year by year, whatever it was called | Practice |

### Tours

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `tours.list()` | [`GET /v1/tours`](https://golfingapi.com/documentation/tours/) | Every tour, with its first season and how deep it goes | Practice |
| `tours.get()` | [`GET /v1/tours/{tour}`](https://golfingapi.com/documentation/tours-tour/) | One tour: its seasons and event counts | Practice |
| `tours.seasons()` | [`GET /v1/tours/{tour}/seasons`](https://golfingapi.com/documentation/tours-tour-seasons/) | Every season of a tour | Practice |
| `tours.season()` | [`GET /v1/tours/{tour}/seasons/{season}`](https://golfingapi.com/documentation/tours-tour-seasons-season/) | One season: its events in order, with winners | Practice |
| `tours.season_stats()` | [`GET /v1/tours/{tour}/seasons/{season}/stats`](https://golfingapi.com/documentation/tours-tour-seasons-season-stats/) | Every measure of a season, by golfer | Tour |

### Scorecards

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `scorecards.event()` | [`GET /v1/events/{event}/scorecards`](https://golfingapi.com/documentation/events-event-scorecards/) | Every golfer's card for every finished round | Tour |
| `scorecards.player()` | [`GET /v1/events/{event}/players/{player}/scorecard`](https://golfingapi.com/documentation/events-event-players-player-scorecard/) | One golfer's cards for an event | Tour |
| `scorecards.round()` | [`GET /v1/rounds/{round}/holes`](https://golfingapi.com/documentation/rounds-round-holes/) | One round, hole by hole, with par and score | Tour |
| `scorecards.holes()` | [`GET /v1/events/{event}/holes`](https://golfingapi.com/documentation/events-event-holes/) | Each hole's par, scoring average and spread of scores | Tour |
| `scorecards.hole()` | [`GET /v1/events/{event}/holes/{hole}`](https://golfingapi.com/documentation/events-event-holes-hole/) | Every golfer's score on one hole, round by round | Tour |
| `scorecards.difficulty()` | [`GET /v1/events/{event}/hole-difficulty`](https://golfingapi.com/documentation/events-event-hole-difficulty/) | The holes of an event, hardest first | Tour |

### Shots and strokes gained

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `shots.event()` | [`GET /v1/events/{event}/shots`](https://golfingapi.com/documentation/events-event-shots/) | The strokes of an event by round, golfer, hole, kind of shot and outcome | Championship |
| `shots.round()` | [`GET /v1/rounds/{round}/shots`](https://golfingapi.com/documentation/rounds-round-shots/) | Every stroke of a round: from, to, distance and what was left | Championship |
| `shots.player()` | [`GET /v1/events/{event}/players/{player}/shots`](https://golfingapi.com/documentation/events-event-players-player-shots/) | One golfer's strokes across an event | Championship |
| `shots.career()` | [`GET /v1/players/{player}/shots`](https://golfingapi.com/documentation/players-player-shots/) | Every stroke held for a golfer, across events and seasons | Championship |
| `shots.hole()` | [`GET /v1/events/{event}/holes/{hole}/shots`](https://golfingapi.com/documentation/events-event-holes-hole-shots/) | Every stroke anyone played on one hole | Championship |
| `shots.drives()` | [`GET /v1/events/{event}/drives`](https://golfingapi.com/documentation/events-event-drives/) | Every tee shot on par 4s and 5s, with distance and where it finished | Championship |
| `shots.putting()` | [`GET /v1/events/{event}/putting`](https://golfingapi.com/documentation/events-event-putting/) | Putts by golfer and hole | Championship |
| `shots.strokes_gained()` | [`GET /v1/events/{event}/strokes-gained`](https://golfingapi.com/documentation/events-event-strokes-gained/) | Every golfer's strokes gained a round: off the tee, approach, around the green and putting | Championship |
| `shots.baselines()` | [`GET /v1/baselines`](https://golfingapi.com/documentation/baselines/) | The average strokes to hole out from each lie and distance | Championship |
| `shots.score_round()` | [`GET /v1/rounds/score`](https://golfingapi.com/documentation/rounds-score/) | Strokes gained for any round of your own, sent as a line of text | Championship |

### Golfers

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.list()` | [`GET /v1/players`](https://golfingapi.com/documentation/players/) | Golfers by name, country or tour | Practice |
| `players.get()` | [`GET /v1/players/{player}`](https://golfingapi.com/documentation/players-player/) | One golfer: country, birth date and tours played | Practice |
| `players.results()` | [`GET /v1/players/{player}/results`](https://golfingapi.com/documentation/players-player-results/) | Every result of a golfer on every tour, newest first | Practice |
| `players.season()` | [`GET /v1/players/{player}/seasons/{season}`](https://golfingapi.com/documentation/players-player-seasons-season/) | One season of a golfer's results | Practice |
| `players.career()` | [`GET /v1/players/{player}/career`](https://golfingapi.com/documentation/players-player-career/) | Career totals: events, wins, top tens, cuts made and money | Tour |
| `players.majors()` | [`GET /v1/players/{player}/majors`](https://golfingapi.com/documentation/players-player-majors/) | A golfer's record in the majors | Practice |
| `players.form()` | [`GET /v1/players/{player}/form`](https://golfingapi.com/documentation/players-player-form/) | The last ten finishes and the scoring trend | Tour |
| `players.head_to_head()` | [`GET /v1/players/{player}/versus/{other}`](https://golfingapi.com/documentation/players-player-versus-other/) | Every event two golfers both played, and who finished ahead | Tour |
| `players.rankings()` | [`GET /v1/players/{player}/rankings`](https://golfingapi.com/documentation/players-player-rankings/) | A golfer's world ranking over time | Tour |
| `players.rating_history()` | [`GET /v1/players/{player}/rating-history`](https://golfingapi.com/documentation/players-player-rating-history/) | A golfer's rating now, at its peak and after every event | Championship |
| `players.tournament_stats()` | [`GET /v1/players/{player}/tournament-stats`](https://golfingapi.com/documentation/players-player-tournament-stats/) | Birdies, fairways, greens and putts, event by event | Tour |
| `players.season_stats()` | [`GET /v1/players/{player}/season-stats`](https://golfingapi.com/documentation/players-player-season-stats/) | A golfer's season measures, with the rank in each | Tour |
| `players.strokes_gained()` | [`GET /v1/players/{player}/strokes-gained`](https://golfingapi.com/documentation/players-player-strokes-gained/) | Strokes gained a round, season by season and event by event | Championship |
| `players.par_types()` | [`GET /v1/players/{player}/par-types`](https://golfingapi.com/documentation/players-player-par-types/) | Scoring on par 3s, 4s and 5s | Championship |
| `players.splits()` | [`GET /v1/players/{player}/splits`](https://golfingapi.com/documentation/players-player-splits/) | Front and back nine, and each round of an event | Championship |
| `players.resilience()` | [`GET /v1/players/{player}/resilience`](https://golfingapi.com/documentation/players-player-resilience/) | How often a bogey is followed by a birdie, and the longest runs | Championship |
| `players.conversion()` | [`GET /v1/players/{player}/conversion`](https://golfingapi.com/documentation/players-player-conversion/) | How often leads and top five starts became wins | Championship |
| `players.consistency()` | [`GET /v1/players/{player}/consistency`](https://golfingapi.com/documentation/players-player-consistency/) | The spread of a golfer's rounds against the field | Championship |
| `players.course_fit()` | [`GET /v1/players/{player}/course-fit`](https://golfingapi.com/documentation/players-player-course-fit/) | A golfer's courses from best to worst | Championship |
| `players.weather_splits()` | [`GET /v1/players/{player}/weather-splits`](https://golfingapi.com/documentation/players-player-weather-splits/) | A golfer's rounds in wind, heat, cold and rain | Championship |
| `players.waves()` | [`GET /v1/players/{player}/waves`](https://golfingapi.com/documentation/players-player-waves/) | What the tee time draw was worth, event by event | Championship |

### Rankings and ratings

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `rankings.latest()` | [`GET /v1/rankings`](https://golfingapi.com/documentation/rankings/) | The latest world ranking | Practice |
| `rankings.on()` | [`GET /v1/rankings/{date}`](https://golfingapi.com/documentation/rankings-date/) | The world ranking as it stood on a day | Tour |
| `rankings.ratings()` | [`GET /v1/ratings`](https://golfingapi.com/documentation/ratings/) | Active golfers by the API's own rating: strokes a round better than the average | Championship |

### Majors

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `majors.list()` | [`GET /v1/majors`](https://golfingapi.com/documentation/majors/) | The majors, and the years held for each | Practice |
| `majors.champions()` | [`GET /v1/majors/{major}/champions`](https://golfingapi.com/documentation/majors-major-champions/) | Every champion: `masters`, `pga-championship`, `us-open` or `the-open` | Practice |
| `majors.get()` | [`GET /v1/majors/{major}/{year}`](https://golfingapi.com/documentation/majors-major-year/) | One major: venue, field and results | Practice |

### Courses

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `courses.list()` | [`GET /v1/courses`](https://golfingapi.com/documentation/courses/) | Courses by name or country, with par and yardage | Practice |
| `courses.get()` | [`GET /v1/courses/{course}`](https://golfingapi.com/documentation/courses-course/) | One course | Practice |
| `courses.events()` | [`GET /v1/courses/{course}/events`](https://golfingapi.com/documentation/courses-course-events/) | Every event held at a course | Practice |
| `courses.scoring()` | [`GET /v1/courses/{course}/scoring`](https://golfingapi.com/documentation/courses-course-scoring/) | How the field scored there, event by event and hole by hole | Tour |
| `courses.hardest_holes()` | [`GET /v1/courses/{course}/hardest-holes`](https://golfingapi.com/documentation/courses-course-hardest-holes/) | A course's holes, hardest first, over every event | Championship |
| `courses.trends()` | [`GET /v1/courses/{course}/trends`](https://golfingapi.com/documentation/courses-course-trends/) | Scoring at a course, season by season | Championship |
| `courses.fit()` | [`GET /v1/courses/{course}/fit`](https://golfingapi.com/documentation/courses-course-fit/) | The golfers who score best at a course | Championship |
| `courses.shot_summary()` | [`GET /v1/courses/{course}/shots/summary`](https://golfingapi.com/documentation/courses-course-shots-summary/) | How each hole plays: tee shots, fairways, approaches and greens | Championship |
| `courses.hole_map()` | [`GET /v1/courses/{course}/holes/{hole}/map`](https://golfingapi.com/documentation/courses-course-holes-hole-map/) | One hole drawn from where every tracked shot finished | Championship |

### Statistics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `stats.event()` | [`GET /v1/events/{event}/stats`](https://golfingapi.com/documentation/events-event-stats/) | Every golfer of an event: scores, fairways, greens, putts and driving | Tour |
| `stats.event_player()` | [`GET /v1/events/{event}/players/{player}/stats`](https://golfingapi.com/documentation/events-event-players-player-stats/) | One golfer's figures for an event | Tour |
| `stats.event_leaders()` | [`GET /v1/events/{event}/stats/leaders`](https://golfingapi.com/documentation/events-event-stats-leaders/) | The leaders of an event in each figure | Tour |
| `stats.measures()` | [`GET /v1/stats`](https://golfingapi.com/documentation/stats/) | Every season measure held, with its tours and seasons | Tour |
| `stats.table()` | [`GET /v1/stats/{measure}/{tour}/{season}`](https://golfingapi.com/documentation/stats-measure-tour-season/) | One measure's table for a tour and season | Tour |
| `stats.trends()` | [`GET /v1/stats/trends`](https://golfingapi.com/documentation/stats-trends/) | The golfers whose rating moved most | Championship |
| `stats.consistency()` | [`GET /v1/stats/consistency`](https://golfingapi.com/documentation/stats-consistency/) | The steadiest golfers of the last two years | Championship |
| `stats.closers()` | [`GET /v1/stats/closers`](https://golfingapi.com/documentation/stats-closers/) | Golfers by how often a final round lead became a win | Championship |
| `stats.event_difficulty()` | [`GET /v1/stats/event-difficulty`](https://golfingapi.com/documentation/stats-event-difficulty/) | The hardest or easiest events | Championship |
| `stats.age_curves()` | [`GET /v1/stats/age-curves`](https://golfingapi.com/documentation/stats-age-curves/) | How golfers perform by age | Championship |
| `stats.weather()` | [`GET /v1/stats/weather`](https://golfingapi.com/documentation/stats-weather/) | What wind, cold and rain cost | Championship |
| `stats.travel()` | [`GET /v1/stats/travel`](https://golfingapi.com/documentation/stats-travel/) | What distance, clock change and rest cost | Championship |

### Records

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `records.rounds()` | [`GET /v1/records/rounds`](https://golfingapi.com/documentation/records-rounds/) | The lowest rounds, by tour or course | Tour |
| `records.wins()` | [`GET /v1/records/wins`](https://golfingapi.com/documentation/records-wins/) | Golfers by tournaments won | Tour |
| `records.margins()` | [`GET /v1/records/margins`](https://golfingapi.com/documentation/records-margins/) | The widest winning margins | Tour |

### Search, changes and coverage

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.search()` | [`GET /v1/search`](https://golfingapi.com/documentation/search/) | Tours, events, golfers and courses by name | Practice |
| `database.changes()` | [`GET /v1/changes`](https://golfingapi.com/documentation/changes/) | New results, cards and corrections since a time, up to 7 days back | Tour |
| `database.coverage()` | [`GET /v1/coverage`](https://golfingapi.com/documentation/coverage/) | What is held, tour by tour | Practice |
| `database.status()` | [`GET /v1/status`](https://golfingapi.com/documentation/status/) | The service, and how fresh each tour is | Practice |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://golfingapi.com/documentation/usage/) | The plan, calls used and the limits | Practice |

## Paging

Long lists come up to 50 rows a page. `items()` walks all of them, fetching as it goes:

```python
for row in golf.players.results("pl_a79ttqvn").items():         # every result
    ...
for row in golf.players.results("pl_a79ttqvn").items(max=20):  # the last 20
    ...
for page in golf.rankings.latest().pages():
    print(page.meta["count"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from golfingapi import AsyncClient

async def main():
    async with AsyncClient() as golf:
        a, b = await asyncio.gather(golf.players.get("pl_a79ttqvn"), golf.players.get("pl_qtzbxzpp"))
        print(a["name"], b["name"])
        page = await golf.events.recent()
        async for event in page.items():
            print(event["name"], [w["name"] for w in event["winner"]])

asyncio.run(main())
```

## Errors

Every error extends `GolfingAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the season is on a bigger plan, which `plan_needed` names |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from golfingapi import NotFoundError, UpgradeRequiredError

try:
    event = golf.events.get("ev_jer8246w")
except NotFoundError:
    print("No such event")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://golfingapi.com/documentation/errors/).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `golf.last_rate_limit` holds the limits from the last answer, and `golf.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://golfingapi.com/documentation/plans-and-limits/).

## Settings

```python
Client(
    api_key=None,          # or GOLFING_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `golf.get("/v1/players/{player}/majors", {"player": "pl_a79ttqvn"})`.

## Questions

**Is there a free golf API?** Yes. A [free key](https://golfingapi.com/account/) reads events and results since 2024, golfers, courses, the majors and the world ranking, at 1,000 calls a day.

**Does it have shot by shot data?** Yes, on the Championship plan: every stroke of the tracked events, with its lie, distance, what was left and strokes gained.

**Does it have live golf scores?** Yes, from the Tour plan, through `golf.events.live(id)`.

**Does it cover women's and seniors' golf?** Yes. Tours, records and ratings take `field="women"` or `field="seniors"`.

**Can I work out strokes gained for my own round?** Yes, on the Championship plan: `golf.shots.score_round("4:t410,f150,g18,g2;3:t185,g25,g3")`. Each hole is its par and the lie and distance left before each shot, `t` for tee, `f` fairway and `g` green. The [documentation](https://golfingapi.com/documentation/rounds-score/) has the rest.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://golfingapi.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://golfingapi.com/support). For this client, open an [issue](https://github.com/GolfingAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://golfingapi.com/terms).
