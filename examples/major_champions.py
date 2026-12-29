"""Every champion of a major. Works on the free key for seasons from 2024.

Run: GOLFING_API_KEY=... python examples/major_champions.py the-open
"""

import sys

from golfingapi import APIError, Client

major = sys.argv[1] if len(sys.argv) > 1 else "masters"
with Client() as golf:
    try:
        champions = golf.majors.champions(major)
        rows = list(champions.items())
    except APIError as e:
        sys.exit(str(e))
    print(champions["name"])
    for r in rows:
        names = " and ".join(c["name"] for c in r["champion"]) or "not played"
        print(f"{r['year']}  {names:<28} {r['winning_total'] or '':>4}  {r['venue'] or ''}{', after a playoff' if r['playoff'] else ''}")
