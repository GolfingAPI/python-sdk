"""The latest golf winners and the events ahead. Works on the free key.

Run: GOLFING_API_KEY=... python examples/quickstart.py
"""

from golfingapi import Client

with Client() as golf:
    print("Finished")
    for e in golf.events.recent().items(max=15):
        winners = " and ".join(w["name"] for w in e["winner"]) or "no winner yet"
        print(f"  {e['end_date'] or e['start_date']}  {e['name']}, {e['tour_name']}: {winners}")
    print("\nComing up")
    for e in golf.events.upcoming().items(max=10):
        print(f"  {e['start_date']}  {e['name']}, {e['tour_name']}")
