"""Where a week was won: strokes gained by part of the game. Needs the Championship plan.

Run: GOLFING_API_KEY=... python examples/strokes_gained.py ev_7x5aj887
"""

import sys

from golfingapi import APIError, Client

event_id = sys.argv[1] if len(sys.argv) > 1 else "ev_7x5aj887"
with Client() as golf:
    try:
        rows = list(golf.shots.strokes_gained(event_id).items())
    except APIError as e:
        sys.exit(str(e))
    print(f"{'Strokes gained a round':<28} {'Tee':>6} {'Appr':>6} {'Short':>6} {'Putt':>6} {'Total':>6}")
    for r in sorted(rows, key=lambda r: -(r["per_round"]["total"] or 0))[:20]:
        g = r["per_round"]
        figures = " ".join(f"{g[k] or 0:>+6.2f}" for k in ("off_tee", "approach", "around_green", "putting", "total"))
        print(f"{r['player']['name']:<28} {figures}")
