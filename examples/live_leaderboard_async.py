"""The top of a live leaderboard, printed as it changes. Needs the Tour plan.

Run: GOLFING_API_KEY=... python examples/live_leaderboard_async.py ev_7x5aj887
"""

import asyncio
import sys

from golfingapi import AsyncClient


async def main(event_id: str) -> None:
    last = ""
    async with AsyncClient() as golf:
        while True:
            live = await golf.events.live(event_id, per_page=10)
            board = "\n".join(f"{r['pos'] or '':>4}  {r['player']['name']:<28} {r['to_par']} through {r['holes_completed']}" for r in live["leaderboard"])
            if board != last:
                last = board
                print(f"\nRound {live['round']['number']}\n{board}")
            if live["state"] == "finished":
                return
            await asyncio.sleep(60)          # an answer is kept for a minute


if len(sys.argv) < 2:
    sys.exit("Give an event id. golf.events.list(status='in_play') lists those being played.")
try:
    asyncio.run(main(sys.argv[1]))
except KeyboardInterrupt:
    pass
