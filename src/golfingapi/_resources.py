"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~golfingapi.Client` a call returns a :class:`~golfingapi.Response`, on
:class:`~golfingapi.AsyncClient` an awaitable :class:`~golfingapi.AsyncResponse`.

Each description ends with the smallest plan that opens it, and Practice is the free one: https://golfingapi.com/pricing/

Ids start with what they name: ``ev_`` an event, ``pl_`` a golfer and ``rd_`` a round. A tour has a short name, such as
``us-main``. ``field`` is ``men``, ``women`` or ``seniors``. ``from_season`` and ``to_season`` are years, both included.
``as_of`` gives the answer as it stood on a past day. A page holds up to 50 rows.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" and "with" are words Python keeps for itself, so the methods use other names.
        named = {{"date_from": "from", "date_to": "to", "from_season": "from", "to_season": "to", "with_": "with"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Events(_Resource[R]):
    """Events: results, leaderboards, fields and tee times."""

    def list(self, tour: Optional[str] = None, season: Optional[int] = None, *, date_from: Optional[Day] = None,
             date_to: Optional[Day] = None, status: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events``: events by tour, season, dates or status. Plan: Practice."""
        return self._get("/v1/events", tour=tour, season=season, date_from=date_from, date_to=date_to, status=status,
                         per_page=per_page, page=page, cursor=cursor)

    def get(self, event_id: str) -> R:
        """``GET /v1/events/{event}``: one event: dates, venue, purse, field size and cut. Plan: Practice."""
        return self._get("/v1/events/{event}", event=event_id)

    def recent(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/events/recent``: events finished in the last days, newest first, with their winners.
        Plan: Practice."""
        return self._get("/v1/events/recent", per_page=per_page, page=page, cursor=cursor)

    def upcoming(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/events/upcoming``: events starting soon. Plan: Practice."""
        return self._get("/v1/events/upcoming", per_page=per_page, page=page, cursor=cursor)

    def schedule(self, date_from: Day, date_to: Day, *, tour: Optional[str] = None, per_page: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/schedule``: events starting between two dates, up to 92 days apart, on every tour. Plan:
        Practice."""
        return self._get("/v1/schedule", date_from=date_from, date_to=date_to, tour=tour, per_page=per_page,
                         page=page, cursor=cursor)

    def results(self, event_id: str, round: Optional[Union[int, str]] = None, *, player: Optional[str] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/results``: the final result with every round, money and points, or the
        standings after a ``round``. Plan: Practice."""
        return self._get("/v1/events/{event}/results", event=event_id, round=round, player=player, per_page=per_page,
                         page=page, cursor=cursor)

    def leaderboard(self, event_id: str, round: Union[int, str], *, per_page: Optional[int] = None,  # noqa: A002
                    page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/leaderboard/{round}``: the standings after a round. Plan: Tour."""
        return self._get("/v1/events/{event}/leaderboard/{round}", event=event_id, round=round, per_page=per_page,
                         page=page, cursor=cursor)

    def live(self, event_id: str, *, include: Optional[str] = None, player: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/live``: an event being played: the leaderboard, and how many holes each
        golfer has finished. Plan: Tour."""
        return self._get("/v1/events/{event}/live", event=event_id, include=include, player=player, per_page=per_page,
                         page=page, cursor=cursor)

    def field(self, event_id: str, status: Optional[str] = None, *, as_of: Optional[Day] = None) -> R:
        """``GET /v1/events/{event}/field``: who is in an event, each with an entry status. Plan: Practice."""
        return self._get("/v1/events/{event}/field", event=event_id, status=status, as_of=as_of)

    def cut(self, event_id: str) -> R:
        """``GET /v1/events/{event}/cut``: the cut line, who made it and who missed. Plan: Tour."""
        return self._get("/v1/events/{event}/cut", event=event_id)

    def tee_times(self, event_id: str, round: Optional[Union[int, str]] = None, *, player: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/tee-times``: the groups of each round, with tee times. Plan: Tour."""
        return self._get("/v1/events/{event}/tee-times", event=event_id, round=round, player=player)

    def playoff(self, event_id: str) -> R:
        """``GET /v1/events/{event}/playoff``: the playoff holes and scores, where there was one. Plan:
        Tour."""
        return self._get("/v1/events/{event}/playoff", event=event_id)

    def preview(self, event_id: str, sort: Optional[str] = None, *, as_of: Optional[Day] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/preview``: the whole field with rating, form, world ranking and record at
        the course. Plan: Championship."""
        return self._get("/v1/events/{event}/preview", event=event_id, sort=sort, as_of=as_of, per_page=per_page,
                         page=page, cursor=cursor)

    def weather(self, event_id: str) -> R:
        """``GET /v1/events/{event}/weather``: the weather at the course, hour by hour and round by round.
        Plan: Tour."""
        return self._get("/v1/events/{event}/weather", event=event_id)

    def waves(self, event_id: str) -> R:
        """``GET /v1/events/{event}/waves``: morning scoring against afternoon scoring in each round. Plan:
        Championship."""
        return self._get("/v1/events/{event}/waves", event=event_id)

    def why_empty(self, event_id: str) -> R:
        """``GET /v1/events/{event}/why-empty``: why an event has no results. Plan: Practice."""
        return self._get("/v1/events/{event}/why-empty", event=event_id)

    def editions(self, tournament_id: str, player: Optional[str] = None, *, from_season: Optional[int] = None,
                 to_season: Optional[int] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/tournaments/{tournament}/editions``: the past winners of a tournament, year by year,
        whatever it was called. Plan: Practice."""
        return self._get("/v1/tournaments/{tournament}/editions", tournament=tournament_id, player=player,
                         from_season=from_season, to_season=to_season, per_page=per_page, page=page, cursor=cursor)


class Tours(_Resource[R]):
    """Tours and their seasons."""

    def list(self, *, per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/tours``: every tour, with its first season and how deep it goes. Plan: Practice."""
        return self._get("/v1/tours", per_page=per_page, page=page, cursor=cursor)

    def get(self, tour: str) -> R:
        """``GET /v1/tours/{tour}``: one tour: its seasons and event counts. Plan: Practice."""
        return self._get("/v1/tours/{tour}", tour=tour)

    def seasons(self, tour: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/tours/{tour}/seasons``: every season of a tour. Plan: Practice."""
        return self._get("/v1/tours/{tour}/seasons", tour=tour, per_page=per_page, page=page, cursor=cursor)

    def season(self, tour: str, season: int) -> R:
        """``GET /v1/tours/{tour}/seasons/{season}``: one season: its events in order, with winners. Plan:
        Practice."""
        return self._get("/v1/tours/{tour}/seasons/{season}", tour=tour, season=season)

    def season_stats(self, tour: str, season: int, *, per_page: Optional[int] = None, page: Optional[int] = None,
                     cursor: Optional[str] = None) -> R:
        """``GET /v1/tours/{tour}/seasons/{season}/stats``: every measure of a season, by golfer. Plan:
        Tour."""
        return self._get("/v1/tours/{tour}/seasons/{season}/stats", tour=tour, season=season, per_page=per_page,
                         page=page, cursor=cursor)


class Scorecards(_Resource[R]):
    """Scorecards, hole by hole."""

    def event(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/scorecards``: every golfer's card for every finished round. Plan: Tour."""
        return self._get("/v1/events/{event}/scorecards", event=event_id, per_page=per_page, page=page, cursor=cursor)

    def player(self, event_id: str, player_id: str) -> R:
        """``GET /v1/events/{event}/players/{player}/scorecard``: one golfer's cards for an event. Plan:
        Tour."""
        return self._get("/v1/events/{event}/players/{player}/scorecard", event=event_id, player=player_id)

    def round(self, round_id: Union[int, str]) -> R:  # noqa: A002
        """``GET /v1/rounds/{round}/holes``: one round, hole by hole, with par and score. Plan: Tour."""
        return self._get("/v1/rounds/{round}/holes", round=round_id)

    def holes(self, event_id: str) -> R:
        """``GET /v1/events/{event}/holes``: each hole's par, scoring average and spread of scores. Plan:
        Tour."""
        return self._get("/v1/events/{event}/holes", event=event_id)

    def hole(self, event_id: str, hole: int) -> R:
        """``GET /v1/events/{event}/holes/{hole}``: every golfer's score on one hole, round by round. Plan:
        Tour."""
        return self._get("/v1/events/{event}/holes/{hole}", event=event_id, hole=hole)

    def difficulty(self, event_id: str) -> R:
        """``GET /v1/events/{event}/hole-difficulty``: the holes of an event, hardest first. Plan: Tour."""
        return self._get("/v1/events/{event}/hole-difficulty", event=event_id)


class Shots(_Resource[R]):
    """Every stroke, and strokes gained."""

    def event(self, event_id: str, *, round: Optional[Union[int, str]] = None, player: Optional[str] = None,
              hole: Optional[int] = None, hole_par: Optional[int] = None, shot_type: Optional[str] = None,
              outcome: Optional[str] = None, from_position: Optional[str] = None, to_position: Optional[str] = None,
              include: Optional[str] = None, sort: Optional[str] = None, order: Optional[str] = None,
              per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/shots``: the strokes of an event by round, golfer, hole, kind of shot and
        outcome. ``include="strokes_gained"`` adds what each was worth. Plan: Championship."""
        return self._get("/v1/events/{event}/shots", event=event_id, round=round, player=player, hole=hole,
                         hole_par=hole_par, shot_type=shot_type, outcome=outcome, from_position=from_position,
                         to_position=to_position, include=include, sort=sort, order=order, per_page=per_page,
                         page=page, cursor=cursor)

    def round(self, round_id: Union[int, str], *, include: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/rounds/{round}/shots``: every stroke of a round: from, to, distance and what was left.
        Plan: Championship."""
        return self._get("/v1/rounds/{round}/shots", round=round_id, include=include)

    def player(self, event_id: str, player_id: str) -> R:
        """``GET /v1/events/{event}/players/{player}/shots``: one golfer's strokes across an event. Plan:
        Championship."""
        return self._get("/v1/events/{event}/players/{player}/shots", event=event_id, player=player_id)

    def career(self, player_id: str, *, tour: Optional[str] = None, season: Optional[int] = None,
               from_season: Optional[int] = None, to_season: Optional[int] = None, shot_type: Optional[str] = None,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/shots``: every stroke held for a golfer, across events and seasons.
        Plan: Championship."""
        return self._get("/v1/players/{player}/shots", player=player_id, tour=tour, season=season,
                         from_season=from_season, to_season=to_season, shot_type=shot_type, per_page=per_page,
                         page=page, cursor=cursor)

    def hole(self, event_id: str, hole: int, *, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/holes/{hole}/shots``: every stroke anyone played on one hole. Plan:
        Championship."""
        return self._get("/v1/events/{event}/holes/{hole}/shots", event=event_id, hole=hole, per_page=per_page,
                         page=page, cursor=cursor)

    def drives(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/drives``: every tee shot on par 4s and 5s, with distance and where it
        finished. Plan: Championship."""
        return self._get("/v1/events/{event}/drives", event=event_id, per_page=per_page, page=page, cursor=cursor)

    def putting(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/putting``: putts by golfer and hole. Plan: Championship."""
        return self._get("/v1/events/{event}/putting", event=event_id, per_page=per_page, page=page, cursor=cursor)

    def strokes_gained(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                       cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/strokes-gained``: every golfer's strokes gained a round: off the tee,
        approach, around the green and putting. Plan: Championship."""
        return self._get("/v1/events/{event}/strokes-gained", event=event_id, per_page=per_page, page=page,
                         cursor=cursor)

    def baselines(self, tour: Optional[str] = None, *, from_season: Optional[int] = None,
                  to_season: Optional[int] = None, lie: Optional[str] = None, per_page: Optional[int] = None,
                  page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/baselines``: the average strokes to hole out from each lie and distance. Plan:
        Championship."""
        return self._get("/v1/baselines", tour=tour, from_season=from_season, to_season=to_season, lie=lie,
                         per_page=per_page, page=page, cursor=cursor)

    def score_round(self, shots: str, *, tour: Optional[str] = None, from_season: Optional[int] = None,
                    to_season: Optional[int] = None, units: Optional[str] = None) -> R:
        """``GET /v1/rounds/score``: strokes gained for any round of your own, sent as a line of text. Plan:
        Championship."""
        return self._get("/v1/rounds/score", shots=shots, tour=tour, from_season=from_season, to_season=to_season,
                         units=units)


class Players(_Resource[R]):
    """Golfers: results, careers, form and profiles."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, tour: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: golfers by name, country or tour. Plan: Practice."""
        return self._get("/v1/players", q=q, country=country, tour=tour, per_page=per_page, page=page, cursor=cursor)

    def get(self, player_id: str) -> R:
        """``GET /v1/players/{player}``: one golfer: country, birth date and tours played. Plan: Practice."""
        return self._get("/v1/players/{player}", player=player_id)

    def results(self, player_id: str, season: Optional[int] = None, *, tour: Optional[str] = None,
                with_: Optional[str] = None, as_of: Optional[Day] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/results``: every result of a golfer on every tour, newest first. Plan:
        Practice."""
        return self._get("/v1/players/{player}/results", player=player_id, season=season, tour=tour, with_=with_,
                         as_of=as_of, per_page=per_page, page=page, cursor=cursor)

    def season(self, player_id: str, season: int) -> R:
        """``GET /v1/players/{player}/seasons/{season}``: one season of a golfer's results. Plan: Practice."""
        return self._get("/v1/players/{player}/seasons/{season}", player=player_id, season=season)

    def career(self, player_id: str, *, as_of: Optional[Day] = None) -> R:
        """``GET /v1/players/{player}/career``: career totals: events, wins, top tens, cuts made and money.
        Plan: Tour."""
        return self._get("/v1/players/{player}/career", player=player_id, as_of=as_of)

    def majors(self, player_id: str) -> R:
        """``GET /v1/players/{player}/majors``: a golfer's record in the majors. Plan: Practice."""
        return self._get("/v1/players/{player}/majors", player=player_id)

    def form(self, player_id: str, *, as_of: Optional[Day] = None) -> R:
        """``GET /v1/players/{player}/form``: the last ten finishes and the scoring trend. Plan: Tour."""
        return self._get("/v1/players/{player}/form", player=player_id, as_of=as_of)

    def head_to_head(self, player_id: str, other_id: str, *, per_page: Optional[int] = None,
                     page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/versus/{other}``: every event two golfers both played, and who finished
        ahead. Plan: Tour."""
        return self._get("/v1/players/{player}/versus/{other}", player=player_id, other=other_id, per_page=per_page,
                         page=page, cursor=cursor)

    def rankings(self, player_id: str, *, as_of: Optional[Day] = None) -> R:
        """``GET /v1/players/{player}/rankings``: a golfer's world ranking over time. Plan: Tour."""
        return self._get("/v1/players/{player}/rankings", player=player_id, as_of=as_of)

    def rating_history(self, player_id: str, *, as_of: Optional[Day] = None, per_page: Optional[int] = None,
                       page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/rating-history``: a golfer's rating now, at its peak and after every
        event. Plan: Championship."""
        return self._get("/v1/players/{player}/rating-history", player=player_id, as_of=as_of, per_page=per_page,
                         page=page, cursor=cursor)

    def tournament_stats(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                         cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/tournament-stats``: birdies, fairways, greens and putts, event by event.
        Plan: Tour."""
        return self._get("/v1/players/{player}/tournament-stats", player=player_id, per_page=per_page, page=page,
                         cursor=cursor)

    def season_stats(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                     cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/season-stats``: a golfer's season measures, with the rank in each. Plan:
        Tour."""
        return self._get("/v1/players/{player}/season-stats", player=player_id, per_page=per_page, page=page,
                         cursor=cursor)

    def strokes_gained(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                       cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/strokes-gained``: strokes gained a round, season by season and event by
        event. Plan: Championship."""
        return self._get("/v1/players/{player}/strokes-gained", player=player_id, per_page=per_page, page=page,
                         cursor=cursor)

    def par_types(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/par-types``: scoring on par 3s, 4s and 5s. Plan: Championship."""
        return self._get("/v1/players/{player}/par-types", player=player_id, per_page=per_page, page=page,
                         cursor=cursor)

    def splits(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/splits``: front and back nine, and each round of an event. Plan:
        Championship."""
        return self._get("/v1/players/{player}/splits", player=player_id, per_page=per_page, page=page, cursor=cursor)

    def resilience(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                   cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/resilience``: how often a bogey is followed by a birdie, and the longest
        runs. Plan: Championship."""
        return self._get("/v1/players/{player}/resilience", player=player_id, per_page=per_page, page=page,
                         cursor=cursor)

    def conversion(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                   cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/conversion``: how often leads and top five starts became wins. Plan:
        Championship."""
        return self._get("/v1/players/{player}/conversion", player=player_id, per_page=per_page, page=page,
                         cursor=cursor)

    def consistency(self, player_id: str) -> R:
        """``GET /v1/players/{player}/consistency``: the spread of a golfer's rounds against the field. Plan:
        Championship."""
        return self._get("/v1/players/{player}/consistency", player=player_id)

    def course_fit(self, player_id: str, *, as_of: Optional[Day] = None, per_page: Optional[int] = None,
                   page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/course-fit``: a golfer's courses from best to worst. Plan:
        Championship."""
        return self._get("/v1/players/{player}/course-fit", player=player_id, as_of=as_of, per_page=per_page,
                         page=page, cursor=cursor)

    def weather_splits(self, player_id: str) -> R:
        """``GET /v1/players/{player}/weather-splits``: a golfer's rounds in wind, heat, cold and rain. Plan:
        Championship."""
        return self._get("/v1/players/{player}/weather-splits", player=player_id)

    def waves(self, player_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{player}/waves``: what the tee time draw was worth, event by event. Plan:
        Championship."""
        return self._get("/v1/players/{player}/waves", player=player_id, per_page=per_page, page=page, cursor=cursor)


class Rankings(_Resource[R]):
    """The world ranking and the API's own ratings."""

    def latest(self, *, as_of: Optional[Day] = None, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings``: the latest world ranking. Plan: Practice."""
        return self._get("/v1/rankings", as_of=as_of, per_page=per_page, page=page, cursor=cursor)

    def on(self, date: Day, *, per_page: Optional[int] = None, page: Optional[int] = None,
           cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings/{date}``: the world ranking as it stood on a day. Plan: Tour."""
        return self._get("/v1/rankings/{date}", date=date, per_page=per_page, page=page, cursor=cursor)

    def ratings(self, field: Optional[str] = None, *, country: Optional[str] = None, as_of: Optional[Day] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/ratings``: active golfers by the API's own rating: strokes a round better than the
        average. Plan: Championship."""
        return self._get("/v1/ratings", field=field, country=country, as_of=as_of, per_page=per_page, page=page,
                         cursor=cursor)


class Majors(_Resource[R]):
    """The four majors."""

    def list(self) -> R:
        """``GET /v1/majors``: the majors, and the years held for each. Plan: Practice."""
        return self._get("/v1/majors")

    def champions(self, major: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/majors/{major}/champions``: every champion: ``masters``, ``pga-championship``,
        ``us-open`` or ``the-open``. Plan: Practice."""
        return self._get("/v1/majors/{major}/champions", major=major, per_page=per_page, page=page, cursor=cursor)

    def get(self, major: str, year: int) -> R:
        """``GET /v1/majors/{major}/{year}``: one major: venue, field and results. Plan: Practice."""
        return self._get("/v1/majors/{major}/{year}", major=major, year=year)


class Courses(_Resource[R]):
    """Courses and how they play."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/courses``: courses by name or country, with par and yardage. Plan: Practice."""
        return self._get("/v1/courses", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, course_id: str) -> R:
        """``GET /v1/courses/{course}``: one course. Plan: Practice."""
        return self._get("/v1/courses/{course}", course=course_id)

    def events(self, course_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/courses/{course}/events``: every event held at a course. Plan: Practice."""
        return self._get("/v1/courses/{course}/events", course=course_id, per_page=per_page, page=page, cursor=cursor)

    def scoring(self, course_id: str) -> R:
        """``GET /v1/courses/{course}/scoring``: how the field scored there, event by event and hole by hole.
        Plan: Tour."""
        return self._get("/v1/courses/{course}/scoring", course=course_id)

    def hardest_holes(self, course_id: str) -> R:
        """``GET /v1/courses/{course}/hardest-holes``: a course's holes, hardest first, over every event.
        Plan: Championship."""
        return self._get("/v1/courses/{course}/hardest-holes", course=course_id)

    def trends(self, course_id: str) -> R:
        """``GET /v1/courses/{course}/trends``: scoring at a course, season by season. Plan: Championship."""
        return self._get("/v1/courses/{course}/trends", course=course_id)

    def fit(self, course_id: str, *, min_rounds: Optional[int] = None, as_of: Optional[Day] = None,
            per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/courses/{course}/fit``: the golfers who score best at a course. Plan: Championship."""
        return self._get("/v1/courses/{course}/fit", course=course_id, min_rounds=min_rounds, as_of=as_of,
                         per_page=per_page, page=page, cursor=cursor)

    def shot_summary(self, course_id: str, *, tour: Optional[str] = None, from_season: Optional[int] = None,
                     to_season: Optional[int] = None, hole: Optional[int] = None) -> R:
        """``GET /v1/courses/{course}/shots/summary``: how each hole plays: tee shots, fairways, approaches
        and greens. Plan: Championship."""
        return self._get("/v1/courses/{course}/shots/summary", course=course_id, tour=tour, from_season=from_season,
                         to_season=to_season, hole=hole)

    def hole_map(self, course_id: str, hole: int) -> R:
        """``GET /v1/courses/{course}/holes/{hole}/map``: one hole drawn from where every tracked shot
        finished. Plan: Championship."""
        return self._get("/v1/courses/{course}/holes/{hole}/map", course=course_id, hole=hole)


class Stats(_Resource[R]):
    """Statistics by event and season."""

    def event(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event}/stats``: every golfer of an event: scores, fairways, greens, putts and
        driving. Plan: Tour."""
        return self._get("/v1/events/{event}/stats", event=event_id, per_page=per_page, page=page, cursor=cursor)

    def event_player(self, event_id: str, player_id: str) -> R:
        """``GET /v1/events/{event}/players/{player}/stats``: one golfer's figures for an event. Plan:
        Tour."""
        return self._get("/v1/events/{event}/players/{player}/stats", event=event_id, player=player_id)

    def event_leaders(self, event_id: str) -> R:
        """``GET /v1/events/{event}/stats/leaders``: the leaders of an event in each figure. Plan: Tour."""
        return self._get("/v1/events/{event}/stats/leaders", event=event_id)

    def measures(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/stats``: every season measure held, with its tours and seasons. Plan: Tour."""
        return self._get("/v1/stats", per_page=per_page, page=page, cursor=cursor)

    def table(self, measure: str, tour: str, season: int, *, per_page: Optional[int] = None,
              page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/{measure}/{tour}/{season}``: one measure's table for a tour and season. Plan:
        Tour."""
        return self._get("/v1/stats/{measure}/{tour}/{season}", measure=measure, tour=tour, season=season,
                         per_page=per_page, page=page, cursor=cursor)

    def trends(self, field: Optional[str] = None, period: Optional[str] = None, *, direction: Optional[str] = None,
               per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/trends``: the golfers whose rating moved most. Plan: Championship."""
        return self._get("/v1/stats/trends", field=field, period=period, direction=direction, per_page=per_page,
                         page=page, cursor=cursor)

    def consistency(self, field: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                    cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/consistency``: the steadiest golfers of the last two years. Plan: Championship."""
        return self._get("/v1/stats/consistency", field=field, per_page=per_page, page=page, cursor=cursor)

    def closers(self, field: Optional[str] = None, *, min_leads: Optional[int] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/closers``: golfers by how often a final round lead became a win. Plan:
        Championship."""
        return self._get("/v1/stats/closers", field=field, min_leads=min_leads, per_page=per_page, page=page,
                         cursor=cursor)

    def event_difficulty(self, field: Optional[str] = None, season: Optional[int] = None, *,
                         order: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                         cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/event-difficulty``: the hardest or easiest events. Plan: Championship."""
        return self._get("/v1/stats/event-difficulty", field=field, season=season, order=order, per_page=per_page,
                         page=page, cursor=cursor)

    def age_curves(self, field: Optional[str] = None) -> R:
        """``GET /v1/stats/age-curves``: how golfers perform by age. Plan: Championship."""
        return self._get("/v1/stats/age-curves", field=field)

    def weather(self, field: Optional[str] = None) -> R:
        """``GET /v1/stats/weather``: what wind, cold and rain cost. Plan: Championship."""
        return self._get("/v1/stats/weather", field=field)

    def travel(self, field: Optional[str] = None) -> R:
        """``GET /v1/stats/travel``: what distance, clock change and rest cost. Plan: Championship."""
        return self._get("/v1/stats/travel", field=field)


class Records(_Resource[R]):
    """Records."""

    def rounds(self, tour: Optional[str] = None, *, course: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/records/rounds``: the lowest rounds, by tour or course. Plan: Tour."""
        return self._get("/v1/records/rounds", tour=tour, course=course, per_page=per_page, page=page, cursor=cursor)

    def wins(self, tour: Optional[str] = None, *, from_season: Optional[int] = None, to_season: Optional[int] = None,
             field: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/records/wins``: golfers by tournaments won. Plan: Tour."""
        return self._get("/v1/records/wins", tour=tour, from_season=from_season, to_season=to_season, field=field,
                         per_page=per_page, page=page, cursor=cursor)

    def margins(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/records/margins``: the widest winning margins. Plan: Tour."""
        return self._get("/v1/records/margins", per_page=per_page, page=page, cursor=cursor)


class Database(_Resource[R]):
    """Search, changes and what is held."""

    def search(self, q: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/search``: tours, events, golfers and courses by name. Plan: Practice."""
        return self._get("/v1/search", q=q, per_page=per_page, page=page, cursor=cursor)

    def changes(self, since: Union[str, datetime], *, kind: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/changes``: new results, cards and corrections since a time, up to 7 days back. Plan:
        Tour."""
        return self._get("/v1/changes", since=since, kind=kind, per_page=per_page, page=page, cursor=cursor)

    def coverage(self) -> R:
        """``GET /v1/coverage``: what is held, tour by tour. Plan: Practice."""
        return self._get("/v1/coverage")

    def status(self) -> R:
        """``GET /v1/status``: the service, and how fresh each tour is. Plan: Practice."""
        return self._get("/v1/status")


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used and the limits. Plan: Practice."""
        return self._get("/v1/usage")
