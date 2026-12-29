"""The final leaderboard of an event, round by round. Works on the free key for seasons from 2024.

Run: GOLFING_API_KEY=... python examples/leaderboard.py ev_jer8246w
"""

import sys

from golfingapi import APIError, Client

event_id = sys.argv[1] if len(sys.argv) > 1 else "ev_jer8246w"
with Client() as golf:
    try:
        event, results = golf.events.get(event_id), golf.events.results(event_id)
    except APIError as e:
        sys.exit(str(e))
    print(f"{event['name']}, {event['season']}\n")
    for r in results.items(max=20):
        rounds = " ".join(str(x) for x in r["rounds"] or [])
        par = "" if r["to_par"] is None else "E" if r["to_par"] == 0 else f"{r['to_par']:+d}"
        print(f"{r['pos'] or '':>4}  {r['player']['name']:<28} {rounds:<14} {r['total'] or '':>4} {par:>4}")
